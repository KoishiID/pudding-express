// No account credentials, write APIs or requests to the user's repository.
window.openGuide = function ({
  topic,
  lang,
  t,
  tr,
  modal,
  create,
  button,
  guide,
  exportJson,
  copyText,
  snapshot,
  inEditor,
  intoStudio,
  importFile,
  exportMenu,
}) {
  const $ = (id) => document.getElementById(id),
    dialog = $("modal");
  const source = "https://github.com/KoishiID/pudding-express";
  const doc =
    "https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site";
  const names = {
    start: "套用与换装|Remix|着せ替え",
    workshop: "投稿与拆件|Workshop|投稿",
    json: "配置 JSON|JSON|設定 JSON",
    github: "应用到 GitHub|GitHub|GitHub",
    pages: "开设网站|Host Studio|サイト公開",
    blog: "博客嵌入|Blog|ブログ",
  };
  const steps = {
    start: [
      [
        "挑一张卡，点「套用」|Pick a card and press Remix|カードを選んで「使う」",
        "进入工作台立即预览。套用不会改动 GitHub。|Preview changes locally. Remix never writes to GitHub.|プレビューのみ。GitHub には書き込みません。",
        "cards",
      ],
      [
        "换主角，或再加一位搭档|Choose a courier and a partner|主役と相棒を選ぶ",
        "在「换装」选主角。配色、背景和载具可以分开换。选图层后拖动画布微调。|Change parts individually. Select a layer, then drag on the canvas.|背景・色・荷車を別々に選べます。レイヤーを選んでドラッグ。",
        "parts",
      ],
      [
        "保存到本机，或带到别处|Keep a copy|設定を保存",
        "「保存」只存到当前浏览器。要换设备或用自己的日历，请下载配置。|Save is local. Download JSON for another device or your own calendar.|保存先はこのブラウザ。別の端末では JSON を使います。",
        "save",
      ],
    ],
    workshop: [
      [
        "先看作品，再拿一件|Open a work and reuse one part|作品からパーツを選ぶ",
        "点封面查看署名和许可。点主角、背景或文案，只替换对应的一件。|Check the credit and license, then click a part to apply it to your draft.|作者とライセンスを確認し、使う部品だけを選択。",
        "mix",
      ],
      [
        "给自己的作品署名|Credit your work|作者情報を入力",
        "在工作台点投稿。选择整套或主打部件，说明来源和许可。整个预览配方都会随稿件提交。|Choose a type and include credits. The whole preview recipe is included.|種類、作者と出典を選択。プレビュー全体も含まれます。",
        "submission",
      ],
      [
        "提交后等审核|Send it for review|審査に提出",
        "在线模式可登录并预览投稿；手动模式请将下载的投稿包附到 GitHub Issue。保存、下载都不会自动发布。|Sign in on a connected site or attach your submission to a public GitHub issue. Saving does not publish.|接続時は認証、手動なら公開 Issue に添付。保存だけでは投稿されません。",
        "save",
      ],
    ],
    json: [
      [
        "导出 → 下载配置 JSON|Export → Download JSON|出力 → JSON を保存",
        "下载的是搭配说明书，文件名是 pudding.json。它包含角色、颜色、位置和上传的图片，不是会播放的 GIF。|pudding.json stores parts, labels, positions and uploaded art. It is not a GIF.|pudding.json はキャラ・色・配置・画像を含む設定で、GIF ではありません。",
        "download",
      ],
      [
        "换设备？导入这一份就够了|Reopen it anywhere|別の端末で読み込む",
        "打开广场 → 导入配置 → 选择 pudding.json。确认预览后再点保存。打开朋友的文件也用这里。|Explore → Import JSON → choose pudding.json. Check it, then Save.|広場 → 読み込む → pudding.json を選んで確認し、保存。",
        "import",
      ],
      [
        "想显示自己的贡献？|Want your own activity?|自分の活動を表示",
        "网页导出的图片是示例。把配置交给自己的生成仓库，才会按你的公开贡献重新出图。|Browser images use sample data. Give the JSON to your generator to use your public calendar.|ブラウザ画像はサンプル。自分のリポジトリで生成してください。",
        "repo",
      ],
    ],
    github: [
      [
        "先准备自己的生成仓库|Prepare your generator|生成リポジトリを用意",
        "不是个人同名主页仓库。自己的副本默认分支要含 Studio 版工作流，搜索工作流中的 pudding.json 确认。当前试用版在 feat/cart-embed，旧 main 不支持。|Use a generator fork with a Studio-aware workflow on its default branch. Check for pudding.json in the workflow. Preview branch: feat/cart-embed.|プロフィールとは別の生成用リポジトリを使い、既定ブランチに pudding.json 対応のワークフローがあることを確認。試用版は feat/cart-embed。",
        "branch",
      ],
      [
        "下载配置，上传到根目录|Upload the recipe at the root|ルートへアップロード",
        "首次下载 pudding.json，点「打开上传页」，放在仓库根目录并确认提交。已有配置？点「复制整份配置」→「编辑现有配置」，全选替换再提交。不必再下载文件。公开仓库里的素材也会公开。|Upload pudding.json at the repository root. Next time use Copy recipe → Edit existing file, replace the text and confirm on GitHub. Public repositories expose the embedded assets.|pudding.json を README.md と同じ階層に置き、GitHub でコミット。公開範囲と素材の権利を確認。",
        "repo",
      ],
      [
        "生成一次，复制到主页|Run once and embed|一度実行して貼り付け",
        "Actions → Make my dessert calendar → Run workflow。等成功后在 Summary 复制图片代码，放到个人主页 README 或博客。以后换装不改链接。|Run Make my dessert calendar on the default branch. Copy the successful Summary snippet into your profile or blog. Keep those links.|既定ブランチで Make my dessert calendar を実行。成功した Summary のコードを貼り付けます。",
        "actions",
      ],
      [
        "想每天更新？可选|Daily updates are optional|毎日の更新は任意",
        "Settings → Secrets and variables → Actions → Variables，新建 PUDDING_ENABLED，值为 true。开启后改配方也会触发刷新。关掉后需要手动运行。|In Actions → Variables set PUDDING_ENABLED=true for daily runs and updates on recipe changes. Without it, run manually.|Actions の Variables で PUDDING_ENABLED=true を設定。未設定の場合は手動で実行。",
        "daily",
      ],
    ],
    pages: [
      [
        "只用作品？不用开网站|Using a card? Skip hosting|使うだけなら公開不要",
        "大家可以共用一个广场。想自己托管时，在包含工作台的公开仓库进入 Settings → Pages。|Everyone can use one shared site. To host your own copy, go to Settings → Pages in a public repository with Studio.|共有サイトだけでも使えます。自分で公開するなら公開リポジトリの Settings → Pages へ。",
        "settings",
      ],
      [
        "选分支和 /docs，保存|Choose the branch and /docs|ブランチと /docs を選ぶ",
        "Source 选 Deploy from a branch，Branch 选择有 docs/index.html 的分支，目录选 /docs。等部署成功后用 Visit site 打开。已有 Pages 的仓库不要覆盖原站。|Choose Deploy from a branch and the branch containing docs/index.html. Select /docs, Save, then Visit site after deployment. Do not replace another site.|Deploy from a branch で docs/index.html を含むブランチと /docs を保存。既存サイトを上書きしないでください。",
        "pages",
      ],
      [
        "网站和个人日历是两件事|Hosting is separate from sync|公開と同期は別",
        "Pages 提供静态编辑器。收藏保存在本机，自动更新由个人副本的 Actions 完成。此页不会获取令牌或替你写仓库。|Pages serves the editor. Favorites stay local; your own Actions refresh the calendar. This page never requests tokens.|Pages は編集画面を提供。お気に入りはローカル保存、更新は自分の Actions で行います。",
        "boundary",
      ],
    ],
    blog: [
      [
        "只想展示一张图片|Use a static copy|画像だけを置く",
        "下载 GIF 或 PNG，和文章一起上传。只有在个人数据渲染后，图片才代表你的贡献。|Upload a GIF or PNG with your post. Preview exports contain sample data.|GIF または PNG を記事と一緒にアップロード。プレビューは見本です。",
        "save",
      ],
      [
        "想让博客自动跟着更新|Keep the image fresh|ブログも自動更新",
        "先成功生成一次，复制 Summary 中的固定地址。下方可以根据自己的仓库名拼出 HTML；先点开图片确认能访问。|Use the stable output URLs after the first successful run. Check both images before copying the HTML below.|初回の生成後、固定 URL を確認して下の HTML をコピー。",
        "embed",
      ],
    ],
  };
  const labels = {
    cards: ["♡  Pudding Express", "→ " + t("use")],
    parts: [t("actor"), "＋ " + t("partner")],
    save: [t("save"), t("export")],
    download: [t("export"), "↓ pudding.json"],
    import: ["↑ " + t("import"), "pudding.json"],
    mix: [t("details"), t("actor")],
    submission: [t("author"), t("submit")],
    branch: ["Code  /  .github", "workflows/profile.yml"],
    repo: ["README.md", "＋ pudding.json"],
    actions: ["Actions", "▶ Run workflow"],
    daily: ["PUDDING_ENABLED", "true"],
    settings: ["Settings", "Pages"],
    pages: ["Deploy from a branch", "/docs  →  Save"],
    boundary: ["Pages  →  Studio", "Actions  →  GIF"],
    embed: ["output/pudding.gif", "output/pudding.png"],
  };
  let repo = "",
    branch = "main";
  try {
    repo = localStorage.getItem("pudding-repo") || "";
    branch = localStorage.getItem("pudding-branch") || "main";
  } catch {}
  function link(text, href) {
    let a = create("a", "", text);
    a.href = href;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    return a;
  }
  function repository(b, what) {
    const wrap = create("div", "dest"),
      repoField = create("input"),
      ref = create("input"),
      box = create("div", "repo-actions");
    repoField.value = repo;
    ref.value = branch;
    const repoLabel = create(
      "label",
      "",
      tr(
        "生成仓库（只记在本机）|Generator repository (local only)|生成リポジトリ（端末のみ）",
      ),
    );
    repoField.placeholder = "octocat/pudding-express";
    repoField.id = "targetRepo";
    repoField.autocomplete = "off";
    repoLabel.append(repoField);
    const branchLabel = create(
      "label",
      "",
      tr("默认分支|Default branch|既定ブランチ"),
    );
    branchLabel.append(ref);
    ref.id = "targetRef";
    ref.autocomplete = "off";
    ref.maxLength = 120;
    repoField.maxLength = 140;
    wrap.append(repoLabel);
    if (what === "github") wrap.append(branchLabel);
    wrap.append(box);
    b.append(wrap);
    function fill() {
      repo = repoField.value.trim();
      branch = ref.value.trim();
      box.replaceChildren();
      const name = /^([a-z0-9][a-z0-9-]{0,38})\/([a-z0-9_.-]{1,100})$/i.exec(
        repo,
      );
      if (
        !name ||
        [".", ".."].includes(name[2]) ||
        (what === "github" &&
          (!/^[a-z0-9_-][a-z0-9._/-]{0,119}$/i.test(branch) ||
            branch.includes("..") ||
            branch.includes("//") ||
            branch.endsWith("/") ||
            branch === "output"))
      ) {
        box.append(
          create(
            "p",
            "hint",
            tr(
              "填写 OWNER/REPO 和有效分支，不要填令牌。|Enter OWNER/REPO and a valid branch, never a token.|OWNER/REPO と有効なブランチを入力。トークンは不要。",
            ),
          ),
        );
        return;
      }
      if (
        name[1].toLowerCase() === name[2].toLowerCase() ||
        repo.toLowerCase() === "koishiid/pudding-express"
      ) {
        box.append(
          create(
            "p",
            "hint",
            tr(
              "请选择独立的个人生成副本，不要用主页仓库或上游项目。|Use your separate generator, not your profile or upstream.|自分の生成用コピーを指定。",
            ),
          ),
        );
        return;
      }
      const url = "https://github.com/" + repo;
      if (what === "github") {
        if (inEditor) {
          const copy = button(
            tr("复制整份配置|Copy recipe|設定をコピー"),
            async () => {
              const value = JSON.stringify(snapshot(), null, 2) + "\n";
              try {
                await navigator.clipboard.writeText(value);
                copy.textContent = t("copied");
              } catch {
                const area = create("textarea");
                area.value = value;
                area.rows = 5;
                area.readOnly = true;
                box.append(area);
                area.select();
              }
            },
            "dark",
          );
          box.append(copy);
        }
        box.append(
          link(
            tr("打开上传页|Open upload page|アップロード画面"),
            url + "/upload/" + branch,
          ),
          link(
            tr("编辑现有配置|Edit existing file|設定を編集"),
            url + "/edit/" + branch + "/pudding.json",
          ),
          link("Actions", url + "/actions/workflows/profile.yml"),
          link(
            tr("定时更新设置|Variables|変数"),
            url + "/settings/variables/actions",
          ),
        );
      } else if (what === "pages")
        box.append(link("Settings → Pages", url + "/settings/pages"));
      else {
        const raw =
          "https://raw.githubusercontent.com/" + repo + "/output/pudding";
        const snippet =
          '<picture>\n  <source media="(prefers-reduced-motion: reduce)" srcset="' +
          raw +
          '.png">\n  <img src="' +
          raw +
          '.gif" width="100%" alt="GitHub contribution calendar" referrerpolicy="no-referrer">\n</picture>';
        const ta = create("textarea");
        ta.readOnly = true;
        ta.rows = 5;
        ta.value = snippet;
        box.append(
          ta,
          button(t("copy"), () => copyText(snippet)),
          link("GIF", raw + ".gif"),
          link("PNG", raw + ".png"),
        );
      }
      box.append(
        button(tr("记住仓库|Remember|端末に保存"), () => {
          try {
            localStorage.setItem("pudding-repo", repo);
            localStorage.setItem("pudding-branch", branch);
            box.append(create("span", "hint", t("saved")));
          } catch {
            box.append(create("span", "hint", t("offline")));
          }
        }),
      );
    }
    repoField.oninput = ref.oninput = fill;
    fill();
  }
  function show(key) {
    const b = modal(t("help"));
    dialog.classList.add("course");
    dialog.scrollTop = 0;
    const tabs = create("div", "lesson-tabs");
    for (const [id, name] of Object.entries(names)) {
      const a = button(tr(name), () => show(id), id === key ? "active" : "");
      a.dataset.lesson = id;
      tabs.append(a);
    }
    b.append(tabs);
    if (key === "github")
      b.append(
        create(
          "p",
          "hint",
          tr(
            "只在 GitHub 确认提交。本页不登录、不代写。|Confirm changes on GitHub. This page never signs in or commits.|GitHub 側で確認・コミットします。",
          ),
        ),
      );
    const items = create("div", "lesson-rows");
    b.append(items);
    for (const [i, [title, detail, visual]] of steps[key].entries()) {
      const step = create("div", "lesson-step"),
        fig = create("div", "diagram"),
        content = create("div", "description");
      const screenshot = [
        "cards",
        "mix",
        "submission",
        "parts",
        "save",
        "download",
        "import",
      ].includes(visual)
        ? window.LESSON_SHOTS?.[visual] || "guide/" + visual + ".png"
        : null;
      if (screenshot && lang === "zh") {
        const img = create("img");
        img.alt = tr(title);
        img.src = screenshot;
        fig.classList.add("shot");
        fig.append(img);
      } else {
        fig.append(
          create("span", "", labels[visual][0]),
          create("strong", "", labels[visual][1]),
        );
      }
      content.append(
        create("strong", "", i + 1 + ". " + tr(title)),
        create("p", "", tr(detail)),
      );
      step.append(fig, content);
      items.append(step);
    }
    const actions = create("div", "lesson-links");
    b.append(actions);
    if (key === "start") {
      actions.append(
        button(t("edit"), intoStudio, "dark"),
        button(t("howto"), () => show("json")),
        button(t("install"), () => show("github")),
      );
    }
    if (key === "workshop")
      actions.append(
        button(t("edit"), intoStudio, "dark"),
        link(t("rules"), source + "/blob/feat/cart-embed/gallery/README.md"),
      );
    if (key === "json") {
      actions.append(
        inEditor
          ? button(t("download"), exportJson, "dark")
          : button(t("edit"), intoStudio, "dark"),
        button(t("import"), importFile),
        button(t("install"), () => show("github")),
      );
    }
    if (key === "pages") actions.append(link("GitHub Pages", doc));
    if (key === "github") {
      const jump = link(
        tr("准备个人副本|Prepare a fork|フォークを準備"),
        source + "/fork",
      );
      actions.append(jump);
      b.append(
        create(
          "p",
          "hint",
          tr(
            "试用分支：Fork 时取消「仅复制 main」，在新副本设 feat/cart-embed 为默认分支，再检查并启用 Actions。已有副本请先备份，不要更改个人主页仓库。|For preview, include all branches in a new fork, set feat/cart-embed as its default, and review Actions. Never switch your profile repository.|試用時は全ブランチをフォークし、コピー側で feat/cart-embed を既定にして Actions を確認。",
          ),
        ),
      );
    }
    if (key === "blog")
      actions.append(button(t("export"), inEditor ? exportMenu : intoStudio));
    if (key === "github") {
      if (Object.keys(snapshot().assets).length)
        b.append(create("p", "caution", t("privacy")));
      actions.append(
        inEditor
          ? button(t("download"), exportJson, "dark")
          : button(t("edit"), intoStudio, "dark"),
        link(
          tr("查看试用分支|Preview branch|試用版"),
          source + "/tree/feat/cart-embed",
        ),
      );
    }
    if (["github", "blog", "pages"].includes(key)) repository(b, key);
    const foot = create("div", "lesson-links");
    foot.append(
      link(
        tr("完整图解|Illustrated guide|図解"),
        source +
          "/blob/feat/cart-embed/docs/QUICKSTART.md#" +
          {
            workshop: "workshop",
            json: "file",
            github: "personal",
            pages: "host",
            start: "pick",
            blog: "again",
          }[key],
      ),
    );
    guide(foot);
    b.append(foot);
  }
  show(topic);
};
