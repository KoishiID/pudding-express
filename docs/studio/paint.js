// Canvas uses the same 480 x 180 logical grid as the Python renderer.
window.Paint = (() => {
  const M = window.PUDDING,
    pool = new Map();
  const load = (url) => {
    if (!pool.has(url)) {
      const img = new Image();
      img.src = url;
      pool.set(url, img);
    }
    return pool.get(url);
  };
  async function ready() {
    const urls = [
      ...Object.values(M.actors),
      ...Object.values(M.vehicles),
      ...Object.values(M.scenes),
      ...Object.values(M.items).flat(),
    ];
    await Promise.all(urls.map((src) => load(src).decode()));
  }
  const colors = (c) => c.colors || M.palettes[c.palette];
  function sprite(c, key) {
    const table =
      key === "scene" ? M.scenes : key === "vehicle" ? M.vehicles : M.actors;
    return load(c.assets?.[key] || table[c[key]]);
  }
  function item(c, level) {
    return load(c.assets?.["item-" + level] || M.items[c.items][level - 1]);
  }
  function draw(canvas, c, i = 180, cover = false) {
    const w = 960,
      h = c.show_tools && !cover ? 444 : 360;
    if (canvas.width !== w) canvas.width = w;
    if (canvas.height !== h) canvas.height = h;
    const g = canvas.getContext("2d", { willReadFrequently: true });
    g.setTransform(2, 0, 0, 2, 0, 0);
    g.imageSmoothingEnabled = false;
    const p = c.positions,
      [bg, tile, fg, accent, hot, rule] = colors(c);
    const [gx, gy] = p.calendar;
    const rect = (x, y, width, height, fill) => {
      g.fillStyle = fill;
      g.fillRect(Math.round(x), Math.round(y), width, height);
    };
    const label = (xy, t, size, fill, align = "left", max = 420) => {
      g.font = "600 " + size + 'px "Segoe UI", "Microsoft YaHei",sans-serif';
      g.fillStyle = fill;
      g.textAlign = align;
      g.textBaseline = "middle";
      g.fillText(t, xy[0], xy[1], max);
    };
    const [j, tick, x] = M.frames[i % M.frames.length];
    const [ox, vy] = p.vehicle,
      vx = x + ox;
    rect(0, 0, 480, h / 2, bg);
    g.drawImage(sprite(c, "scene"), ...p.scene);
    for (let x = 0; x < 480; x += 9) rect(x, 1, 9, 1, x % 18 ? hot : accent);
    for (let k = 0; k < M.days; k++) {
      let x = gx + 8 * Math.floor(k / 7),
        y = gy + 8 * (k % 7);
      rect(x - 2, y - 3, 4, 6, tile);
      rect(x - 3, y - 2, 6, 4, tile);
    }
    const months = [
      "JAN",
      "FEB",
      "MAR",
      "APR",
      "MAY",
      "JUN",
      "JUL",
      "AUG",
      "SEP",
      "OCT",
      "NOV",
      "DEC",
    ];
    let last = -1;
    for (let n = 0; n < 53; n++) {
      const m = new Date(Date.UTC(2025, 0, 8 + 7 * n)).getUTCMonth();
      if (m !== last)
        label(
          [gx - 3 + 8 * n, gy - 8],
          c.locale === "en" ? months[m] : String(m + 1).padStart(2, "0"),
          6,
          fg,
        );
      last = m;
    }
    label(p.title, c.title, 10, fg, "left", 155);
    label(p.caption, c.caption, 7.5, accent, "left", 438);
    const waiting = tick >= 0;
    let score = 0;
    const landed = [],
      flying = [],
      hits = new Map();
    if (waiting) {
      let cx = x + gx - 32;
      g.strokeStyle = accent;
      g.lineWidth = 1;
      g.strokeRect(cx - 12.5, gy - 4.5, 25, 57);
      for (let y = gy + 55; y < vy - 16; y += 5) rect(cx, y, 1, 1, accent);
    }
    M.stops.forEach((stop, s) =>
      stop.drops.forEach(([col, row, lv, amount, launch, land]) => {
        const u = gx + 8 * col,
          v = gy + 8 * row;
        if (s < j || (s === j && tick >= land)) {
          rect(u - 2, v - 2, 5, 5, [rule, accent, hot, fg][lv - 1]);
          landed.push(lv);
          score += amount;
          if (s === j && tick - land <= 8)
            hits.set(tick - land, (hits.get(tick - land) || 0) + amount);
        } else if (s === j && tick >= launch) {
          const age = tick - launch,
            r = age / (land - launch),
            lane = (u - gx + 32 - stop.x) / 8;
          const xx =
            stop.x +
            lane * (8 * (1 - r) + 6 * r + 26 * Math.sin(Math.PI * r)) +
            (gx - 32) * (1 - r) +
            ox * r;
          const yy =
            44 +
            row * 8 +
            (142 - 44 - row * 8) * r * r -
            9 * Math.sin(Math.PI * r) +
            (gy - 44) * (1 - r) +
            (vy - 146) * r;
          flying.push([
            lv,
            Math.round(xx),
            Math.round(yy),
            10 + Math.min(age, 18 - age),
          ]);
        } else g.drawImage(item(c, lv), u - 3, v - 3, 7, 7);
      }),
    );
    const hit = Math.min(99, ...hits.keys()),
      bounce = [2, 2, 1, -1, 0][hit] || 0,
      pose = waiting ? (hit < 4 ? 3 : 0) : 1 + (Math.floor(i / 3) % 2);
    rect(vx - 22, vy + 5, 14, 2, hot);
    for (const key of ["partner", "actor"]) {
      if (c[key] === "none" && !c.assets?.[key]) continue;
      const img = sprite(c, key);
      g.drawImage(
        img,
        img.width > 32 ? pose * 32 : 0,
        0,
        32,
        28,
        x + p[key][0],
        p[key][1] - (pose === 1 ? 1 : 0),
        32,
        28,
      );
    }
    const spots = [
      [0, -4],
      [-9, -4],
      [9, -4],
      [-4, -11],
      [5, -11],
    ];
    landed
      .reverse()
      .slice(0, 5)
      .forEach((lv, k) =>
        g.drawImage(
          item(c, lv),
          vx + spots[k][0] - 5,
          vy + spots[k][1] - 5 + bounce,
          10,
          10,
        ),
      );
    g.drawImage(sprite(c, "vehicle"), vx - 16, vy + bounce);
    for (const [level, u, v, size] of flying)
      g.drawImage(item(c, level), u - (size >> 1), v - (size >> 1), size, size);
    label(p.score, score + "/" + M.total, 10, hot, "right", 85);
    if (waiting && c.label)
      label(
        p.label,
        c.label + " " + String(j + 1).padStart(2, "0") + "/03",
        8,
        accent,
        "center",
        105,
      );
    if (hit < 9)
      label([vx, vy - 25 - hit], "+" + hits.get(hit), 11, hot, "center");
    if (c.show_tools && !cover) {
      rect(0, 180, 480, 42, bg);
      rect(0, 180, 480, 1, rule);
      c.badges.forEach((word, k) => {
        if (k) rect(k * 120, 190, 1, 22, rule);
        label(
          [k * 120 + 60, 201],
          word,
          11,
          k % 2 ? fg : accent,
          "center",
          101,
        );
      });
    }
  }
  function thumbnail(canvas, c) {
    // Use a landscape crop as a cover. Full calendars are available in Studio.
    canvas.width = 480;
    canvas.height = 210;
    const g = canvas.getContext("2d");
    g.imageSmoothingEnabled = false;
    const [base, , fg, accent, hot] = colors(c);
    g.fillStyle = base;
    g.fillRect(0, 0, 480, 210);
    const scene = sprite(c, "scene"),
      center = { shrine: 316, bakery: 237, coast: 317, canteen: 285 }[c.scene];
    g.drawImage(
      scene,
      Math.max(0, Math.min(288, center - 96)),
      0,
      192,
      82,
      0,
      5,
      480,
      205,
    );
    const pair = c.partner !== "none" || c.assets?.partner;
    const vx = pair ? 339 : 303;
    const shadow = (x, w) => {
      g.fillStyle = "#0c18284d";
      g.fillRect(x - w, 158, 2 * w, 6);
    };
    const drawActor = (key, x) => {
      shadow(x + 4, 47);
      g.drawImage(sprite(c, key), 0, 0, 32, 28, x - 64, 52, 128, 112);
    };
    if (pair) drawActor("partner", vx - 208);
    g.fillStyle = hot;
    g.fillRect(vx - 88, 124, 54, 7);
    drawActor("actor", vx - 112);
    shadow(vx, 60);
    for (const [i, dx, dy] of [
      [1, -21, 75],
      [2, 20, 80],
      [3, -34, 100],
      [4, 10, 102],
    ])
      g.drawImage(item(c, i), vx + dx - 20, dy - 22, 44, 44);
    g.drawImage(sprite(c, "vehicle"), vx - 64, 101, 128, 64);
    for (const [x, y] of [
      [vx + 65, 69],
      [vx - 65, 59],
      [vx + 81, 101],
    ]) {
      g.fillStyle = accent;
      g.fillRect(x - 2, y - 6, 4, 12);
      g.fillRect(x - 6, y - 2, 12, 4);
      g.fillStyle = fg;
      g.fillRect(x - 2, y - 2, 4, 4);
    }
    g.fillStyle = base;
    g.fillRect(0, 0, 480, 8);
    for (let x = 0; x < 480; x += 24) {
      g.fillStyle = x % 48 ? hot : accent;
      g.fillRect(x, 0, 24, 5);
    }
  }
  return { load, ready, draw, thumbnail, colors, sprite, item };
})();
