# Embed Pudding Express · 博客和网站接入

[项目源码 / Source](https://github.com/KoishiID/pudding-express) · [中文快速开始](../README.zh-CN.md) · [Skin templates / 素材模板](SKINS.md)

## 1. Static files first / 最简单：两张图片

Use this checkout, Python 3.11+ and a fresh virtual environment. Run the commands from the repository root. After installation, demo mode is offline. 安装后示例完全离线。把 demo 换成实际账号时，使用 --user LOGIN 代替 --demo，不要同时指定。

~~~sh
python -m pip install .
python -m pudding_express --demo --theme cart --output output/blog
~~~

Copy both files beside the post or into the same assets folder as the HTML. No script, cookie or personal token is needed. The browser picks the still for reduced motion. 复制两张图到网页同级目录，或同步调整下面的两个相对路径。

~~~html
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="./pudding.png">
  <img src="./pudding.gif" width="960" height="360" style="width:100%;height:auto"
       loading="lazy" referrerpolicy="no-referrer" alt="GitHub contribution calendar with a cat cart">
</picture>
~~~

Markdown: `![My calendar](./pudding.gif)`. If you use [Actions](AUTOMATION.md), the two public URLs are in the successful run summary. Replace both local paths with those HTTPS URLs. A scheduled job refreshes only the selected variant. Set height to 444 for the optional strip. Do not put account tokens in HTML.

Markdown 也可以直接引用 GIF。使用 Actions 的用户可直接复制成功运行的 Summary 中两条 HTTPS 地址，能访问公开链接的人都能看到日历。开启技术栈时把高度设为 444。只想一张静图时直接使用 PNG。

## 2. Self-hosted, read-only HTTPS / 自托管图片 API

No public server is bundled or automatically deployed. You control which names and variants exist. Generate first, serve later. The visitor cannot trigger GitHub requests, upload images, select files or run Python. This is not an on-demand renderer.

不是公共托管服务。先准备各个版本，再启动只读服务。访客只能取已经生成的图片；找不到返回 404，不会偷偷回退为另一个账号或主题。

~~~sh
python -m pudding_express --demo --theme cart --catalog output/catalog
python -m pudding_express --demo --theme cart --show-tools --catalog output/catalog
python -m pudding_express --demo --catalog output/catalog
python -m pudding_express.api --root output/catalog --cert /etc/pudding/fullchain.pem --key /etc/pudding/privkey.pem --host 127.0.0.1 --port 8443 --rpm 120
~~~

Use your own certificate chain and key. The files above are paths to replace, **not** included credentials. The DNS name must match your trusted TLS certificate. For a local CA, verify the issuer explicitly; never turn verification off. In PowerShell use curl.exe. 生产证书必须匹配访问域名。本机验证时用自己的临时 CA 和带 localhost 的服务器证书，私钥放在公开目录之外。不要向浏览器安装不熟悉的根证书。

~~~sh
curl --cacert /etc/pudding/local-ca.pem -I 'https://localhost:8443/v1/calendar/demo.gif?theme=cart'
~~~

For a real user, for example, run `python -m pudding_express --user octocat --theme cart --catalog output/catalog`. Then request `/v1/calendar/octocat.gif?theme=cart`. Refresh only by rerunning the same generation command on your own schedule. The offline sample uses the slot demo; keep it separate from any real account named demo. Use a dedicated writable generation directory with no third-party writers or links. A failed upstream fetch or encode preserves the last output. Replacement is atomic **per file**, not across both files. Results may be cached for five minutes.

实际使用时按用户名重新生成；建议定时任务与服务进程分开运行，后者只读挂载。示例和真名 demo 不应在同一目录混用。模板只接受公开账号名，不要放置私有文件、软链接或其他用户可写目录。生成失败沿用前一版，替换以每张图为单位。

| GET or HEAD | Reply / 用途 |
| --- | --- |
| /v1/calendar/{login}.gif | image/gif，动画 |
| /v1/calendar/{login}.png | image/png，静态图 |
| /v1/themes | Supported names, modes and defaults / 渲染器能力，不是已生成目录 |
| /v1/health | Process liveness / 服务存活，不保证某个用户有图 |

The image parameters are optional, single-valued, and case sensitive. 用户名不区分大小写，参数区分大小写，不接受重复或未知参数。

| Key | Allowed values | Default |
| --- | --- | --- |
| theme | strawberry, mint, twilight, cart | strawberry |
| mode | auto, full, compact | auto |
| show_tools | true, false | false |

~~~html
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="https://images.example.org/v1/calendar/octocat.png?theme=cart">
  <img src="https://images.example.org/v1/calendar/octocat.gif?theme=cart" alt="GitHub contribution calendar" width="960" height="360" style="max-width:100%;height:auto" referrerpolicy="no-referrer">
</picture>
~~~

Replace images.example.org with your HTTPS host. HTML uses `&amp;` between query parameters (for example, `?theme=cart&amp;show_tools=true` in markup). Plain URLs use the ordinary ampersand. 静态托管替代路径：/octocat/cart-auto-plain/pudding.gif，与 PNG 同目录。确保站点的 img-src 策略允许所选图片源。

## Operations / 运行边界

- Status codes: 200 normal, 304 ETag match, 400 bad parameters, 404 missing variant/route, 405 disallowed write method, 429 limit reached (Retry-After), 503 unreadable image signature. No account lookup on a miss. ETags cover file contents. No access cookies or credentials. Public cross-origin images by design; HTTPS encrypts transit, not access to public data.
- TLS 1.2 minimum. This small Python server is for local or limited use behind a maintained reverse proxy, **not** an internet-facing production edge. Bind to loopback by default; validate the upstream hostname and certificate, limit connections and bandwidth at the edge, set timeouts and rotate your keys. Never expose the catalog's parent. With a proxy the application sees the proxy IP; set its --rpm for aggregate traffic, enforce per-client limits at the edge. It intentionally ignores forwarded IP headers. The in-memory limiter resets on restart and is per process.
- 服务只读，默认回环监听。公网入口应使用维护中的反向代理或 CDN，限制并发、流量和单客户访问频率，校验上游 TLS；不要把 Python 参考服务直接裸露公网。请求限额按直连 IP 计算，每个进程单独计数。无日志追踪并不意味着代理不会记录请求。更新证书后重启服务；停止服务不会撤回已被缓存的图片。
