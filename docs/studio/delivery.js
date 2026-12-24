// A delivered file starts on the exact encoded loop. Only an explicit edit opens Studio.
window.openDelivery = async function ({
  payload,
  validate,
  apply,
  create,
  button,
  tr,
  t,
  edit,
  hasDraft,
  download,
}) {
  const raw = JSON.parse(
    new TextDecoder("utf-8", { fatal: true }).decode(
      Uint8Array.from(atob(payload.content.textContent.trim()), (c) =>
        c.charCodeAt(0),
      ),
    ),
  );
  payload.remove();
  const design = await validate(raw.card);
  for (const [key, prefix] of Object.entries({
    gif: "data:image/gif;base64,",
    still: "data:image/png;base64,",
    proof: "data:image/png;base64,",
  })) {
    if (typeof raw[key] !== "string" || !raw[key].startsWith(prefix))
      throw Error("Invalid local image");
  }
  const original = structuredClone(design);
  const main = document.querySelector("main"),
    port = document.getElementById("port");
  const cover = create("section", "parcel");
  cover.id = "parcel";
  main.before(cover);
  const home = button(
    tr("看原作|Original|元の作品"),
    () => show(),
    "parcel-home",
  );
  home.id = "viewOriginal";
  document.querySelector("header .right").prepend(home);
  const top = create("div", "parcel-top"),
    caption = create("div");
  const title =
    design.name === "My card" || !design.name
      ? design.title || "Pudding Express"
      : design.name;
  caption.append(
    create("span", "parcel-eyebrow", "PUDDING EXPRESS   /   STUDIO"),
    create("h1", "", title),
  );
  const go = button(
    tr("继续编辑|Keep editing|編集する"),
    () => {
      hide();
      if (!opened) {
        apply(structuredClone(original));
        opened = true;
      } else edit();
    },
    "dark",
  );
  go.id = "editDelivery";
  top.append(caption, go);
  const image = create("img", "parcel-art");
  image.id = "deliveryArt";
  image.alt = title;
  const switcher = create("div", "parcel-switch");
  const tabs = [
    ["gif", tr("播放动画|Animation|アニメ")],
    ["still", tr("静态图|Still|静止画")],
    ["proof", tr("检查四个动作|Pose check|動きを確認")],
  ];
  const buttons = new Map();
  const saveImage = create("a", "parcel-save");
  saveImage.id = "saveOriginal";
  function select(key) {
    image.src = raw[key];
    saveImage.href = raw[key];
    saveImage.download =
      key === "gif"
        ? "pudding.gif"
        : key === "still"
          ? "pudding.png"
          : "proof.png";
    saveImage.textContent =
      tr("下载|Save |保存 ") + (key === "gif" ? " GIF" : " PNG");
    for (const [id, el] of buttons) {
      el.setAttribute("aria-pressed", String(id === key));
      el.classList.toggle("active", id === key);
    }
  }
  for (const [id, label] of tabs) {
    const el = button(label, () => select(id));
    el.dataset.delivery = id;
    buttons.set(id, el);
    switcher.append(el);
  }
  const controls = create("div", "parcel-controls");
  controls.append(switcher, saveImage);
  const about = create("div", "parcel-note");
  about.append(
    create(
      "span",
      "",
      [
        design.author,
        design.license,
        tr("演示日历|Sample calendar|見本のカレンダー"),
      ]
        .filter(Boolean)
        .join(" · "),
    ),
    button(
      t("download"),
      () =>
        download(
          "pudding.json",
          new Blob([JSON.stringify(raw.card, null, 2) + "\n"], {
            type: "application/json",
          }),
        ),
      "ghost",
    ),
  );
  cover.append(top, image, controls, about);
  let opened = hasDraft;
  if (hasDraft) {
    const resume = button(
      tr("以原作为新稿|Start from original|元の作品に戻す"),
      () => {
        if (
          !confirm(
            tr(
              "替换当前草稿？已保存的作品不受影响。|Replace the draft? Saved cards will stay.|下書きを置き換えますか？保存済み作品には影響しません。",
            ),
          )
        )
          return;
        hide();
        apply(structuredClone(original));
        opened = true;
      },
      "ghost",
    );
    resume.id = "resetDelivery";
    about.append(resume);
    go.textContent = tr("继续上次编辑|Resume draft|前回の編集を再開");
  }
  function show() {
    main.hidden = true;
    cover.hidden = false;
    home.hidden = true;
    document.body.classList.add("on-parcel");
    document.title = title + " · Pudding Express";
    window.scrollTo(0, 0);
  }
  function hide() {
    cover.hidden = true;
    main.hidden = false;
    home.hidden = false;
    document.body.classList.remove("on-parcel");
    port.hidden = false;
  }
  show();
  select(
    matchMedia("(prefers-reduced-motion: reduce)").matches ? "still" : "gif",
  );
};
