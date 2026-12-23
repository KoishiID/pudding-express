# Paint a night cart / 猫车主题与二创

Run from the source project after installation. The built-in cart uses an original orange courier. No external assets are needed. The example is a synthetic calendar: 22 active days, 147 contributions.

~~~sh
python -m pudding_express --demo --theme cart --output output/cart
python -m pudding_express --demo --theme cart --skin ./docs/sample-skin --output output/remix
~~~

![Built-in night cart](cart.png)

The second command uses the included [transparent actor template](sample-skin/actor.png). Copy the folder outside the source tree and replace its PNG. You can draw a single pose or a four-frame row. No Python, executable plug-in, network URL, or manifest required for a skin. Artwork can change what you see, never the timing or score.

第一条是内置橙猫；第二条用独立的像素小兔示例换装。复制素材目录，自行替换透明 PNG 即可。随附开源版不含游戏角色。透明区域保持透明，像素画不要平滑缩放。缺少可选图片会用内置素材；提供错误尺寸会停止，不覆盖一套已经生成的图片。

| File | Size | Alignment / 锚点 |
| --- | --- | --- |
| actor.png | 32×28 or 128×28 | Required. Feet at y=27, hand near (26,18). Four equal cells: idle / left / right / catch. 单格或横排待机、左步、右步、接货。 |
| cart.png | 32×16 | Optional. Center x=16; top is the rim, y=15 the baseline. 上沿是车斗，底部是车轮。 |
| item-1.png … item-4.png | 14×14 each | Optional. Level order: dumplings, potion, roast, ore. 各自可选，按贡献等级替换。 |

Only single-frame local PNGs are supported. The renderer draws at 480×180 and scales up for the final image. Foot placement uses the logical pixel grid. Keep busy details away from the 7×7 day icons. No custom file paths are accepted over HTTP. Use art you may redistribute and document authorship and license before sharing. 将皮肤放入自己的本地目录，命令行用 --skin 指向它；API 访问者无权指定本地文件。只提交有权分发的素材，标明作者和许可。

## Studio cards / 自由搭配

~~~sh
python -m pudding_express --demo --settings docs/night-shift.json --output output/night
~~~

A schema 1 card combines actor, optional partner, scene, palette, vehicle, items and short labels. Its 480×180 coordinates are in logical pixels. Actor and partner x positions are relative to the moving cart route; vehicle x is a route offset. Independent colors override a named palette. Cards use embedded PNG data, never remote URLs or executable bundles. A local --skin can replace artwork without changing positions. Do not combine --theme with a Studio card. Catalog output uses the cart slot; use a different root if you need multiple cards for the same user and variation.

双人示例见 [night-shift](night-shift.json)。标题、站点文字、副标题及底栏四项可修改。日历、车、主角和搭档均可独立定位。配置中可内嵌 PNG，不接受脚本或网络地址。中文和日文自定义文字需要系统安装相应字体（如 Noto Sans CJK）。

## Settings / 参数优先级

Save as settings.json and pass --settings settings.json. Without this option no file is implicitly loaded. Explicit CLI flags override JSON. The strip is off by default, and has no blank placeholder. 命令行优先；显式传入配置路径，不会自动加载同目录文件。

~~~json
{
  "theme": "cart",
  "mode": "auto",
  "show_tools": false
}
~~~

~~~sh
python -m pudding_express --demo --settings settings.json --show-tools --output output/with-strip
python -m pudding_express --demo --settings settings.json --no-show-tools --output output/clean
~~~

Only a JSON boolean is accepted for show_tools, not a string. True adds the optional TypeScript / Node.js / Vue / DevTools text strip (960×444); false emits 960×360 for both formats. 这只是展示标签，不是从 GitHub 推断出的技能。
