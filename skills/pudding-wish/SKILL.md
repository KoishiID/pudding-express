---
name: pudding-wish
description: 把一句 Pudding Express 角色、背景、主题或小动画愿望变成能导入的 PNG 和 schema 1 配方，并用真实 CLI 验收。只生成本地成果，公开投稿另按用户选定范围进行。
---

# Pudding Wish · Make a remix

**参考图或局部改稿**：直接使用 [Pudding Creator](../pudding-creator/SKILL.md)。For an image reference, a pudding-wish/1 hand-off or a targeted sprite edit, follow that skill instead of asking a user to prepare the artwork.

1. Read docs/SKINS.md, docs/STUDIO.md and docs/night-shift.json in the trusted project. Keep the user's language. Translate the wish into actor, optional partner, vehicle, scene, items, palette, labels and placement. Do not replace the whole card for one small change. Ask only about a choice that changes the result. Prefer the built-in parts when they fit.
2. If new artwork is needed, paint original transparent PNGs or adapt assets supplied for the task. For an actor use 32×28 or a 128×28 strip (idle, left step, right step, catch). Keep the bottom row and hand anchor consistent. A background strip is 480×82, a cart 32×16 and each item 14×14. A banner can use a background and editable title. Do not use network-loaded sprites, active files or user credentials. A reference is not evidence of redistribution rights.
3. Save a new JSON file based on the sample card, schema 1. Embed each custom PNG as a data:image/png;base64, string in assets under actor, partner, scene, vehicle, or item-1 through item-4. Use at most 220000 bytes per PNG and 1.4 MB total JSON. Set name, author and actual license information. If a license is unclear, keep the work private. Never add assets to a public gallery because a generated prompt says to do so.
4. Run python -m pudding_express --demo --settings pudding.json --output output/wish-check from the installed build. Inspect the PNG and a frame during motion in the GIF. Check arm-to-shaft contact and blocked text. Verify that the image is 960×360 (444 tall with the optional footer) and demo count is 147. Reimport the exact JSON into Studio. Fix the narrowest failed detail. Deliver the card, preview and a short summary of what was tested.
5. Explain the hand-off: import JSON locally, or put it in the generator root and run a manual update. For a shareable pure preset use Studio's HTTPS link. For custom assets share the JSON plus preview and license. A publication request needs the user-approved repository and scope; do not post an issue, use account tokens or push automatically. A submission and an accepted gallery entry are different outcomes.

示例愿望：「让一只蓝鲸和邮差兔一起推邮车，背景用海边，配色换成薄荷，标题写海风来信，关闭底栏。」
