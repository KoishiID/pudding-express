"""Optional single-process WSGI connector for the Studio. Never part of the Pages site."""

import base64
import hashlib
import json
import os
import re
import secrets
import time
from dataclasses import dataclass, field
from html import escape
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from io import BytesIO
from pathlib import Path
from threading import Lock, Timer
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from pudding_express.calendar import demo_calendar
from pudding_express.route import plan_route
from pudding_express.studio import Studio, custom_asset, parse_card
from tools.curate import normalize, queue

ROOT = Path(__file__).resolve().parents[1]
COOKIE = "__Host-pudding"
UPSTREAM = "koishiid/pudding-express"
MAX_RECIPE = 900000
MAX_FORM = 1700000
LIFETIME = 600
HEADERS = [
    ("Cache-Control", "no-store"),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "strict-origin"),
    (
        "Content-Security-Policy",
        "default-src 'none'; img-src data:; style-src 'unsafe-inline'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'",
    ),
    ("X-Frame-Options", "DENY"),
]


class Stop(Exception):
    def __init__(self, status, reason):
        self.status = status
        super().__init__(reason)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kw):
        return None


def origin(value):
    if (
        not re.fullmatch(r"https://[a-z0-9][a-z0-9.-]*[a-z0-9]", value)
        or ".." in value
        or "." not in urlsplit(value).hostname
    ):
        raise ValueError("Expected a fixed HTTPS origin, no path")
    return value


@dataclass(frozen=True)
class Settings:
    gallery: str
    service: str
    app: str
    client: str
    secret: str = field(repr=False)
    inbox: Path | None = None

    def __post_init__(self):
        if (
            origin(self.gallery) == origin(self.service)
            or not self.secret
            or not self.client
            or not re.fullmatch("[a-z0-9-]+", self.app)
        ):
            raise ValueError("Invalid connector settings")

    @property
    def callback(self):
        return self.service + "/callback"


def one_form(raw):
    fields = parse_qsl(
        raw, strict_parsing=True, keep_blank_values=True, max_num_fields=12, errors="strict"
    )
    if len(fields) != len(dict(fields)):
        raise Stop(400, "重复字段。")
    return dict(fields)


