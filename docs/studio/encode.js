// A small GIF89a writer for the static site. Use a fixed demo palette and LZW blocks.
window.makeDemoGif = async function (card, progress) {
  const c = document.createElement("canvas"),
    M = window.PUDDING,
    chunks = [];
  const push = (...arr) => chunks.push(new Uint8Array(arr));
  const word = (a) => [a & 255, a >> 8];
  const frameCount = M.frames.length;
  const step = card.mode === "compact" ? 4 : 2;
  function encode(data) {
    const bytes = [],
      table = new Map();
    let bits = 9,
      next = 258,
      buf = 0,
      count = 0;
    function put(n) {
      buf |= n << count;
      count += bits;
      while (count >= 8) {
        bytes.push(buf & 255);
        buf >>>= 8;
        count -= 8;
      }
    }
    put(256);
    let sym = data[0];
    for (let i = 1; i < data.length; i++) {
      let idx = (sym << 8) | data[i],
        code = table.get(idx);
      if (code !== undefined) {
        sym = code;
        continue;
      }
      put(sym);
      if (next === 1 << bits && bits < 12) bits++;
      if (next < 4096) table.set(idx, next++);
      else {
        put(256);
        table.clear();
        bits = 9;
        next = 258;
      }
      sym = data[i];
    }
    put(sym);
    if (next === 1 << bits && bits < 12) bits++;
    put(257);
    if (count) bytes.push(buf & 255);
    push(8);
    const array = new Uint8Array(bytes);
    for (let i = 0; i < array.length; i += 255) {
      const block = array.subarray(i, i + 255);
      push(block.length);
      chunks.push(block);
    }
    push(0);
  }
  const sampled = new Map();
  const calc = (r, g, b) => r * 65536 + g * 256 + b;
  function pixels(i) {
    Paint.draw(c, card, i);
    return c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
  }
  for (const i of [20, 72, 85, 178, 261]) {
    const px = pixels(i);
    for (let k = 0; k < px.length; k += 4) {
      const rgb = calc(px[k], px[k + 1], px[k + 2]);
      sampled.set(rgb, (sampled.get(rgb) || 0) + 1);
    }
  }
  const palette = [...sampled]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 256)
    .map(([v]) => [v >> 16, (v >> 8) & 255, v & 255]);
  const cache = new Map();
  palette.forEach(([r, g, b], i) => cache.set(calc(r, g, b), i));
  function nearest(r, g, b) {
    const key = calc(r, g, b);
    if (cache.has(key)) return cache.get(key);
    let best = 1e9,
      index = 0;
    for (let i = 0; i < palette.length; i++) {
      const [a, x, y] = palette[i],
        dist = (r - a) ** 2 + 2 * (g - x) ** 2 + (b - y) ** 2;
      if (dist < best) {
        best = dist;
        index = i;
      }
    }
    cache.set(key, index);
    return index;
  }
  const w = c.width,
    h = c.height;
  push(71, 73, 70, 56, 57, 97, ...word(w), ...word(h), 247, 0, 0);
  const lut = new Uint8Array(768);
  lut.set(palette.flat());
  chunks.push(lut);
  push(33, 255, 11, ...new TextEncoder().encode("NETSCAPE2.0"), 3, 1, 0, 0, 0);
  const prev = new Int32Array(w * h);
  prev.fill(-1);
  const indices = [];
  for (let i = 0; i < frameCount; i++) {
    const [s, t] = M.frames[i];
    if (i % step === 0 || (t >= 0 && M.stops[s].drops.some((d) => d[5] === t)))
      indices.push(i);
  }
  for (let i = 0; i < indices.length; i++) {
    const n = indices[i],
      px = pixels(n);
    let minX = w,
      minY = h,
      maxX = -1,
      maxY = -1;
    for (let k = 0, j = 0; k < px.length; k += 4, j++) {
      let rgb = calc(px[k], px[k + 1], px[k + 2]);
      if (prev[j] === rgb) continue;
      prev[j] = rgb;
      let x = j % w,
        y = (j / w) | 0;
      minX = Math.min(x, minX);
      minY = Math.min(y, minY);
      maxX = Math.max(x, maxX);
      maxY = Math.max(y, maxY);
    }
    if (maxX < 0) minX = minY = maxX = maxY = 0;
    const rw = maxX - minX + 1,
      rh = maxY - minY + 1,
      patch = new Uint8Array(rw * rh);
    let q = 0;
    for (let y = minY; y <= maxY; y++)
      for (let x = minX; x <= maxX; x++) {
        let k = 4 * (y * w + x);
        patch[q++] = nearest(px[k], px[k + 1], px[k + 2]);
      }
    push(
      33,
      249,
      4,
      4,
      ...word(5 * ((indices[i + 1] ?? frameCount) - n)),
      0,
      0,
    );
    push(44, ...word(minX), ...word(minY), ...word(rw), ...word(rh), 0);
    encode(patch);
    if (i % 6 === 0) {
      progress(Math.round((100 * i) / indices.length));
      await new Promise((resolve) => setTimeout(resolve, 0));
    }
  }
  push(59);
  return new Blob(chunks, { type: "image/gif" });
};
