// No account token in Studio. Only administrators can set a connector at build time.
window.openInstall = function ({
  first,
  tr,
  t,
  modal,
  create,
  button,
  recipe,
  exportJson,
  learn,
  edit,
}) {
  const dialog = document.getElementById("modal");
  function remembered(k, alt) {
    try {
      return localStorage.getItem(k) || alt;
    } catch {
      return alt;
    }
  }
  let repo = remembered("pudding-repo", ""),
    branch = remembered("pudding-branch", "main"),
    repeat = false;
  const addr = document.querySelector('meta[name="pudding-connect"]')?.content;
  const connected =
    location.protocol === "https:" &&
    addr &&
    /^https:\/\/[-a-z0-9.]+$/.test(addr);
  const hint = (s) => create("p", "hint", tr(s));
  function link(label, url) {
    const a = create("a", "setup-link", tr(label));
    a.href = url;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    return a;
  }
  function good() {
    const m = /^([a-z0-9][a-z0-9-]{0,38})\/([a-z0-9_.-]{1,100})$/i.exec(repo);
    return !!(
      m &&
      ![".", ".."].includes(m[2]) &&
      m[1].toLowerCase() !== m[2].toLowerCase() &&
      repo.toLowerCase() !== "koishiid/pudding-express" &&
      /^[a-z0-9_-][a-z0-9._/-]{0,119}$/i.test(branch) &&
      !branch.includes("..") &&
      !branch.includes("//") &&
      !branch.endsWith("/") &&
      branch !== "output"
    );
  }
  function copy(s, holder, btn) {
    const fallback = () => {
      const area = create("textarea");
      area.readOnly = true;
      area.value = s;
      area.rows = 4;
      holder.append(area);
      area.select();
    };
    if (!navigator.clipboard) return fallback();
    navigator.clipboard
      .writeText(s)
      .then(() => (btn.textContent = t("copied")))
      .catch(fallback);
  }
  function show(n) {
    const root = modal(t("begin"));
    dialog.classList.add("installer");
    dialog.scrollTop = 0;
    const rail = create("div", "setup-rail");
    [
      "选作品|Design|作品",
      "生成仓库|Fork|コピー",
      "换肤|Apply|適用",
      "挂到主页|Embed|表示",
    ].forEach((s, i) => {
      const el = create(
        "span",
        n === i ? "current" : n > i ? "past" : "",
        i + 1 + "  " + tr(s),
      );
      if (n === i) el.setAttribute("aria-current", "step");
      rail.append(el);
    });
    root.append(rail);
    const hero = create("div", "setup-card"),
      canvas = create("canvas"),
      info = create("div");
    Paint.thumbnail(canvas, recipe);
    info.append(
      create("strong", "", recipe.name || recipe.title || "Pudding Express"),
      hint(
        "只替换生成仓库的 pudding.json，不动主页。|Only the recipe changes, not your profile.|生成用の pudding.json だけを変更。",
      ),
    );
    hero.append(canvas, info);
    root.append(hero);
    const body = create("div", "setup-body"),
      nav = create("div", "setup-nav");
    root.append(body, nav);
    const back = button(
      n ? tr("← 上一步|← Back|← 戻る") : t("edit"),
      n ? () => show(n - 1) : edit,
      "ghost",
    );
    back.id = "setupBack";
    nav.append(back, button(t("help"), learn, "plain-link"));
    function next(title) {
      const btn = button(tr(title), () => show(n + 1), "dark");
      btn.id = "setupNext";
      nav.append(btn);
      return btn;
    }
    const title = (s) => body.append(create("h3", "", tr(s)));
    if (n === 0) {
      title("要做什么？|What would you like to do?|何をしますか？");
      const choices = create("div", "setup-choices");
      for (const [again, label, why] of [
        [
          false,
          "首次安装|First setup|初めて使う",
          "准备一个生成副本|Prepare a generator fork|生成用コピーを用意",
        ],
        [
          true,
          "换一套皮肤|Change skin|着せ替え",
          "保留现有图片地址|Keep your image URLs|既存の URL を維持",
        ],
      ]) {
        const pick = button(
          "",
          () => {
            repeat = again;
            show(1);
          },
          "setup-choice",
        );
        pick.id = again ? "changeSkin" : "firstSetup";
        pick.append(create("strong", "", tr(label)), hint(why));
        choices.append(pick);
      }
      body.append(choices);
      if (repo)
        body.append(
          create("code", "", tr("上次使用：|Last used: |前回：") + repo),
        );
      return;
    }
    if (n === 1) {
      title(
        repeat
          ? "确认生成仓库|Your generator|生成用リポジトリ"
          : "准备个人副本|Create your own fork|フォークを作成",
      );
      if (!repeat)
        body.append(
          link(
            "在 GitHub 创建 Fork|Fork on GitHub|フォークする",
            "https://github.com/KoishiID/pudding-express/fork",
          ),
          hint(
            "试用版：取消“仅复制 main”，在新副本把 feat/cart-embed 设为默认分支。审阅后启用 Actions。|For preview include all branches, set feat/cart-embed as your new fork’s default and review Actions.|全ブランチをコピーし、試用版 feat/cart-embed を既定にして Actions を確認。",
          ),
        );
      const fields = create("div", "setup-fields");
      function input(label, id, value, example) {
        const field = create("label", "", tr(label)),
          box = create("input");
        box.id = id;
        box.placeholder = example;
        box.value = value;
        box.autocomplete = "off";
        box.maxLength = 140;
        field.append(box);
        fields.append(field);
        return box;
      }
      const user = input(
        "生成仓库|Generator|生成用リポジトリ",
        "setupRepo",
        repo,
        "octocat/pudding-express",
      );
      const ref = input(
        "默认分支|Default branch|既定ブランチ",
        "setupBranch",
        !repeat && !repo ? "feat/cart-embed" : branch,
        "main",
      );
      const msg = hint("");
      msg.setAttribute("aria-live", "polite");
      body.append(fields, msg);
      const go = next("下一步 →|Next →|次へ →");
      function check() {
        repo = user.value.trim();
        branch = ref.value.trim();
        go.disabled = !good();
        msg.textContent = good()
          ? tr(
              "只检查了格式，请核对真实仓库和分支。|Format checked only. Verify the repository and branch.|書式のみ確認。実際のブランチをご確認ください。",
            )
          : tr(
              "请填自己的生成副本，不是主页或上游。不要输入令牌。|Enter your own fork, not your profile or upstream. No tokens.|自分のフォークを指定。トークンは不要。",
            );
      }
      user.oninput = ref.oninput = check;
      check();
      return;
    }
    if (!good()) return show(1);
    const dest = "https://github.com/" + repo;
    body.append(
      create(
        "code",
        "setup-target",
        repo + "  /  " + branch + "  /  pudding.json",
      ),
    );
    if (n === 2) {
      title(
        repeat
          ? "应用新搭配|Apply this design|新しい設定を適用"
          : "添加第一份配置|Add your first recipe|最初の設定を追加",
      );
      if (Object.keys(recipe.assets || {}).length)
        body.append(
          create(
            "p",
            "caution",
            tr(
              "含自定义图片。提交公开仓库会公开素材，先核对许可。|Embedded art will be public. Check rights first.|公開時に画像も公開されます。権利を確認。",
            ),
          ),
        );
      if (
        connected &&
        !String(recipe.license || "")
          .toLowerCase()
          .startsWith("private")
      ) {
        const form = create("form", "setup-auth");
        form.method = "post";
        form.action = addr + "/preview";
        form.target = "_blank";
        form.rel = "noopener";
        for (const [k, v] of Object.entries({
          repository: repo,
          branch,
          recipe: JSON.stringify(recipe),
          mode: repeat ? "replace" : "create",
        })) {
          const field = create("input");
          field.type = "hidden";
          field.name = k;
          field.value = v;
          form.append(field);
        }
        const go = create(
          "button",
          "dark",
          tr("连接 GitHub 并预览变更|Connect and review|GitHub で変更を確認"),
        );
        go.type = "submit";
        go.id = "connectReview";
        form.append(
          go,
          hint(
            "会把当前配置交给 " +
              addr +
              "。授权后仍需核对目标并确认提交。|Sends your design to " +
              addr +
              " for review before any write.|設定を " +
              addr +
              " に送信し、確認後にコミット。",
          ),
        );
        body.append(form);
      } else
        body.append(
          hint(
            connected
              ? "此配方标记为私人预览，已关闭在线提交。|Online submission disabled for a private recipe.|個人用のためオンライン送信は無効です。"
              : "手动模式 · 本站未连接授权服务，不会替你提交。|Manual mode. No authorization service is configured.|手動モード。自動コミットはありません。",
          ),
        );
      const manual = create("div", "setup-manual");
      const btn = button(
        repeat ? tr("复制整份配置|Copy recipe|設定をコピー") : t("download"),
        () =>
          repeat
            ? copy(JSON.stringify(recipe, null, 2) + "\n", manual, btn)
            : exportJson(),
        connected ? "" : "dark",
      );
      btn.id = "setupCopy";
      manual.append(
        btn,
        link(
          repeat
            ? "编辑现有配置|Edit recipe|設定を編集"
            : "打开上传页|Upload file|アップロード",
          dest +
            (repeat ? "/edit/" : "/upload/") +
            branch +
            (repeat ? "/pudding.json" : ""),
        ),
      );
      body.append(
        manual,
        hint(
          repeat
            ? "在 GitHub 全选、替换，再确认提交。|Replace all text and confirm on GitHub.|内容を置き換えて GitHub で確認。"
            : "上传到根目录，与 README.md 同级，在 GitHub 确认提交。|Upload next to README.md and confirm on GitHub.|README.md と同じ階層に置いてコミット。",
        ),
      );
      next("查看挂图步骤 →|Embedding steps →|表示手順 →");
      return;
    }
    title("确认成图，再挂到主页|Verify and embed|画像を確認して貼り付け");
    body.append(
      hint(
        "首次去 Actions 手动运行。成功后确认两张图能打开，再复制代码。下方只是链接，不是上线回执。|Run Actions first. Check both images before embedding. Links are not publication receipts.|Actions を実行し、両画像を確認してから貼り付け。",
      ),
    );
    const raw = "https://raw.githubusercontent.com/" + repo + "/output/pudding",
      links = create("div", "setup-manual");
    links.append(
      link("Actions", dest + "/actions/workflows/profile.yml"),
      link("GIF", raw + ".gif"),
      link("PNG", raw + ".png"),
    );
    body.append(links);
    const snippet =
      '<picture>\n  <source media="(prefers-reduced-motion: reduce)" srcset="' +
      raw +
      '.png">\n  <img src="' +
      raw +
      '.gif" width="100%" alt="Pudding Express">\n</picture>';
    const area = create("textarea");
    area.readOnly = true;
    area.rows = 4;
    area.value = snippet;
    area.id = "setupHtml";
    area.setAttribute("aria-label", "HTML");
    body.append(area);
    const copyBtn = button(
      tr("复制主页代码|Copy HTML|HTML をコピー"),
      () => copy(snippet, body, copyBtn),
      "dark",
    );
    body.append(copyBtn);
    body.append(
      hint(
        "每日更新和提交配方时刷新：在 Actions 仓库变量里设置 PUDDING_ENABLED=true。|For daily and recipe-triggered refreshes set PUDDING_ENABLED=true.|自動更新は変数 PUDDING_ENABLED=true で有効化。",
      ),
      link("Actions Variables", dest + "/settings/variables/actions"),
    );
    nav.append(
      button(
        tr("记住仓库|Remember fork|保存"),
        () => {
          try {
            localStorage.setItem("pudding-repo", repo);
            localStorage.setItem("pudding-branch", branch);
            dialog.close();
          } catch {
            body.append(hint("本地存储不可用|Storage unavailable|保存不可"));
          }
        },
        "ghost",
      ),
    );
  }
  if (!first && good()) {
    repeat = true;
    show(2);
  } else show(0);
};
