// The public shelf is read-only. Submitting and installing are separate, explicit actions.
window.workshopUI = function ({
  create,
  button,
  modal,
  t,
  tr,
  copyText,
  download,
  status,
  apply,
  openEditor,
  current,
  entries,
  learn,
  installCard,
  redraw,
  library,
  save,
  takePart,
  importCard,
}) {
  const dialog = document.getElementById("modal"),
    root = "https://github.com/KoishiID/pudding-express",
    M = window.PUDDING;
  const kinds = [
    "card",
    "actor",
    "scene",
    "palette",
    "words",
    "vehicle",
    "items",
  ];
  const hint = (msg) => create("p", "hint", tr(msg));
  function link(label, href) {
    const a = create("a", "outlink", tr(label));
    a.href = href;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    return a;
  }
  function act(c) {
    dialog.close();
    apply(c);
  }
  function use(entry) {
    if (entry.kind && entry.kind !== "card")
      return reuse(entry.card, entry.kind);
    act(entry.card);
  }
  async function reuse(c, key) {
    try {
      await takePart(c, key);
      dialog.close();
      status(tr("已替换：|Applied: |変更：") + t(key));
    } catch {
      status(t("bad"));
    }
  }
  function nameOf(e) {
    return e.names ? tr(e.names) : e.card.name;
  }
  function badge(e) {
    return e.community
      ? "@" + e.card.author
      : e.private
        ? t("localSkin")
        : e.local
          ? t("daily")
          : t("official");
  }
  function wrap(cls = "") {
    return create("div", cls);
  }
  function cardLink(e) {
    const u = new URL(location.href);
    u.hash = "work=" + e.id;
    return u.href;
  }
  function sample(c) {
    const el = wrap("work-sample"),
      canvas = create("canvas");
    Paint.draw(canvas, c, 181);
    el.append(canvas);
    return el;
  }
  function partPreview(c, key) {
    const b = create("canvas");
    b.width = 112;
    b.height = 62;
    const ctx = b.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    if (key === "palette")
      Paint.colors(c).forEach((v, i) => {
        ctx.fillStyle = v;
        ctx.fillRect(i * 18 + 2, 12, 18, 38);
      });
    else if (key === "words") {
      ctx.fillStyle = Paint.colors(c)[0];
      ctx.fillRect(0, 0, 112, 62);
      ctx.fillStyle = Paint.colors(c)[2];
      ctx.font = "bold 18px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(c.title || "Aa", 56, 37, 102);
    } else if (key === "scene")
      ctx.drawImage(Paint.sprite(c, key), 0, 0, 112, 62);
    else if (key === "items") {
      for (let n = 1; n <= 4; n++)
        ctx.drawImage(Paint.item(c, n), 28 * (n - 1), 17, 27, 27);
    } else if (key === "vehicle")
      ctx.drawImage(Paint.sprite(c, key), 8, 7, 96, 48);
    else ctx.drawImage(Paint.sprite(c, key), 0, 0, 32, 28, 24, 3, 64, 56);
    return b;
  }
  function partKey(c, key) {
    if (key === "words")
      return JSON.stringify([
        c.title,
        c.caption,
        c.label,
        c.badges,
        c.locale,
        c.show_tools,
      ]);
    if (key === "palette") return Paint.colors(c).join("");
    if (key === "items")
      return JSON.stringify([
        c.items,
        ...[1, 2, 3, 4].map((i) => c.assets["item-" + i]),
      ]);
    return c.assets[key] || c[key];
  }
  function cover(canvas, c, key) {
    canvas.width = 480;
    canvas.height = 210;
    const ctx = canvas.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    const [base, , fg, accent, hot] = Paint.colors(c);
    ctx.fillStyle = base;
    ctx.fillRect(0, 0, 480, 210);
    if (key === "scene") {
      ctx.drawImage(Paint.sprite(c, "scene"), 100, 0, 192, 82, 0, 0, 480, 210);
      return;
    }
    if (key === "words") {
      ctx.textAlign = "center";
      ctx.fillStyle = fg;
      ctx.font = "bold 30px sans-serif";
      ctx.fillText(c.title || "Aa", 240, 105, 428);
      ctx.fillStyle = accent;
      ctx.font = "19px sans-serif";
      ctx.fillText(c.caption || c.label, 240, 145, 425);
      return;
    }
    if (key === "palette") {
      Paint.colors(c).forEach((v, i) => {
        ctx.fillStyle = "#ffffffaa";
        ctx.fillRect(39 + 68 * i, 53, 61, 118);
        ctx.fillStyle = v;
        ctx.fillRect(42 + 68 * i, 56, 55, 112);
      });
      return;
    }
    for (let y = 8; y < 210; y += 17)
      for (let x = y % 2 ? 8 : 17; x < 480; x += 18) {
        ctx.fillStyle = "#8da0aa26";
        ctx.fillRect(x, y, 2, 2);
      }
    if (key === "actor")
      ctx.drawImage(Paint.sprite(c, key), 0, 0, 32, 28, 144, 21, 192, 168);
    else if (key === "items")
      for (let i = 1; i <= 4; i++)
        ctx.drawImage(Paint.item(c, i), 26 + 110 * (i - 1), 68, 92, 92);
    else ctx.drawImage(Paint.sprite(c, key), 112, 44, 256, 128);
    for (const [x, y] of [
      [120, 69],
      [346, 103],
      [328, 54],
    ]) {
      if (key !== "actor") break;
      ctx.fillStyle = hot;
      ctx.fillRect(x - 6, y, 14, 2);
      ctx.fillRect(x, y - 6, 2, 14);
      ctx.fillStyle = fg;
      ctx.fillRect(x - 1, y - 1, 4, 4);
    }
  }
  function details(e) {
    const c = e.card;
    const b = modal(nameOf(e));
    dialog.classList.add("work-pop");
    const by = wrap("byline");
    by.append(
      create("strong", "", badge(e)),
      create("span", "", t(e.kind || "card")),
      create("span", "license", c.license || t("localSkin")),
    );
    b.append(by);
    if (e.description) b.append(create("p", "work-description", e.description));
    const preview = sample(c),
      canvas = preview.firstChild;
    let i = 173,
      stamp = performance.now();
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const loop = (now) => {
        if (!canvas.isConnected || !dialog.open) return;
        if (now - stamp >= 50) {
          i = (i + 1) % M.frames.length;
          Paint.draw(canvas, c, i);
          stamp = now;
        }
        requestAnimationFrame(loop);
      };
      requestAnimationFrame(loop);
    }
    b.append(preview);
    const actions = wrap("work-actions");
    actions.append(
      button(t("remix"), () => act(c), "dark"),
      button(t("install"), () => {
        dialog.close();
        installCard(c);
      }),
      button(t("embed"), () => embed(c)),
    );
    if (location.protocol === "https:" && !e.private && !e.local)
      actions.append(
        button(tr("复制作品链接|Copy work link|作品リンク"), () =>
          copyText(cardLink(e)),
        ),
      );
    actions.append(
      button(t("download"), () =>
        download(
          "pudding.json",
          new Blob([JSON.stringify(c, null, 2) + "\n"], {
            type: "application/json",
          }),
        ),
      ),
    );
    b.append(actions);
    b.append(
      create(
        "h3",
        "",
        tr("只拿一件，搭进当前作品|Mix one part into your draft|一部だけ使う"),
      ),
    );
    const parts = wrap("mix-parts");
    for (const key of [
      "actor",
      "partner",
      "scene",
      "palette",
      "words",
      "vehicle",
      "items",
    ]) {
      if (key === "partner" && c.partner === "none" && !c.assets?.partner)
        continue;
      const choose = button("", () => reuse(c, key), "mix-part");
      choose.dataset.take = key;
      choose.append(partPreview(c, key), create("span", "", t(key)));
      parts.append(choose);
    }
    b.append(parts);
    if (e.source)
      b.append(create("div", "credit", t("artSource") + " · " + e.source));
    if (e.community)
      b.append(
        hint(
          "请按作品许可保留署名与来源。|Keep attribution and source as required by the license.|ライセンスに従いクレジットを記載してください。",
        ),
      );
    const foot = wrap("work-actions");
    const star = button("", () => {
      const db = library();
      const on = db.stars.includes(e.id);
      db.stars = on ? db.stars.filter((k) => k !== e.id) : [...db.stars, e.id];
      if (save()) {
        star.textContent = on ? "♡ " + t("pref") : "♥ " + t("added");
        redraw();
      }
    });
    star.textContent = library().stars.includes(e.id)
      ? "♥ " + t("added")
      : "♡ " + t("pref");
    if (!e.local) foot.append(star);
    foot.append(button(t("report"), () => report(e), "ghost"));
    b.append(foot);
  }
  function embed(c) {
    const b = modal(t("embed"));
    dialog.classList.add("embed-pop");
    b.append(sample(c));
    const label = create(
      "label",
      "",
      tr("你的生成仓库|Your generator|生成リポジトリ"),
    );
    const target = create("input");
    target.id = "embedRepo";
    target.autocomplete = "off";
    target.placeholder = "octocat/pudding-express";
    try {
      target.value = localStorage.getItem("pudding-repo") || "";
    } catch {}
    label.append(target);
    b.append(label);
    const note = hint(
      "未填仓库时使用相对路径。固定链接展示该仓库最近一次成图，不会自动套用当前卡片。|Blank uses local files. Stable URLs show the last published image, not this draft.|空欄ならローカル画像。固定 URL は公開済みの画像です。",
    );
    b.append(note);
    const format = create("select");
    format.setAttribute("aria-label", "Format");
    for (const type of ["HTML", "Markdown", "GIF URL", "PNG URL"])
      format.append(create("option", "", type));
    const code = create("textarea");
    code.rows = 5;
    code.readOnly = true;
    code.setAttribute("aria-label", "Embed code");
    const actions = wrap("work-actions");
    const copy = button(t("copy"), () => copyText(code.value), "dark");
    const applyBtn = button(t("install"), () => {
      dialog.close();
      installCard(c);
    });
    actions.append(copy, applyBtn);
    b.append(format, code, actions);
    function set() {
      let repo = target.value.trim();
      if (
        repo &&
        !/^[a-z0-9][a-z0-9-]{0,38}\/[a-z0-9][a-z0-9_.-]{0,99}$/i.test(repo)
      ) {
        code.value = "";
        copy.disabled = true;
        return;
      }
      copy.disabled = false;
      const base = repo
        ? "https://raw.githubusercontent.com/" + repo + "/output/pudding"
        : "./pudding";
      const alt = "Pudding Express";
      const values = [
        '<picture>\n  <source media="(prefers-reduced-motion: reduce)" srcset="' +
          base +
          '.png">\n  <img src="' +
          base +
          '.gif" alt="' +
          alt +
          '" style="max-width:100%;height:auto" referrerpolicy="no-referrer">\n</picture>',
        "![" + alt + "](" + base + ".gif)",
        base + ".gif",
        base + ".png",
      ];
      code.value = values[format.selectedIndex];
    }
    set();
    target.oninput = set;
    format.onchange = set;
    b.append(
      hint(
        "只想用示例？下载两张图，和文章放在同一目录。|For a static example, put these images beside the post.|見本は記事の隣に保存。",
      ),
    );
    const files = wrap("work-actions");
    const png = button(t("photo"), () => {
      const img = create("canvas");
      Paint.draw(img, c, 180);
      img.toBlob((blob) => download("pudding.png", blob));
    });
    const gif = button(t("motion"), async () => {
      gif.disabled = true;
      try {
        const blob = await makeDemoGif(
          c,
          (n) => (gif.textContent = t("progress") + " " + n + "%"),
        );
        download("pudding.gif", blob);
      } finally {
        gif.disabled = false;
        gif.textContent = t("motion");
      }
    });
    files.append(png, gif);
    b.append(files);
  }
  function report(e) {
    const b = modal(t("report"));
    b.append(
      hint(
        "请提供作品编号、原始链接和问题说明，不要公开隐私信息。|Include the work ID, source and concern. Do not post personal details.|作品 ID と出典を明記し、個人情報は投稿しないでください。",
      ),
      link(
        "GitHub Issues",
        root +
          "/issues/new?title=" +
          encodeURIComponent("[Gallery] " + (e?.id || "")),
      ),
    );
  }
  function rules() {
    const b = modal(t("rules"));
    for (const s of [
      "01  导入或绘制你有权分享的 PNG，组装成完整卡片。|01  Import art you can share. Build a card.|01  公開できる PNG を組み合わせます。",
      "02  选投稿类型，填写署名与素材来源，预览公开内容。|02  Choose a type, add credits and check the preview.|02  種類・作者・出典を確認。",
      "03  在线投稿确认后进入待审队列；没有服务时下载投稿包，在 GitHub 手动提交。|03  Submit for review or send the exported file via GitHub.|03  審査に送るか GitHub で手動投稿。",
      "04  审核通过并重新发布站点后，其他人可搜索、收藏和拆件使用。|04  Approved works appear after the next site deployment.|04  審査とサイト公開後に検索・保存できます。",
    ])
      b.append(create("p", "steps-copy", tr(s)));
    b.append(
      button(t("submitWork"), submit, "dark"),
      link(
        "完整规则|Full rules|投稿規約",
        root + "/blob/feat/cart-embed/gallery/README.md",
      ),
      button(t("help"), learn, "ghost"),
    );
  }
  function submit() {
    const c = current();
    const b = modal(t("submitWork"));
    dialog.classList.add("posting");
    b.append(sample(c));
    if (
      String(c.license || "")
        .toLowerCase()
        .startsWith("private") ||
      entries().some(
        (e) =>
          e.private &&
          Object.values(e.card.assets).some((value) =>
            Object.values(c.assets).includes(value),
          ),
      )
    ) {
      b.append(
        create(
          "p",
          "caution",
          tr(
            "当前卡片含私人预览素材，不可公开投稿。请换成原创或可再分发的素材。|Private preview art cannot be submitted. Replace it first.|個人用素材を交換してください。",
          ),
        ),
        button(
          t("edit"),
          () => {
            dialog.close();
            openEditor();
          },
          "dark",
        ),
      );
      return;
    }
    const fields = wrap("send-fields");
    const controls = {};
    function input(key, label, max, value = "", choices = null) {
      const holder = create("label", "", tr(label)),
        el = create(choices ? "select" : "input");
      el.name = key;
      el.id = "post-" + key;
      if (!choices) el.maxLength = max;
      if (choices)
        for (const [id, caption] of choices) {
          const option = create("option", "", caption);
          option.value = id;
          el.append(option);
        }
      el.value = value;
      holder.append(el);
      fields.append(holder);
      controls[key] = el;
      return el;
    }
    input("title", "作品名|Name|作品名", 60, c.name);
    input(
      "author",
      "署名|Credit|作者",
      48,
      entries().some((e) => e.card.author === c.author) ? "" : c.author,
    );
    input(
      "kind",
      "分享类型|Primary type|投稿タイプ",
      20,
      "card",
      kinds.map((k) => [k, t(k)]),
    );
    input("license", "公开许可|License|ライセンス", 30, "", [
      ["", tr("请选择|Choose|選択")],
      ["CC-BY-4.0", "CC BY 4.0"],
      ["CC0-1.0", "CC0 1.0"],
      ["MIT", "MIT"],
    ]);
    input("tags", "标签（逗号分隔，最多5个）|Tags, max 5|タグ・5個まで", 104);
    input("description", "一句介绍|Description|紹介", 160);
    const source = input(
      "source",
      "原创说明、原作者或来源|Credits and source|出典・権利",
      240,
    );
    source.placeholder = tr(
      "例：角色自绘，背景为内置海岸|e.g. Original sprite, built-in coast|例：自作キャラ＋標準の背景",
    );
    const credits = library().credits;
    const originals = entries().filter(
      (e) =>
        e.community &&
        ((Array.isArray(credits) && credits.includes(e.id)) ||
          (e.card.author === c.author && e.card.name === c.name)),
    );
    if (originals.length) {
      const credit = originals
        .map((e) =>
          [e.card.author, e.card.name, e.card.license, e.source].join(" · "),
        )
        .join("; ");
      source.value = credit.length <= 240 ? credit : "";
      b.append(create("p", "credit", t("artSource") + " · " + credit));
    }
    source.parentElement.classList.add("span");
    b.append(fields);
    const agree = create("label", "agree"),
      check = create("input");
    check.type = "checkbox";
    check.id = "post-ok";
    agree.append(
      check,
      document.createTextNode(
        tr(
          "我有权按上述许可公开并允许他人使用这份作品的所有部件。|I can publish and allow reuse of every part under this license.|全素材の公開と再利用を許諾できます。",
        ),
      ),
    );
    b.append(agree);
    const feedback = create("p", "hint");
    feedback.setAttribute("role", "status");
    b.append(feedback);
    const links = wrap("work-actions"),
      saveBtn = button(
        tr("下载投稿包|Download submission|投稿データを保存"),
        () =>
          download(
            "pudding-workshop.json",
            new Blob([JSON.stringify(submission, null, 2)], {
              type: "application/json",
            }),
          ),
        "dark",
      );
    saveBtn.id = "submitFile";
    const git = link(
      "去 GitHub 投稿|Submit via GitHub|GitHub で投稿",
      root + "/issues/new",
    );
    git.id = "submitIssue";
    links.append(saveBtn, git);
    b.append(links);
    const addr = document.querySelector(
      'meta[name="pudding-connect"]',
    )?.content;
    const connected =
      location.protocol === "https:" &&
      addr &&
      /^https:\/\/[-a-z0-9.]+$/.test(addr) &&
      document.querySelector('meta[name="pudding-submissions"]')?.content ===
        "enabled";
    const form = create("form", "setup-auth"),
      data = create("input"),
      send = create(
        "button",
        "dark",
        tr("登录并预览投稿|Sign in to review|ログインして確認"),
      );
    send.id = "onlineSubmit";
    send.type = "submit";
    if (connected) {
      form.method = "post";
      form.action = addr + "/submit";
      form.target = "_blank";
      form.rel = "noopener";
      data.name = "submission";
      data.type = "hidden";
      form.append(
        data,
        send,
        hint(
          "发送到 " +
            addr +
            "，登录后核对署名再确认。提交不等于收录。|Review at " +
            addr +
            " before joining the queue. Not a public listing yet.|" +
            addr +
            " で審査提出を確認。公開は別です。",
        ),
      );
      b.append(form);
    }
    b.append(
      hint(
        "GitHub 投稿：下载后把文件作为附件或公开链接加到 Issue，检查后自行提交。Issue 公开可见，审核通过并发布后才会在广场展示。|On GitHub attach the download or a public file link and submit the public issue. Listing requires approval and site publication.|公開 Issue に添付またはリンクを追加。審査後に掲載。",
      ),
    );
    let submission;
    function update() {
      const val = (k) => controls[k].value.trim();
      const tags = val("tags")
        .split(/[,，]/)
        .map((s) => s.trim())
        .filter(Boolean);
      const recipe = {
        ...structuredClone(c),
        name: val("title"),
        author: val("author"),
        license: val("license"),
      };
      submission = {
        card: recipe,
        kind: val("kind"),
        tags,
        description: val("description"),
        source: val("source"),
        consent: check.checked,
      };
      const body = JSON.stringify(submission);
      const tooBig =
        new Blob([JSON.stringify(submission, null, 2)]).size >= 900000;
      const ready = !!(
        recipe.name &&
        recipe.author &&
        recipe.license &&
        submission.source &&
        check.checked &&
        tags.length <= 5 &&
        tags.every((v) => v.length <= 20) &&
        !tooBig
      );
      saveBtn.disabled = send.disabled = !ready;
      git.hidden = !ready;
      feedback.textContent = tooBig
        ? tr(
            "文件过大，请将内嵌素材缩小到 900 KB 以内。|Keep the file under 900 KB.|900 KB 以下にしてください。",
          )
        : ready
          ? tr(
              "确认内容后选一种投稿方式。下载只会保存在本机。|Choose one route. A download stays local.|投稿方法を選択。保存だけでは送信されません。",
            )
          : tr(
              "请补齐作品名、署名、来源、许可并确认授权。|Add a title, credit, source, license and consent.|名前・作者・出典・許諾を確認。",
            );
      if (ready) {
        data.value = body;
        const url = new URL(root + "/issues/new");
        url.searchParams.set("title", "[Workshop] " + recipe.name);
        url.searchParams.set(
          "body",
          "Type: " +
            submission.kind +
            "\nLicense: " +
            recipe.license +
            "\n\nAttach pudding-workshop.json (or a public link), a synthetic preview and attribution. Do not post tokens.",
        );
        git.href = url.href;
      } else data.value = "";
    }
    fields.oninput = fields.onchange = check.onchange = update;
    update();
  }
  function startSubmission() {
    const b = modal(t("submitWork"));
    const c = current();
    b.append(
      sample(c),
      create("b", "", c.name),
      hint(
        "先选择要投的作品。这里只准备内容，不会立即公开。|Choose what to submit. Nothing is published yet.|作品を選びます。まだ公開されません。",
      ),
    );
    b.append(
      button(
        tr("用当前草稿投稿|Submit current draft|現在の下書き"),
        submit,
        "dark",
      ),
      button(tr("导入 JSON 再编辑|Import JSON first|JSON から編集"), () => {
        dialog.close();
        importCard();
      }),
      button(t("edit"), () => {
        dialog.close();
        openEditor();
      }),
      button(t("rules"), rules, "ghost"),
    );
  }
  return {
    details,
    use,
    submit,
    embed,
    report,
    rules,
    startSubmission,
    partKey,
    cover,
  };
};
