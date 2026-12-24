# 给一张图，让 Agent 做一辆布丁猫车

> 把图里的角色做成布丁特快的主角。保留最容易认出的三个特征，画四个动作。请看过实际推车效果再交给我，不要发布。

把上面这句话和参考图交给能看图、写文件、执行本地命令的 Agent。打开项目后，按 [Pudding Creator](../skills/pudding-creator/SKILL.md) 操作。不支持自动发现 Skill 的工具，直接指定这份文件。不需要个人令牌；请先确认你的 Agent 如何处理附件。网页、命令行都不代你调用付费模型。

**你只需要看成品。** Agent 负责看图、取舍特征、绘制、运行、检查和返修。工具负责检查格式、替换一个角色、渲染真正的 GIF、提取动作和限制改动范围。准备参考图不等于生成新角色。没有视觉和文件操作能力的纯文本聊天工具不能独立完成这套流程。

## 怎么交回工作台

**推荐直接交付 Pudding.html**。双击就是原始 GIF、静态图和四个动作。点「继续编辑」直接载入同一份配方，不用手动导入。浏览器里的修改不会覆盖收到的文件；导出后再与朋友分享。[接入本地 Agent 和样例](AGENT_BRIDGE.md)；以下 JSON 流程仍可用。

1. 直接发图给自己的 Agent，或从工作台导出本地任务包。任务包包含参考图、文字和当前搭配，只发给可信的 Agent，不要投稿。也可以单独提供一份旧配方以及改动说明。
2. Agent 返回一份 **pudding.json**，点「导入配置」即可使用。需要先对照再替换时，使用工作台的「接收作品」。看 GIF 了解运动，看 proof.png 检查四个动作。预览使用合成数据。
3. 可以继续说「只给眼睛加一颗高光，别动闭眼帧、背景和车」。保留前一版作为基准。不要拿 GIF 重新转像素图。
4. 私人预览默认不进入公开投稿和授权写入。要发布，请先核对所有部件的署名、来源与许可；[投稿和个人安装](QUICKSTART.md#workshop) 是两种不同操作。

## 本地复现 · Postbud / 橘子邮差

这是本项目的原创公开样例。参考图和四帧是两份独立的绘图代码；示范脚本只绘制 Postbud，不会把任意头像变成 Postbud。换自己的角色时，让视觉 Agent 读图并编写自己的画法。

![橘子邮差参考图](../skills/pudding-creator/examples/postbud/reference.png)

在可信的项目根目录及独立 Python 3.11+ 环境内操作。桌面命令可用 python -m pudding_express.creator 代替 pudding-create。输出目录必须是新路径。

~~~sh
python -m pip install .
pudding-create prepare skills/pudding-creator/examples/postbud/reference.png --base skills/pudding-creator/examples/postbud/base.json --out private/postbud
python skills/pudding-creator/examples/postbud/draw.py private/postbud/actor.png
pudding-create make --job private/postbud --sheet private/postbud/actor.png --license MIT --out private/first
pudding-create make --base private/first/pudding.json --patch skills/pudding-creator/examples/postbud/glints.json --only 11 11 22 14 --out private/final
~~~

**预期**：第二次改稿对三个睁眼姿势各改 2 个像素，接货闭眼帧改 0 个。查看 private/final/compare.png、proof.png 和 review.json，再将同目录的 pudding.json 导回工作台。上面的 MIT 参数仅针对本项目原创样例；没有确定授权时不要传。

## 输入和失败提示

- prepare：一张静态 PNG/JPEG/WebP（最多 12 MB、16 MP），或工作台的 pudding-wish/1 JSON。输出参考图、配方和说明。单独参考图用 --slot partner 可指定搭档；网页任务已记录所选角色。
- make：--job 使用任务内的搭配和角色；--base 直接使用一份配方，默认主角。提供 128×28 透明横排 PNG，或按待机、左步、右步、接货传四个 32×28 PNG。四张复制粘贴的相同图片不算动画。
- --patch：数组中每一项为 [姿势, x, y, 颜色]；姿势为 idle / left / right / catch。颜色可用 #RRGGBB 或 #RRGGBBAA。--only 是**每格**左闭右开、上闭下开的坐标。越界、空修改或覆盖旧目录会停止，不要用扩大范围掩盖问题。
- 输出 proof.png 的第一行是原始姿势，第二行是成片中解码出的实机局部，第三行是实机三倍放大。动作帧由时间轴选出，不是任意取最开始四帧。报告中 visual_review 仍为 required，程序不会自行宣称画得像。

## For other agents

Attach a reference and say: “Use the Pudding Creator skill. Make this character push my cart. Preserve the scene and partner. Inspect the real GIF and return an importable card. Do not publish.” For a Studio hand-off, run **pudding-create prepare pudding-wish.json --out private/job**. Read brief.json and inspect reference.png. Author the sprite yourself and run **pudding-create make --job private/job --sheet actor.png --out private/result**. Revisions should use the last delivered card as their baseline. See [the reviewer checklist](../skills/pudding-creator/references/review.md).