def validate_form(form):
    if set(form) != {"repository", "branch", "mode", "recipe"}:
        raise Stop(400, "缺少配置字段。")
    repo = form["repository"]
    branch = form["branch"]
    mode = form["mode"]
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]{0,38}/[a-zA-Z0-9_.-]{1,100}", repo):
        raise Stop(400, "仓库名不正确。")
    owner, name = repo.lower().split("/")
    if owner == name or name in (".", "..") or repo.lower() == UPSTREAM:
        raise Stop(403, "请选择自己的独立生成仓库。")
    if (
        not re.fullmatch("[a-zA-Z0-9_-][a-zA-Z0-9._/-]{0,119}", branch)
        or ".." in branch
        or "//" in branch
        or branch.endswith("/")
        or branch == "output"
    ):
        raise Stop(400, "分支不正确。")
    if mode not in ("create", "replace"):
        raise Stop(400, "请选择安装或换肤。")
    if len(form["recipe"].encode()) > MAX_RECIPE:
        raise Stop(413, "配置过大，请改用手动方式。")
    data = json.loads(form["recipe"])
    parse_card(data)
    for key, value in data.get("assets", {}).items():
        custom_asset(key, value)
    if str(data.get("license", "")).lower().startswith("private"):
        raise Stop(403, "这份配方标记为私人预览，请勿提交到公开仓库。")
    encoded = (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode(
        "utf-8"
    )
    if len(encoded) > MAX_RECIPE:
        raise Stop(413, "配置过大，请改用手动方式。")
    return dict(repo=repo, branch=branch, mode=mode, encoded=encoded)


def fetch(url, token="", body=None, missing=False, exchange=False):
    headers = {
        "Accept": "application/json" if exchange else "application/vnd.github+json",
        "User-Agent": "Pudding-Express-Connect",
        "Content-Type": "application/json",
    }
    if token:
        headers["Authorization"] = "Bearer " + token
    payload = json.dumps(body).encode() if body is not None else None
    method = "POST" if exchange else ("GET" if payload is None else "PUT")
    request = Request(url, headers=headers, data=payload, method=method)
    try:
        with build_opener(NoRedirect()).open(request, timeout=12) as response:
            raw = response.read(2200001)
            if len(raw) > 2200000:
                raise Stop(502, "远端响应过大。")
            return json.loads(raw)
    except HTTPError as e:
        if missing and e.code == 404:
            return None
        if e.code in (409, 422):
            raise Stop(409, "文件已变化或分支保护拒绝了提交。请重新预览。") from e
        if e.code in (401, 403, 404):
            raise Stop(403, "请检查 GitHub App 的仓库选择、登录账号与写权限。") from e
        raise Stop(502, "GitHub 请求未确认，请检查仓库，不要直接重试。") from e
    except (URLError, OSError, ValueError) as e:
        raise Stop(502, "无法确认结果，请先检查仓库和提交记录。") from e


class GitHub:
    def __init__(self, settings):
        self.settings = settings

    def exchange(self, code, verifier):
        s = self.settings
        result = fetch(
            "https://github.com/login/oauth/access_token",
            body={
                "client_id": s.client,
                "client_secret": s.secret,
                "redirect_uri": s.callback,
                "code": code,
                "code_verifier": verifier,
            },
            exchange=True,
        )
        if not result.get("access_token"):
            raise Stop(403, "GitHub 授权未完成，请重新连接。")
        return result["access_token"]

    def api(self, token, path, **kw):
        return fetch("https://api.github.com/" + path, token, **kw)


def inspect_target(api, token, request):
    repo = request["repo"]
    branch = request["branch"]
    user = api(token, "user")["login"]
    if repo.split("/")[0].lower() != user.lower():
        raise Stop(403, "当前账号不是该仓库的所有者。")
    meta = api(token, "repos/" + repo)
    if (
        meta["full_name"].lower() != repo.lower()
        or meta["owner"]["login"].lower() != user.lower()
        or meta.get("private", True)
        or meta.get("archived", True)
        or meta.get("disabled")
        or not meta.get("permissions", {}).get("push")
        or meta.get("default_branch") != branch
    ):
        raise Stop(403, "只支持自己可写的公开生成仓库的默认分支。")
    if not meta.get("fork") or meta.get("source", {}).get("full_name", "").lower() != UPSTREAM:
        raise Stop(403, "只支持从 Pudding Express 创建的独立 Fork。")
    prefix = "repos/" + repo + "/contents/"

    def read(path, ref, missing=False):
        obj = api(token, prefix + path + "?ref=" + quote(ref, safe=""), missing=missing)
        if obj is None and missing:
            return None, None
        if (
            not obj
            or obj.get("path") != path
            or obj.get("type") != "file"
            or obj.get("encoding") != "base64"
            or not re.fullmatch("[a-f0-9]{40}", obj.get("sha", ""))
        ):
            raise Stop(409, "预期文件不是常规文件或太大，已停止。")
        return obj["sha"], base64.b64decode(obj["content"])

    workflow = ".github/workflows/profile.yml"
    _, remote = read(workflow, branch)
    if (
        remote.decode("utf-8").splitlines()
        != (ROOT / workflow).read_text(encoding="utf-8").splitlines()
    ):
        raise Stop(409, "生成工作流与本站版本不一致，请先核对版本或改用手动方式。")
    sha, old = read("pudding.json", branch, True)
    if bool(sha) != (request["mode"] == "replace"):
        raise Stop(409, "首次安装要求文件不存在，换肤要求已有配置。请重新选择。")
    if old is not None:
        try:
            parse_card(json.loads(old.decode("utf-8-sig")))
        except (ValueError, TypeError, KeyError) as e:
            raise Stop(409, "已有文件不是可识别的 Studio 配方，未覆盖。") from e
    return (user, meta["id"], sha), old


def publish(api, token, request):
    actual, old = inspect_target(api, token, request)
    if actual != request["reviewed"]:
        raise Stop(409, "预览后配置或仓库发生变化。未覆盖，请重新预览。")
    if old == request["encoded"]:
        return None
    repo = request["repo"]
    target = "repos/" + repo + "/contents/pudding.json"
    payload = {
        "branch": request["branch"],
        "message": "style: update my contribution calendar",
        "content": base64.b64encode(request["encoded"]).decode(),
    }
    if actual[2]:
        payload["sha"] = actual[2]
    reply = api(token, target, body=payload)
    rev = reply.get("commit", {}).get("sha", "")
    if not re.fullmatch("[0-9a-f]{40}", rev):
        raise Stop(502, "未收到提交回执，请先检查提交记录，不要直接重试。")
    latest = api(token, target + "?ref=" + rev)
    if (
        latest.get("path") != "pudding.json"
        or base64.b64decode(latest.get("content", "")) != request["encoded"]
    ):
        raise Stop(502, "提交回读不一致，先到 GitHub 核实，不要重新提交。")
    return rev


def preview_image(encoded):
    card = json.loads(encoded)
    days = demo_calendar()
    stops = plan_route(days)
    studio = Studio(card, days, stops)
    last = stops[-1]
    frame, score = studio.draw(0, (len(stops) - 1, last.last_tick - 5, last.x))
    if score != sum(d.count for d in days):
        raise Stop(409, "无法验证预览积分。")
    if card.get("show_tools"):
        from PIL import Image

        out = Image.new("RGB", (960, 444))
        out.paste(frame)
        out.paste(studio.footer(), (0, 360))
        frame = out
    stream = BytesIO()
    frame.save(stream, format="PNG")
    return base64.b64encode(stream.getvalue()).decode("ascii")


def page(title, markup):
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>body{{background:#f8f4eb;color:#1e2c41;font:16px/1.7 system-ui;margin:6vh auto;padding:0 18px;max-width:620px}}main{{border-radius:18px;padding:26px;background:#fffdf7;border:1px solid #dad3c1}}h1{{font-size:25px;margin:.4em 0}}strong,a{{color:#884127}}button{{font:inherit;background:#23334b;color:white;border-radius:8px;padding:10px 18px;cursor:pointer;border:0}}pre,code{{display:block;overflow:auto;max-height:31vh;padding:12px;background:#eef0e6;overflow-wrap:anywhere;white-space:pre-wrap}}small{{color:#476050}}p{{overflow-wrap:anywhere}}</style><main><small>PUDDING EXPRESS &nbsp; / &nbsp; GITHUB</small><h1>{escape(title)}</h1>{markup}</main></html>"""


class Connector:
    """Keep pending changes in process for one brief, single-use approval."""

    def __init__(self, settings, github=None):
        self.settings = settings
        self.github = github or GitHub(settings)
        self.pending = {}
        self.lock = Lock()
        self.sweeper = None

    def expire(self):
        with self.lock:
            now = time.monotonic()
            self.pending = {k: v for k, v in self.pending.items() if now < v[0]}
            self.sweeper = None
            if self.pending:
                self.schedule_expiry()

    def schedule_expiry(self):
        if self.sweeper is None:
            self.sweeper = Timer(30, self.expire)
            self.sweeper.daemon = True
            self.sweeper.start()

    def put(self, record):
        key = secrets.token_urlsafe(32)
        now = time.monotonic()
        with self.lock:
            self.pending = {k: v for k, v in self.pending.items() if now < v[0]}
            if len(self.pending) >= 64:
                raise Stop(429, "暂时繁忙，请稍后再试。")
            self.pending[key] = (now + LIFETIME, record)
            self.schedule_expiry()
        return key

    def take(self, key):
        with self.lock:
            item = self.pending.pop(key, None)
        if not item or time.monotonic() >= item[0]:
            raise Stop(409, "请求已失效或已使用，请返回工作台重新预览。")
        return item[1]

    def handle(self, env):
        path = env["PATH_INFO"]
        method = env["REQUEST_METHOD"]
        s = self.settings
        if (
            env["wsgi.url_scheme"] != "https"
            or env.get("HTTP_HOST") != urlsplit(s.service).netloc
        ):
            raise Stop(400, "需要受信任的 HTTPS 地址。")
        if (method, path) not in {
            ("POST", "/preview"),
            ("POST", "/submit"),
            ("GET", "/callback"),
            ("POST", "/confirm"),
            ("POST", "/cancel"),
        }:
            raise Stop(404, "请从工作台开始。")
        cookies = SimpleCookie(env.get("HTTP_COOKIE", ""))
        sid = cookies[COOKIE].value if COOKIE in cookies else ""
        if method == "POST":
            expected = s.gallery if path in ("/preview", "/submit") else s.service
            if env.get("HTTP_ORIGIN") != expected:
                raise Stop(403, "页面来源不匹配。")
            if env.get("CONTENT_TYPE", "").split(";")[0] != "application/x-www-form-urlencoded":
                raise Stop(415, "只接受表单请求。")
            length = int(env.get("CONTENT_LENGTH") or 0)
            if not 0 < length <= (MAX_FORM if path in ("/preview", "/submit") else 256):
                raise Stop(413, "表单大小超出限制。")
            form = one_form(env["wsgi.input"].read(length).decode("utf-8"))
        if path in ("/preview", "/submit"):
            if path == "/submit":
                if s.inbox is None:
                    raise Stop(404, "本站尚未启用投稿队列，请改用 GitHub 投稿。")
                if set(form) != {"submission"}:
                    raise Stop(400, "请上传完整投稿包。")
                submission = normalize(json.loads(form["submission"]))
                req = {"submission": submission}
            else:
                req = validate_form(form)
            verifier = secrets.token_urlsafe(48)
            state = secrets.token_urlsafe(32)
            challenge = (
                base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
                .rstrip(b"=")
                .decode()
            )
            ticket = self.put(("auth", req, state, verifier))
            params = urlencode(
                {
                    "client_id": s.client,
                    "redirect_uri": s.callback,
                    "state": state,
                    "code_challenge": challenge,
                    "code_challenge_method": "S256",
                }
            )
            # A normal link avoids carrying the Studio form's redirect policy to GitHub.
            if path == "/submit":
                href = escape("https://github.com/login/oauth/authorize?" + params)
                return (
                    200,
                    [cookie(ticket)],
                    page(
                        "确认作品署名",
                        f'<p>通过 GitHub 确认作者账号。本次仅查询身份，不写入你的仓库。</p><p><a href="{href}">登录并预览投稿</a></p>',
                    ),
                )
            destination = escape(req["repo"] + " / " + req["branch"])
            login_url = escape("https://github.com/login/oauth/authorize?" + params)
            install_url = "https://github.com/apps/" + s.app + "/installations/new"
            return (
                200,
                [cookie(ticket)],
                page(
                    "连接 GitHub",
                    f'''<code>{destination}</code><p>第一次使用？在 GitHub 安装应用时，仅选择上面的生成副本，不要选全部仓库。完成后回到这里。</p><p><a target="_blank" rel="noopener noreferrer" href="{install_url}">选择允许访问的仓库</a></p><p><a href="{login_url}">继续登录并预览配置 →</a></p><small>登录不会直接写入文件。十分钟内有效。</small>''',
                ),
            )
        rec = self.take(sid)
        if path == "/callback":
            q = one_form(env.get("QUERY_STRING", ""))
            if (
                rec[0] != "auth"
                or not secrets.compare_digest(rec[2], q.get("state", ""))
                or not q.get("code")
            ):
                raise Stop(403, "授权已取消或请求不匹配。")
            req = rec[1]
            token = self.github.exchange(q["code"], rec[3])
            if "submission" in req:
                login = self.github.api(token, "user")["login"]
                data = normalize(req["submission"], login=login)
                preview = preview_image(json.dumps(data["card"]).encode())
                nonce = secrets.token_urlsafe(32)
                ticket = self.put(("submit", data, nonce))
                card = data["card"]
                markup = f'''<code>{escape(card["name"])} · @{escape(login)} · {escape(card["license"])}</code><img style="width:100%;image-rendering:pixelated" src="data:image/png;base64,{preview}" alt="作品预览"><p>{escape(data["description"])}</p><p>来源：{escape(data["source"])}</p><details><summary>核对完整投稿包</summary><pre>{escape(json.dumps(data, ensure_ascii=False, indent=2))}</pre></details><p>确认你有权公开并允许按所选许可再创作。投稿仅进入待审队列，审核通过后才会公开。</p><form method="post" action="/confirm"><input type="hidden" name="ticket" value="{nonce}"><button>提交审核</button> <button formaction="/cancel">取消</button></form>'''
                return 200, [cookie(ticket)], page("预览投稿", markup)
            reviewed, old = inspect_target(self.github.api, token, req)
            preview = preview_image(req["encoded"])
            req["reviewed"] = reviewed
            nonce = secrets.token_urlsafe(32)
            ticket = self.put(("confirm", req, nonce, token))
            target = escape(req["repo"] + " / " + req["branch"] + " / pudding.json")
            prior = (
                escape(str(json.loads(old.decode("utf-8-sig")).get("name", "未命名")))
                if old
                else "首次创建"
            )
            change = escape(req["encoded"].decode())
            name = escape(str(json.loads(req["encoded"]).get("name", "未命名")))
            html = f'''<p>当前账号：<strong>{escape(reviewed[0])}</strong></p><code>{target}</code><p>{prior} → <b>{name}</b></p><img style="width:100%;image-rendering:pixelated" src="data:image/png;base64,{preview}" alt="合成日历预览"><small>使用示例数据，实际贡献以生成任务为准。</small><p>确认后，此配置和包含的素材将公开。不会修改个人主页或启用定时任务。</p><details><summary>检查即将写入的完整 JSON</summary><pre>{change}</pre></details><form method="post" action="/confirm"><input type="hidden" name="ticket" value="{nonce}"><p><button type="submit">确认提交配置</button> <button type="submit" formaction="/cancel">取消</button></p></form>'''
            return 200, [cookie(ticket)], page("核对换肤内容", html)
        if (
            rec[0] not in ("confirm", "submit")
            or set(form) != {"ticket"}
            or not secrets.compare_digest(rec[2], form["ticket"])
        ):
            raise Stop(403, "确认请求不匹配。")
        if path == "/cancel":
            return 200, [cookie("")], page("已取消", "<p>没有提交修改。</p>")
        if rec[0] == "submit":
            if s.inbox is None:
                raise Stop(503, "投稿暂时不可用。")
            receipt = queue(s.inbox, rec[1])
            return (
                200,
                [cookie("")],
                page(
                    "已收到，等待审核",
                    f"<p>请保存投稿编号：</p><code>{receipt}</code><p>这不是发布回执。审核通过、站点重新发布后，作品才会出现在广场。</p>",
                ),
            )
        req = rec[1]
        rev = publish(self.github.api, rec[3], req)
        repo = escape(req["repo"])
        if not rev:
            return 200, [cookie("")], page("配置未变化", "<p>没有产生重复提交。</p>")
        return (
            200,
            [cookie("")],
            page(
                "已回读配置提交",
                f'<a href="https://github.com/{repo}/commit/{rev}">{rev[:10]}</a><p>图片还需另行确认。若未启用自动更新，请手动运行。</p><a href="https://github.com/{repo}/actions/workflows/profile.yml">检查生成任务 →</a>',
            ),
        )

    def __call__(self, env, start):
        try:
            status, extra, body = self.handle(env)
        except Stop as e:
            status, extra = e.status, []
            body = page(
                "没有确认更改",
                f'<p>{escape(str(e))}</p><p><a href="https://github.com/apps/{self.settings.app}/installations/new">检查 GitHub App 安装范围</a></p>',
            )
        except (KeyError, TypeError, ValueError, OSError, RecursionError, CookieError):
            status, extra, body = (
                400,
                [],
                page("未能验证请求", "<p>请检查内容、登录和已有提交记录。</p>"),
            )
        except Exception:
            status, extra, body = (
                502,
                [],
                page("结果未确认", "<p>不要直接重复提交，请先核对 GitHub。</p>"),
            )
        data = body.encode("utf8")
        start(
            f"{status} {HTTPStatus(status).phrase}",
            HEADERS
            + extra
            + [
                ("Content-Type", "text/html; charset=utf-8"),
                ("Content-Length", str(len(data))),
            ],
        )
        return [data]


def cookie(key):
    return (
        "Set-Cookie",
        f"{COOKIE}={key}; Secure; HttpOnly; SameSite=Lax; Path=/; Max-Age={LIFETIME if key else 0}",
    )


def application():
    return Connector(
        Settings(
            *(
                os.environ["PUDDING_" + k]
                for k in (
                    "STUDIO_ORIGIN",
                    "CONNECT_ORIGIN",
                    "APP_SLUG",
                    "CLIENT_ID",
                    "CLIENT_SECRET",
                )
            ),
            inbox=Path(os.environ["PUDDING_INBOX"])
            if os.environ.get("PUDDING_INBOX")
            else None,
        )
    )
