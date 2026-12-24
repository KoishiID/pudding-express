// A task is private input for a user's own agent. A Studio card is a separate output.
window.startCreator = function ({
  t,
  tr,
  modal,
  create,
  button,
  download,
  validate,
  base,
  commit,
}) {
  const body = modal(t("creator")),
    dialog = document.getElementById("modal");
  dialog.classList.add("creator-pop");
  const demo = window.POSTBUD;
  const tip = (message) => create("p", "hint", tr(message));
  const tabs = create("div", "creator-tabs"),
    view = create("div", "creator-view");
  const send = button(tr("交给 Agent|Prepare task|依頼を作る"), () =>
      prepare(),
    ),
    receive = button(tr("接收作品|Review result|作品を受け取る"), () =>
      review(),
    );
  send.id = "taskTab";
  receive.id = "resultTab";
  tabs.append(send, receive);
  body.append(tabs, view);
  const help = create(
    "a",
    "creator-guide",
    tr("第一次使用？看完整示范|First time? View the guide|作例を見る"),
  );
  help.href =
    "https://github.com/KoishiID/pudding-express/blob/feat/cart-embed/docs/CREATOR.md";
  help.target = "_blank";
  help.rel = "noopener noreferrer";
  body.append(help);
  let reference = "",
    role = "actor",
    wish = "",
    version = 0;
  dialog.addEventListener(
    "close",
    () => {
      version++;
      reference = "";
      wish = "";
      view.replaceChildren();
    },
    { once: true },
  );
  function stage(first) {
    version++;
    dialog.scrollTop = 0;
    view.replaceChildren();
    send.classList.toggle("active", first);
    receive.classList.toggle("active", !first);
    send.setAttribute("aria-pressed", String(first));
    receive.setAttribute("aria-pressed", String(!first));
  }
  function picker(accept, id, label, fn) {
    const input = create("input");
    input.type = "file";
    input.id = id;
    input.accept = accept;
    input.hidden = true;
    const hit = button(label, () => input.click(), "creator-picker");
    hit.id = id + "Picker";
    input.onchange = () => {
      const f = input.files[0];
      input.value = "";
      if (f) fn(f);
    };
    hit.ondragover = (e) => {
      e.preventDefault();
      hit.classList.add("dragging");
    };
    hit.ondragleave = () => hit.classList.remove("dragging");
    hit.ondrop = (e) => {
      e.preventDefault();
      hit.classList.remove("dragging");
      const f = e.dataTransfer.files[0];
      if (f) fn(f);
    };
    const wrap = create("div", "creator-file");
    wrap.append(input, hit);
    return { wrap, hit };
  }
  function previewCard(card) {
    const canvas = create("canvas", "creator-design");
    Paint.thumbnail(canvas, card);
    return canvas;
  }
  function prepare() {
    stage(true);
    const example = create("div", "creator-demo"),
      photo = create("img"),
      info = create("div");
    photo.src = demo.reference;
    photo.alt = tr("橘子邮差原稿|Postbud reference|参考イラスト");
    const sample = button(
      tr("试用橘子邮差|Try Postbud|作例を試す"),
      () => review(demo.card),
      "ghost",
    );
    sample.id = "creatorExample";
    info.append(
      create("b", "", tr("原图与成品|Reference and result|参考画像と完成品")),
      sample,
    );
    example.append(photo, previewCard(demo.card), info);
    const form = create("div", "creator-form"),
      details = create("div", "creator-fields");
    const notice = create("p", "creator-note");
    notice.setAttribute("role", "status");
    const { wrap, hit } = picker(
      "image/png,image/jpeg,image/webp",
      "wishReference",
      "",
      read,
    );
    function showImage() {
      hit.replaceChildren();
      if (reference) {
        const img = create("img");
        img.alt = tr("你的参考图|Your reference|参考画像");
        img.src = reference;
        hit.append(img);
      } else hit.append(create("strong", "creator-plus", "+"));
      hit.append(
        create(
          "b",
          "",
          reference
            ? tr("换一张图|Change image|画像を変更")
            : tr("选择或拖入参考图|Choose or drop an image|画像を選択"),
        ),
        create("small", "", "PNG · JPG · WebP"),
      );
    }
    showImage();
    const buttons = create("div", "creator-roles");
    for (const k of ["actor", "partner"]) {
      const pick = button(t(k), () => {
        role = k;
        for (const el of buttons.children) {
          el.classList.toggle("active", el === pick);
          el.setAttribute("aria-pressed", String(el === pick));
        }
        update();
      });
      pick.classList.toggle("active", role === k);
      pick.dataset.role = k;
      pick.setAttribute("aria-pressed", String(role === k));
      buttons.append(pick);
    }
    const request = create("textarea");
    request.id = "creatorWish";
    request.rows = 3;
    request.maxLength = 800;
    request.value = wish;
    request.placeholder = tr(
      "例：保留两片绿叶和红围巾，接货时眯眼笑。|Keep the green leaves and scarf. Smile on catch.|例：葉と赤いマフラーを残して受取時に笑う。",
    );
    request.setAttribute("aria-label", tr("创作要求|Art direction|制作メモ"));
    request.oninput = () => {
      wish = request.value;
      update();
    };
    const tag = create(
      "span",
      "creator-base",
      tr("沿用当前搭配 · |Keep this design · |現在の設定 · ") + base.name,
    );
    details.append(tag, buttons, request);
    form.append(wrap, details);
    const actions = create("div", "creator-actions");
    const save = button(
      tr("下载创作任务|Download task|依頼を保存"),
      () => {
        if (reference) download("pudding-wish.json", packet());
      },
      "dark",
    );
    save.id = "saveWish";
    const brief = button(
      tr("复制给 Agent 的话|Copy instructions|依頼文をコピー"),
      async () => {
        const msg = tr(
          "请在 Pudding Express 项目里按 skills/pudding-creator/SKILL.md 处理附件 pudding-wish.json。先看参考图，按指定角色绘制四帧，保持其他搭配，检查成片和局部，交回 pudding.json、GIF 与实机对照图。不要发布。|Use skills/pudding-creator/SKILL.md in Pudding Express with the attached pudding-wish.json. Inspect the reference, draw four poses for the chosen role, preserve the rest and inspect the real GIF. Return pudding.json, GIF and proof.png. Do not publish.|Pudding Express の skills/pudding-creator/SKILL.md に従い、添付の pudding-wish.json の画像を確認して指定したキャラの4コマを作成。実際の GIF を確認し、設定と画像を返してください。公開はしないでください。",
        );
        try {
          await navigator.clipboard.writeText(msg);
          notice.textContent = t("copied");
        } catch {
          let area = view.querySelector("#manualBrief");
          if (!area) {
            area = create("textarea");
            area.id = "manualBrief";
            area.rows = 4;
            area.readOnly = true;
            view.append(area);
          }
          area.value = msg;
          area.select();
        }
      },
    );
    brief.id = "copyWish";
    actions.append(save, brief);
    const statement = tip(
      "网页只在本机准备任务，不会自动画图或上传。任务含参考图和当前配方，请只发给可信、能看图并执行代码的 Agent。|This page prepares a local task, not a generated image. Share the file, including your image and recipe, only with a trusted visual coding agent.|画像と設定を端末でまとめます。自動送信しません。信頼できる画像対応の Agent に渡してください。",
    );
    view.append(example, form, statement, actions, notice);
    function packet() {
      return new Blob(
        [
          JSON.stringify({
            format: "pudding-wish/1",
            slot: role,
            request: wish.trim(),
            reference,
            card: base,
          }),
        ],
        { type: "application/json" },
      );
    }
    function update() {
      const large = reference && packet().size > 12000000;
      save.disabled = !reference || !!large;
      notice.textContent = large
        ? t("bad")
        : reference
          ? tr(
              "下载后，把任务文件和复制的这句话一起发给 Agent。|Send the file and copied instructions together.|保存したファイルと依頼文を渡します。",
            )
          : "";
    }
    async function read(file) {
      const id = ++version;
      reference = "";
      showImage();
      update();
      let image;
      try {
        if (
          !["image/png", "image/jpeg", "image/webp"].includes(file.type) ||
          file.size > 12000000
        )
          throw Error();
        image = await createImageBitmap(file);
        if (id !== version) return;
        if (image.width * image.height > 16000000) throw Error();
        const ratio = Math.min(1, 1280 / Math.max(image.width, image.height));
        const buffer = create("canvas");
        buffer.width = Math.max(1, Math.round(image.width * ratio));
        buffer.height = Math.max(1, Math.round(image.height * ratio));
        buffer
          .getContext("2d")
          .drawImage(image, 0, 0, buffer.width, buffer.height);
        reference = buffer.toDataURL("image/png");
        showImage();
        update();
      } catch {
        if (id === version)
          notice.textContent = tr(
            "请换一张不超过 12 MB、1600 万像素的静态图片。|Choose a still image up to 12 MB and 16 MP.|12 MB・1600万画素以下の静止画を選択。",
          );
      } finally {
        image?.close();
      }
    }
    update();
  }
  function review(sample) {
    stage(false);
    const report = create("p", "creator-note");
    report.setAttribute("role", "status");
    const pane = create("div", "creator-result");
    const { wrap } = picker(
      ".json,application/json",
      "wishResult",
      tr(
        "选择或拖入 Agent 返回的 pudding.json|Choose or drop the returned pudding.json|完成した pudding.json を選択",
      ),
      async (file) => {
        const id = ++version;
        pane.replaceChildren();
        report.textContent = "";
        try {
          if (file.size > 1400000) throw Error();
          const raw = JSON.parse(await file.text());
          if (raw?.format === "pudding-wish/1") {
            if (id === version)
              report.textContent = tr(
                "这是含参考图的任务，不是成品。请选 Agent 返回的 pudding.json。|This is the input task. Choose the finished pudding.json.|依頼ファイルです。完成品を選択。",
              );
            return;
          }
          await show(raw, id, false);
        } catch {
          if (id === version) report.textContent = t("bad");
        }
      },
    );
    view.append(wrap, report, pane);
    async function show(raw, id, isSample) {
      const next = await validate(raw);
      if (id !== version) return;
      const slots = ["actor", "partner"].filter((k) => next.assets[k]);
      if (!slots.length) throw Error();
      const cards = create("div", "creator-pair");
      for (const [label, c] of [
        [tr("当前搭配|Current|現在"), base],
        [
          isSample
            ? tr("原创示例|Example|作例")
            : tr("收到的作品|Returned design|完成品"),
          next,
        ],
      ]) {
        const item = create("div");
        item.append(create("b", "", label), previewCard(c));
        cards.append(item);
      }
      pane.append(cards);
      for (const k of slots) {
        const el = create("div", "pose-view"),
          img = create("img");
        img.src = next.assets[k];
        img.alt = t(k);
        el.append(create("span", "", t(k)), img);
        pane.append(el);
      }
      const changed = [];
      for (const k of [
        "actor",
        "partner",
        "scene",
        "vehicle",
        "items",
        "palette",
        "words",
        "layout",
      ]) {
        const subset = (c) =>
          k === "words"
            ? [c.title, c.caption, c.label, c.locale, c.badges, c.show_tools]
            : k === "palette"
              ? Paint.colors(c)
              : k === "items"
                ? [c.items, ...[1, 2, 3, 4].map((n) => c.assets["item-" + n])]
                : k === "layout"
                  ? Object.keys(window.PUDDING.anchors).map(
                      (n) => c.positions[n],
                    )
                  : [c[k], c.assets[k]];
        if (JSON.stringify(subset(base)) !== JSON.stringify(subset(next)))
          changed.push(k === "layout" ? t("layer") : t(k));
      }
      const changes = create(
        "p",
        "hint",
        changed.length
          ? tr("画面变化：|Visual changes: |変更：") + changed.join(" · ")
          : tr("画面设置相同|Same visual settings|表示設定は同じです"),
      );
      changes.id = "recipeChanges";
      pane.append(changes);
      const install = button(
        tr("使用整套|Use full design|全体を適用"),
        () => commit(next),
        "dark",
      );
      install.id = "acceptAll";
      const actions = create("div", "creator-actions");
      for (const k of slots) {
        const single = button(
          tr("只换|Only |この部品のみ：") + t(k),
          async () => {
            const applied = structuredClone(base);
            applied.assets[k] = next.assets[k];
            if (k === "partner" && applied.partner === "none")
              applied.partner =
                next.partner === "none" ? "tabby" : next.partner;
            applied.author = "";
            applied.license = "Private preview only";
            try {
              const checked = await validate(applied);
              if (id === version) commit(checked);
            } catch {
              report.textContent = t("bad");
            }
          },
        );
        single.dataset.accept = k;
        actions.append(single);
      }
      actions.append(install);
      pane.append(
        actions,
        tip(
          "仅预览不会改草稿。只换角色会保留原搭配；套用后可在工作台撤销。|Preview leaves your draft intact. A single role keeps the rest. Undo in Studio.|プレビューでは下書きは変わりません。適用後も取り消せます。",
        ),
      );
    }
    if (sample)
      show(sample, version, true).catch(() => (report.textContent = t("bad")));
  }
  prepare();
};
