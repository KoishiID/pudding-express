(() => {
  "use strict";
  const M = window.PUDDING,
    $ = (id) => document.getElementById(id),
    clone = structuredClone;
  const libKey = "pudding.studio.v1",
    dictionary = window.WORDS,
    gallery = window.CATALOG;
  let db = { stars: [], cards: [], parts: [], lang: "zh", draft: null };
  try {
    const stored = JSON.parse(localStorage.getItem(libKey));
    if (
      stored &&
      Array.isArray(stored.parts) &&
      Array.isArray(stored.cards) &&
      Array.isArray(stored.stars)
    )
      db = stored;
  } catch {}
  let lang = ["zh", "en", "ja"].includes(db.lang) ? db.lang : "zh",
    card = clone(gallery[0].card),
    tab = "gallery",
    category = "all",
    panel = "skin",
    step = 175,
    playing = false,
    timer,
    last = 0,
    uploadKey = "actor",
    undo = [],
    drag = null;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  const tr = (s) =>
    s.split("|")[["zh", "en", "ja"].indexOf(lang)] || s.split("|")[0];
  const t = (key) =>
    Object.hasOwn(dictionary, key) ? tr(dictionary[key]) : key;
  const create = (tag, cls = "", text = "") => {
    const n = document.createElement(tag);
    n.className = cls;
    n.textContent = text;
    return n;
  };
  function button(text, action, cls = "") {
    const el = create("button", cls, text);
    el.onclick = action;
    el.type = "button";
    return el;
  }
  function status(s) {
    const a = $("status");
    a.textContent = s;
    a.classList.add("live");
    clearTimeout(timer);
    timer = setTimeout(() => a.classList.remove("live"), 3300);
  }
  function persist() {
    try {
      localStorage.setItem(libKey, JSON.stringify(db));
      return true;
    } catch {
      status(t("offline"));
      return false;
    }
  }
  const options = {
    actor: Object.keys(M.actors),
    partner: ["none", ...Object.keys(M.actors)],
    scene: Object.keys(M.scenes),
    vehicle: Object.keys(M.vehicles),
    palette: Object.keys(M.palettes),
    items: Object.keys(M.items),
  };
  const fields = ["name", "author", "license", "title", "caption", "label"];
  function idOf(entry) {
    return entry.id || entry.names;
  }
  function change(fn, full = false) {
    undo.push(clone(card));
    if (undo.length > 36) undo.shift();
    fn();
    refresh(full);
  }
  function refresh(full = false) {
    $("undo").disabled = !undo.length;
    $("name").value = card.name;
    $("meter").textContent = "960 × " + (card.show_tools ? 444 : 360);
    if (full) controls();
    coords();
    draw();
    db.draft = clone(card);
    persist();
  }
  function chips(colors) {
    const wrap = create("div", "chips");
    for (const c of colors) {
      const el = create("span");
      el.style.background = c;
      wrap.append(el);
    }
    return wrap;
  }
  function modal(title) {
    $("dialogTitle").textContent = title;
    $("modal").classList.remove("course", "installer");
    const el = $("dialogBody");
    el.replaceChildren();
    if (!$("modal").open) $("modal").showModal();
    return el;
  }
  function guide(b) {
    const a = create("a", "", t("open"));
    a.href =
      "https://github.com/KoishiID/pudding-express/blob/feat/cart-embed/docs/STUDIO.md";
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    b.append(a);
  }
  function copyText(s) {
    if (!navigator.clipboard) {
      showCopy(s);
      return;
    }
    navigator.clipboard
      .writeText(s)
      .then(() => status(t("copied")))
      .catch(() => showCopy(s));
  }
  function showCopy(v) {
    const b = modal(t("copy"));
    let a = create("textarea");
    a.value = v;
    a.rows = 6;
    b.append(a);
    a.select();
  }
  function download(name, blob) {
    const a = create("a");
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  }
  function exportJson() {
    download(
      "pudding.json",
      new Blob([JSON.stringify(card, null, 2) + "\n"], {
        type: "application/json",
      }),
    );
  }
  function showExport() {
    const b = modal(t("export"));
    b.append(
      create("p", "hint", t("how")),
      button(t("download"), exportJson, "dark"),
      button(t("photo"), () =>
        $("art").toBlob((blob) => download("pudding.png", blob)),
      ),
      button(t("motion"), async (e) => {
        const btn = e.currentTarget;
        btn.disabled = true;
        playing = false;
        playState();
        try {
          const gif = await makeDemoGif(
            clone(card),
            (n) => (btn.textContent = t("progress") + " " + n + "%"),
          );
          download("pudding.gif", gif);
        } catch {
          status(t("bad"));
        } finally {
          btn.disabled = false;
          btn.textContent = t("motion");
        }
      }),
    );
    b.append(button(t("howto"), () => tutorial("json"), "explain"));
  }
  function showShare() {
    const b = modal(t("share"));
    b.append(create("p", "hint", t("privacy")));
    const url = new URL(location.href);
    url.hash = "card=" + encodeURIComponent(JSON.stringify(card));
    if (
      url.protocol === "https:" &&
      url.href.length < 4500 &&
      !Object.keys(card.assets).length
    )
      b.append(button(t("link"), () => copyText(url.href), "dark"));
    else b.append(create("p", "hint", t("sharefile")));
    b.append(button(t("download"), exportJson));
    guide(b);
  }
  async function validate(raw) {
    if (
      !raw ||
      typeof raw !== "object" ||
      Array.isArray(raw) ||
      raw.schema !== 1 ||
      JSON.stringify(raw).length > 1400000
    )
      throw Error();
    const c = {
      ...clone(M.defaults),
      mode: "auto",
      show_tools: false,
      name: "My card",
      author: "",
      license: "",
      assets: {},
      ...raw,
    };
    const allowed = new Set([
      ...Object.keys(M.defaults),
      "schema",
      "positions",
      "assets",
      "name",
      "author",
      "license",
      "mode",
      "show_tools",
      "colors",
    ]);
    if (Object.keys(raw).some((k) => !allowed.has(k))) throw Error();
    for (const [k, v] of Object.entries(options))
      if (!v.includes(c[k])) throw Error();
    if (
      !["en", "zh", "ja"].includes(c.locale) ||
      !["full", "auto", "compact"].includes(c.mode) ||
      typeof c.show_tools !== "boolean"
    )
      throw Error();
    for (const k of fields)
      if (typeof c[k] !== "string" || c[k].length > 80) throw Error();
    if (
      !Array.isArray(c.badges) ||
      c.badges.length !== 4 ||
      c.badges.some((v) => typeof v !== "string" || v.length > 26)
    )
      throw Error();
    if (
      "colors" in c &&
      (!Array.isArray(c.colors) ||
        c.colors.length !== 6 ||
        c.colors.some(
          (v) => typeof v !== "string" || !/^#[0-9a-f]{6}$/i.test(v),
        ))
    )
      throw Error();
    if (
      "positions" in c &&
      (!c.positions ||
        typeof c.positions !== "object" ||
        Array.isArray(c.positions))
    )
      throw Error();
    c.positions = { ...clone(M.anchors), ...c.positions };
    for (const [key, v] of Object.entries(c.positions)) {
      if (
        !Object.hasOwn(M.limits, key) ||
        !Array.isArray(v) ||
        v.length !== 2 ||
        !v.every(Number.isInteger)
      )
        throw Error();
      const [x1, x2, y1, y2] = M.limits[key];
      if (v[0] < x1 || v[0] > x2 || v[1] < y1 || v[1] > y2) throw Error();
    }
    if (
      !c.assets ||
      typeof c.assets !== "object" ||
      Array.isArray(c.assets) ||
      new Blob([JSON.stringify(c, null, 2)]).size > 1399990
    )
      throw Error();
    for (const [key, src] of Object.entries(c.assets)) {
      if (
        !Object.hasOwn(M.sizes, key) ||
        typeof src !== "string" ||
        src.length > 300000 ||
        !src.startsWith("data:image/png;base64,")
      )
        throw Error();
      const bytes = atob(src.split(",")[1]);
      if (!bytes.startsWith("\x89PNG\r\n\x1a\n") || bytes.includes("acTL"))
        throw Error();
      const dim = (n) =>
        [0, 1, 2, 3].reduce((v, i) => v * 256 + bytes.charCodeAt(n + i), 0);
      if (!M.sizes[key].some(([w, h]) => w === dim(16) && h === dim(20)))
        throw Error();
      const img = Paint.load(src);
      await img.decode();
      if (img.width !== dim(16) || img.height !== dim(20)) throw Error();
    }
    return c;
  }
  function apply(c) {
    card = clone(c);
    undo = [];
    panel = "skin";
    step = 175;
    playing = !reduce.matches;
    switchTo("edit");
    refresh(true);
  }
  function starButton(selected, fn) {
    const b = button(
      selected ? "♥" : "♡",
      fn,
      "heart" + (selected ? " saved" : ""),
    );
    b.setAttribute("aria-label", t("pref"));
    b.setAttribute("aria-pressed", String(selected));
    return b;
  }
  function browse() {
    const own = tab === "library",
      grid = $("grid");
    grid.replaceChildren();
    $("heading").textContent = t(own ? "library" : "gallery");
    $("lead").hidden = !own;
    $("lead").textContent = own ? t("collection") : "";
    $("categories").replaceChildren();
    const cats = own
      ? ["all", "mine", "actor", "scene", "palette", "vehicle", "items"]
      : [
          "all",
          "solo",
          "duo",
          "legacy",
          ...(gallery.some((e) => e.community) ? ["community"] : []),
        ];
    for (const k of cats)
      $("categories").append(
        button(
          !own && k === "all" ? t("picked") : t(k),
          () => {
            category = k;
            browse();
          },
          category === k ? "active" : "",
        ),
      );
    $("categories").append(
      button("↑ " + t("import"), () => $("import").click()),
    );
    const q = $("search").value.trim().toLowerCase();
    let set = own
      ? [...db.cards, ...gallery.filter((x) => db.stars.includes(x.id))]
      : gallery;
    if (own && category === "mine") set = db.cards;
    if (own && !["all", "mine"].includes(category)) set = [];
    for (const entry of set) {
      const c = entry.card;
      const title = entry.names ? tr(entry.names) : c.name;
      const hay = [
        title,
        c.title,
        c.author,
        c.name,
        entry.names,
        ...Object.keys(options).flatMap((k) => [c[k], t(c[k])]),
      ]
        .join(" ")
        .toLowerCase();
      const legacy = ["tide", "ember", "orbit"].includes(entry.id);
      if (
        !own &&
        ((category === "legacy" && !legacy) ||
          (legacy && !q && category !== "legacy"))
      )
        continue;
      if (!hay.includes(q) || (category === "community" && !entry.community))
        continue;
      if (
        (category === "solo" && c.partner !== "none") ||
        (category === "duo" && c.partner === "none")
      )
        continue;
      const a = create("article", "card"),
        preview = button("", () => apply(c), "arttile");
      preview.setAttribute("aria-label", title);
      const canvas = create("canvas");
      preview.append(canvas);
      Paint.thumbnail(canvas, c);
      const titlebar = create("div", "cardline"),
        words = create("div");
      words.append(
        create("h3", "", title),
        create("p", "meta", c.author || t("daily")),
      );
      titlebar.append(words);
      if (entry.local)
        titlebar.append(
          button(
            "×",
            () => {
              if (confirm(t("remove") + " " + title + "?")) {
                db.cards = db.cards.filter((v) => v.id !== entry.id);
                persist();
                browse();
              }
            },
            "heart",
          ),
        );
      else {
        const on = db.stars.includes(idOf(entry));
        titlebar.append(
          starButton(on, () => {
            db.stars = on
              ? db.stars.filter((v) => v !== entry.id)
              : [...db.stars, entry.id];
            if (persist()) status(t(on ? "removed" : "added"));
            browse();
          }),
        );
      }
      const foot = create("div", "cardbottom");
      foot.append(
        chips(Paint.colors(c)),
        button(t("help"), () => tutorial("start", c), "plain-link"),
        button(t("use"), () => apply(c), "dark"),
      );
      a.append(preview, titlebar, foot);
      grid.append(a);
    }
    if (own) {
      for (const part of db.parts) {
        const { key, val } = part;
        if (
          !Object.hasOwn(options, key) ||
          (!options[key].includes(val) && val !== "custom")
        )
          continue;
        if (
          !["all", key].includes(category) ||
          !(t(val) + " " + val).toLowerCase().includes(q)
        )
          continue;
        const item = create("article", "card"),
          cap = create("div", "cardline");
        cap.append(
          create("h3", "", t(key) + " / " + t(val)),
          starButton(true, () => {
            db.parts = db.parts.filter((v) => v !== part);
            persist();
            browse();
          }),
        );
        item.append(
          cap,
          val === "custom"
            ? localTile(key, part.data, false)
            : partTile(
                key,
                val,
                () => {
                  change(() => choose(key, val));
                  switchTo("edit");
                },
                false,
              ),
        );
        grid.append(item);
      }
    }
    if (!grid.children.length)
      grid.append(create("p", "empty", t(own && !q ? "empty" : "noResult")));
  }
  function switchTo(page) {
    tab = page;
    category = "all";
    $("search").value = "";
    $("browse").hidden = tab === "edit";
    $("editor").hidden = tab !== "edit";
    for (const [key, value] of Object.entries({
      explore: "gallery",
      design: "edit",
      favorites: "library",
    }))
      $(key).classList.toggle("active", value === page);
    if (tab === "edit") {
      refresh(true);
      playState();
    } else browse();
    window.scrollTo(0, 0);
  }
  function choose(key, val) {
    card[key] = val;
    if (key === "palette") delete card.colors;
    else if (key === "items")
      for (let i = 1; i <= 4; i++) delete card.assets["item-" + i];
    else delete card.assets[key];
  }
  function partTile(key, val, fn, hearts = true) {
    const holder = create(
        "div",
        "option" + (card[key] === val && !customPart(key) ? " chosen" : ""),
      ),
      b = button("", fn);
    b.dataset.part = key;
    b.dataset.value = val;
    if (key === "palette") b.append(chips(M.palettes[val]));
    else if (val !== "none") {
      const canvas = create("canvas");
      canvas.width = key === "scene" ? 142 : 64;
      canvas.height = 56;
      const ctx = canvas.getContext("2d");
      ctx.imageSmoothingEnabled = false;
      if (key === "scene")
        ctx.drawImage(Paint.load(M.scenes[val]), 92, 0, 210, 82, 0, 0, 142, 56);
      else if (key === "items")
        M.items[val].forEach((src, i) =>
          ctx.drawImage(
            Paint.load(src),
            8 + (i % 2) * 25,
            3 + Math.floor(i / 2) * 25,
            24,
            24,
          ),
        );
      else if (key === "vehicle")
        ctx.drawImage(Paint.load(M.vehicles[val]), 0, 13, 64, 32);
      else ctx.drawImage(Paint.load(M.actors[val]), 0, 0, 32, 28, 0, 0, 64, 56);
      b.append(canvas);
    } else b.append(create("span", "", "—"));
    b.append(create("span", "", t(val)));
    holder.append(b);
    if (val !== "none" && hearts) {
      const which = key === "partner" ? "actor" : key;
      const found = db.parts.find((p) => p.key === which && p.val === val);
      const star = starButton(!!found, () => {
        if (found) db.parts = db.parts.filter((p) => p !== found);
        else db.parts.push({ key: which, val });
        if (persist()) status(t(found ? "removed" : "added"));
        controls();
      });
      star.classList.add("star");
      holder.append(star);
    }
    return holder;
  }
  function customPart(key) {
    if (key === "palette") return card.colors;
    if (key === "items")
      return Object.keys(card.assets).some((k) => k.startsWith("item-"))
        ? [1, 2, 3, 4].map(
            (i) => card.assets["item-" + i] || M.items[card.items][i - 1],
          )
        : null;
    return card.assets[key];
  }
  function localTile(key, data, inStudio) {
    const holder = create("div", "option" + (inStudio ? " chosen" : ""));
    const b = button("", async () => {
      if (inStudio) {
        panel = "art";
        controls();
        return;
      }
      try {
        const next = clone(card);
        if (key === "palette") next.colors = clone(data);
        else if (key === "items")
          data.forEach((v, i) => (next.assets["item-" + (i + 1)] = v));
        else next.assets[key] = data;
        next.author = "";
        next.license = "";
        await validate(next);
        change(() => (card = next));
        switchTo("edit");
      } catch {
        status(t("bad"));
      }
    });
    b.dataset.custom = key;
    if (key === "palette") b.append(chips(data));
    else {
      const canvas = create("canvas");
      canvas.width = key === "scene" ? 142 : 64;
      canvas.height = 56;
      const ctx = canvas.getContext("2d");
      ctx.imageSmoothingEnabled = false;
      for (const [i, url] of (key === "items" ? data : [data]).entries()) {
        if (
          typeof url !== "string" ||
          !url.startsWith("data:image/png;base64,")
        )
          continue;
        const img = Paint.load(url);
        img
          .decode()
          .then(() => {
            if (key === "actor" || key === "partner")
              ctx.drawImage(img, 0, 0, 32, 28, 0, 0, 64, 56);
            else if (key === "items")
              ctx.drawImage(
                img,
                8 + (i % 2) * 25,
                3 + Math.floor(i / 2) * 25,
                24,
                24,
              );
            else ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
          })
          .catch(() => status(t("bad")));
      }
      b.append(canvas);
    }
    b.append(create("span", "", t("custom")));
    holder.append(b);
    if (inStudio) {
      const name = key === "partner" ? "actor" : key;
      const found = db.parts.find(
        (x) =>
          x.key === name &&
          x.val === "custom" &&
          JSON.stringify(x.data) === JSON.stringify(data),
      );
      const star = starButton(!!found, () => {
        if (found) db.parts = db.parts.filter((a) => a !== found);
        else db.parts.push({ key: name, val: "custom", data: clone(data) });
        if (persist()) status(t(found ? "removed" : "added"));
        controls();
      });
      star.classList.add("star");
      holder.append(star);
    }
    return holder;
  }
  function row(k) {
    const wrapper = create("div", "rowlist " + k);
    const localActors = k === "actor" || k === "partner" ? personal : [];
    if (
      customPart(k) &&
      !localActors.some((a) => a.card.assets.actor === customPart(k))
    )
      wrapper.append(localTile(k, customPart(k), true));
    for (const entry of localActors) {
      const url = entry.card.assets.actor;
      const el = localTile(k, url, true);
      el.classList.toggle("chosen", customPart(k) === url);
      const btn = el.querySelector("button");
      btn.querySelector("span").textContent = tr(entry.names).split(" · ")[0];
      btn.dataset.skin = entry.id;
      btn.onclick = () =>
        change(() => {
          card.assets[k] = url;
          if (k === "partner" && card.partner === "none")
            card.partner = "tabby";
          card.author = "";
          card.license = "Private preview only";
        }, true);
      wrapper.append(el);
    }
    const older = create("details", "old-actors");
    const archive = create("div", "rowlist");
    older.append(create("summary", "", t("alt")), archive);
    for (const val of options[k]) {
      const lessUsed =
        (k === "actor" || k === "partner") &&
        !["pudding", "none"].includes(val);
      const tile = partTile(k, val, () => {
        change(() => choose(k, val), true);
        if (k in M.anchors) {
          $("layer").value = k;
          coords();
        }
      });
      if (lessUsed && !tile.classList.contains("chosen")) archive.append(tile);
      else wrapper.append(tile);
    }
    if (archive.children.length) wrapper.append(older);
    return wrapper;
  }
  function selectValues(sel, values, chosen) {
    sel.replaceChildren();
    for (const k of values) {
      let o = create("option", "", t(k === "auto" ? "automatic" : k));
      o.value = k;
      sel.append(o);
    }
    sel.value = chosen;
  }
  function controls() {
    const p = $("panels"),
      out = $("controls"),
      layer = $("layer");
    p.replaceChildren();
    out.replaceChildren();
    selectValues(layer, Object.keys(M.anchors), layer.value || "actor");
    coords();
    for (const k of ["skin", "color", "words", "art"])
      p.append(
        button(
          t(k),
          () => {
            panel = k;
            controls();
          },
          panel === k ? "active" : "",
        ),
      );
    if (panel === "skin") {
      for (const k of ["actor", "partner", "vehicle", "items"])
        out.append(create("h4", "", t(k)), row(k));
    }
    if (panel === "color") {
      out.append(
        create("h4", "", t("scene")),
        row("scene"),
        create("h4", "", t("palette")),
        row("palette"),
      );
      const custom = create("div", "palrow");
      Paint.colors(card).forEach((hex, i) => {
        const input = create("input");
        input.type = "color";
        input.value = hex;
        input.setAttribute("aria-label", t("color") + " " + (i + 1));
        input.onchange = () =>
          change(() => {
            card.colors = [...Paint.colors(card)];
            card.colors[i] = input.value;
          }, true);
        custom.append(input);
      });
      out.append(create("h4", "", t("custom")), custom);
    }
    if (panel === "words") {
      const f = create("div", "fields");
      out.append(f);
      function field(k, value, cb, choices = null) {
        const wrap = create("label", "", t(k));
        const input = create(choices ? "select" : "input");
        input.dataset.field = k;
        if (choices) {
          selectValues(input, choices, value);
          input.onchange = () => change(() => cb(input.value), true);
        } else if (typeof value === "boolean") {
          input.type = "checkbox";
          input.checked = value;
          input.onchange = () => change(() => cb(input.checked), true);
        } else {
          input.maxLength = k === "badges" ? 26 : 64;
          input.value = value;
          input.onfocus = () => {
            undo.push(clone(card));
            if (undo.length > 36) undo.shift();
          };
          input.oninput = () => {
            cb(input.value);
            refresh();
          };
        }
        wrap.append(input);
        f.append(wrap);
      }
      for (const k of ["title", "caption", "label"])
        field(k, card[k], (v) => (card[k] = v));
      field("locale", card.locale, (v) => (card.locale = v), [
        "zh",
        "en",
        "ja",
      ]);
      field("mode", card.mode, (v) => (card.mode = v), [
        "auto",
        "full",
        "compact",
      ]);
      field("show_tools", card.show_tools, (v) => (card.show_tools = v));
      if (card.show_tools)
        card.badges.forEach((v, i) =>
          field("badges", v, (a) => (card.badges[i] = a)),
        );
      for (const key of ["author", "license"])
        field(key, card[key], (v) => (card[key] = v));
    }
    if (panel === "art") {
      out.append(create("p", "hint", t("privacy")));
      for (const [k, sizes] of Object.entries(M.sizes)) {
        out.append(
          create(
            "h4",
            "",
            t(k) + " · " + sizes.map((a) => a.join("×")).join(" / "),
          ),
        );
        const actions = create("div", "field-actions");
        actions.append(
          button(t("upload"), () => {
            uploadKey = k;
            $("image").click();
          }),
        );
        if (card.assets[k]) {
          const img = create("img");
          img.src = card.assets[k];
          img.style.maxWidth = "100%";
          out.append(img);
          actions.append(
            button(t("removeSlot"), () =>
              change(() => delete card.assets[k], true),
            ),
          );
        }
        out.append(actions);
      }
      out.append(button(t("import"), () => $("import").click()));
    }
  }
  function draw() {
    Paint.draw($("art"), card, step);
    $("time").value = step;
    $("clock").textContent = (step / 20).toFixed(2) + "s / 15.15s";
  }
  function playState() {
    $("play").textContent = playing ? "Ⅱ" : "▶";
    last = performance.now();
  }
  function coords() {
    const k = $("layer").value || "actor",
      v = card.positions[k];
    for (let j = 0; j < 2; j++) {
      const el = $(j ? "posy" : "posx");
      el.min = M.limits[k][j * 2];
      el.max = M.limits[k][j * 2 + 1];
      el.value = v[j];
    }
  }
  function move(x, y) {
    const k = $("layer").value,
      b = M.limits[k];
    card.positions[k] = [
      Math.max(b[0], Math.min(b[1], Math.round(x))),
      Math.max(b[2], Math.min(b[3], Math.round(y))),
    ];
    coords();
    draw();
  }
  function langSet() {
    document.documentElement.lang = lang === "zh" ? "zh-CN" : lang;
    $("language").value = lang;
    document
      .querySelectorAll("[data-msg]")
      .forEach((el) => (el.textContent = t(el.dataset.msg)));
    $("search").placeholder = t("search");
    $("previewLabel").textContent = t("preview");
    $("undo").title = t("undo");
    if (tab === "edit") controls();
    else browse();
  }
  function loop(now) {
    if (tab === "edit" && playing && !document.hidden && !$("modal").open) {
      const frames = Math.floor((now - last) / 50);
      if (frames > 0) {
        step = (step + Math.min(frames, 5)) % M.frames.length;
        last = now;
        draw();
      }
    }
    requestAnimationFrame(loop);
  }
  $("layer").onchange = coords;
  $("time").max = M.frames.length - 1;
  $("time").oninput = (e) => {
    step = +e.target.value;
    playing = false;
    playState();
    draw();
  };
  $("play").onclick = () => {
    playing = !playing;
    playState();
  };
  $("art").onpointerdown = (e) => {
    if (e.button !== 0) return;
    const key = $("layer").value;
    playing = false;
    playState();
    const a = $("art");
    a.setPointerCapture(e.pointerId);
    const b = a.getBoundingClientRect();
    drag = {
      id: e.pointerId,
      origin: [e.clientX, e.clientY],
      at: card.positions[key].slice(),
      scale: 480 / b.width,
    };
    undo.push(clone(card));
    if (undo.length > 36) undo.shift();
  };
  $("art").onpointermove = (e) => {
    if (!drag || drag.id !== e.pointerId) return;
    move(
      drag.at[0] + (e.clientX - drag.origin[0]) * drag.scale,
      drag.at[1] + (e.clientY - drag.origin[1]) * drag.scale,
    );
  };
  $("art").onlostpointercapture = () => {
    drag = null;
    refresh();
  };
  $("art").onkeydown = (e) => {
    const dirs = {
      ArrowUp: [0, -1],
      ArrowDown: [0, 1],
      ArrowLeft: [-1, 0],
      ArrowRight: [1, 0],
    };
    const d = dirs[e.key];
    if (!d) return;
    e.preventDefault();
    const [x, y] = card.positions[$("layer").value];
    change(() =>
      move(x + d[0] * (e.shiftKey ? 5 : 1), y + d[1] * (e.shiftKey ? 5 : 1)),
    );
  };
  $("posx").onchange = $("posy").onchange = () =>
    change(() => move(+$("posx").value, +$("posy").value));
  $("reset").onclick = () => change(() => move(...M.anchors[$("layer").value]));
  $("undo").onclick = () => {
    if (undo.length) {
      card = undo.pop();
      refresh(true);
    }
  };
  $("name").onchange = (e) =>
    change(() => (card.name = e.target.value.trim() || "My card"));
  $("language").onchange = (e) => {
    lang = db.lang = e.target.value;
    persist();
    langSet();
  };
  $("search").oninput = browse;
  $("new").onclick = () => {
    let c = clone(gallery[0].card);
    c.name = "My card";
    c.author = "";
    c.license = "";
    c.locale = lang;
    apply(c);
  };
  $("explore").onclick = $("back").onclick = () => switchTo("gallery");
  $("favorites").onclick = () => switchTo("library");
  $("design").onclick = () => switchTo("edit");
  $("save").onclick = () => {
    const existing = db.cards.find((x) => x.card.name === card.name);
    if (existing && !confirm(t("save") + " · " + card.name + "?")) return;
    if (existing) existing.card = clone(card);
    else
      db.cards.unshift({
        local: true,
        id: Date.now().toString(),
        card: clone(card),
      });
    if (persist()) status(t("saved"));
  };
  function tutorial(topic, selected = null) {
    window.openGuide({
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
      snapshot: () => clone(selected || card),
      inEditor: tab === "edit",
      intoStudio: () => {
        $("modal").close();
        if (selected) apply(selected);
        else switchTo("edit");
      },
      importFile: () => {
        $("modal").close();
        $("import").click();
      },
      exportMenu: showExport,
    });
  }
  $("help").onclick = () => tutorial("start");
  function install(first) {
    window.openInstall({
      first,
      lang,
      tr,
      t,
      modal,
      create,
      button,
      recipe: clone(card),
      exportJson,
      learn: () => tutorial("github"),
      edit: () => {
        $("modal").close();
        switchTo("edit");
      },
    });
  }
  $("begin").onclick = () => install(true);
  $("install").onclick = () => install(false);
  $("share").onclick = showShare;
  $("export").onclick = showExport;
  $("close").onclick = () => $("modal").close();
  $("wish").onclick = () => {
    let b = modal(t("wish"));
    const box = create("textarea");
    box.value = t("brief");
    box.rows = 7;
    b.append(
      box,
      button(t("copy"), () => copyText(box.value), "dark"),
      create("p", "hint", t("wishHelp")),
    );
    guide(b);
  };
  $("import").onchange = async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    e.target.value = "";
    try {
      if (f.size > 1400000) throw Error();
      apply(await validate(JSON.parse(await f.text())));
    } catch {
      status(t("bad"));
    }
  };
  $("image").onchange = async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    e.target.value = "";
    try {
      if (f.size > 220000) throw Error();
      const key = uploadKey,
        src = await new Promise((res, rej) => {
          const r = new FileReader();
          r.onload = () => res(r.result);
          r.onerror = rej;
          r.readAsDataURL(f);
        });
      let c = clone(card);
      c.assets[key] = src;
      c.author = "";
      c.license = "";
      await validate(c);
      change(() => (card = c), true);
    } catch {
      status(t("bad"));
    }
  };
  const personal = [];
  async function init() {
    await Paint.ready();
    const extra = [];
    for (const entry of window.LOCAL_CARDS || []) {
      const c = await validate(entry.card);
      if (!c.assets.actor) continue;
      const tile = { id: entry.id, names: entry.names, card: c };
      extra.push(tile);
      if (!c.assets.partner) personal.push(tile);
    }
    gallery.splice(1, 0, ...extra);
    for (const entry of window.COMMUNITY || []) {
      if (!/^community-[a-z0-9-]+$/.test(entry.id)) continue;
      gallery.push({
        id: entry.id,
        card: await validate(entry.card),
        community: true,
      });
    }
    const ctx = $("logo").getContext("2d");
    ctx.drawImage(Paint.load(M.actors.pudding), 0, 0, 32, 28, 0, 0, 32, 28);
    try {
      db.cards = await Promise.all(
        db.cards.map(async (x) => ({
          id: x.id,
          local: true,
          card: await validate(x.card),
        })),
      );
      if (db.draft) card = await validate(db.draft);
    } catch {
      db.cards = [];
      status(t("bad"));
    }
    langSet();
    switchTo("gallery");
    if (location.hash.startsWith("#card=")) {
      try {
        const incoming = await validate(
          JSON.parse(decodeURIComponent(location.hash.slice(6))),
        );
        apply(incoming);
      } catch {
        status(t("bad"));
      }
    }
    requestAnimationFrame(loop);
  }
  init().catch((e) => {
    console.error(e);
    status(t("bad"));
  });
})();
