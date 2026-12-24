# 给自己的 Agent 接上布丁猫

**先试一句话**：附上你有权使用的角色图片，告诉已接入的视觉 Agent：

> 让图里的角色在月下推木车。先看清它最有辨识度的三个特征，画四个姿势。检查实际 GIF，不要改动其他搭配。最后直接给我能打开的 Pudding.html，不要发布。

如果 Agent 已经能看聊天附件，它可以直接传像素稿，不需要你手动保存图片、下载任务包或导入 JSON。Agent 负责看图和设计，服务负责组装、渲染、校对及交付。没有模型的环境也可以复现下面的固定样例。不会自动开通站点、安装到主页或购买模型服务。

## 一次性准备

从可信项目根目录运行，Python 3.11+。在独立环境里安装可选依赖，不影响系统 Python。首次安装可能需要网络，实际制作和示例均不要求联网。

**Windows PowerShell**

~~~powershell
py -3.11 -m venv .venv-creator
.\.venv-creator\Scripts\python.exe -m pip install ".[agent]"
.\.venv-creator\Scripts\python.exe -I tools/agent_demo.py
.\.venv-creator\Scripts\pudding-agent.exe --workspace private/agent-demo --print-config opencode
~~~

**macOS / Linux**

~~~sh
python3 -m venv .venv-creator
.venv-creator/bin/python -m pip install '.[agent]'
.venv-creator/bin/python -I tools/agent_demo.py
.venv-creator/bin/pudding-agent --workspace private/agent-demo --print-config stdio
~~~

预期打印五个工具名、一个 Work ID、验收图路径和可双击打开的作品路径。样例是[月光夜邮的原始像素稿](../skills/pudding-creator/examples/moonlight.json)，不是模型自动生成的结果。你不必为这个示例配置 API Key。

## 客户端怎么连

- **OpenCode**：使用 --print-config opencode，合并输出中的 mcp.pudding-express，保留其他配置。先用 opencode mcp list 查看是否显示 connected。
- **其他支持本地 stdio 的客户端**：使用 --print-config stdio，按宿主的设置界面填入 command 和 args。不同产品配置格式可能不同。不要把命令数组拼成一行 shell 命令，也不要把账号令牌发给模型。
- 生成配置需要指定一个已存在的专用文件夹，工具会准备 inbox、jobs、works 三个子目录。它只打印客户端配置，不写入客户端设置、不注册系统服务。生成后如果移动了虚拟环境或工作目录，请重新打印。
- 没有 MCP 的客户端可以沿用[本地命令与 Skill](CREATOR.md)。支持直接看图的 Agent 无需先经过网站。只有网页时，可从「看图创作」下载给自己 Agent 的任务。

## 三条输入路径

| 起点 | Agent 调用 | 用户得到什么 |
| --- | --- | --- |
| 图片已在对话里，Agent 能看 | pudding_from_chat | 直接交像素稿，工具不需要保存参考图 |
| 用户指定了本地参考图或工作台任务 | pudding_prepare → pudding_draw | 保留指定主角/搭档和原始搭配，拿回实机对照图 |
| 用户说“只改这一点” | pudding_revise → pudding_inspect | 限定区域修改，新作品 ID 和对照图，原稿保留 |

工具说明可在客户端自动发现。画稿为 palette（单个英文字母或数字到 #RRGGBB 的映射）、rows（28 行、每行 32 格，点号为透明）、poses（left、right、catch 三组相对待机姿势的 [x,y,字符]）。角色位置、背景与计分由原渲染器处理。也可以在 inbox 放 128×28 PNG 精灵表，使用任务 ID 配合 pudding_draw。原图与精灵表是两类文件；不要把大图直接缩小伪装成四帧。

只改几处像素时，传已生成的 work_id、每格的 box=[左,上,右,下]（右下界不含）及 edits=[[姿势,x,y,颜色],…]。坐标必须来自当前画稿。工具拒绝越界和无变化修改。拿到对照图后仍需目视检查，不能用“没有警告”替代人的审美判断。

## 成品怎么用

- 双击 **Pudding.html**，即可在本地看原始动图、静态图、四个动作，或「继续编辑」。浏览器偏好减少动态时默认显示静态图。原作仍是初次交付的合成日历，不是联网更新服务。
- 改动只存当前浏览器，不写回 HTML。用「看原作」回看收到的版本，用工作台的「导出」带走新配方。原作页下载的是原稿。不要分享包含无权分发素材的成品，HTML 内也有可提取的配方和图片。
- 只用可信来源的 HTML；陌生投稿请用可信工作台导入数据文件。不要打开未知作者提交的程序或脚本。仅向可信的视觉 Agent 分享附件，模型宿主对附件的处理与本地服务是两件事。
- 本地服务不联网、不调用模型、不访问 GitHub。文件模式只读 inbox 中点名的普通文件，任务保存在 jobs；输出到 works 下的新 ID，不覆盖旧作品。不要把个人主目录当成工作目录。此范围限制不是操作系统沙箱，不要让不可信进程同时写工作目录。清理 jobs 前备份需要保留的私人输入。

## Integration notes

Run the optional service over stdio, not HTTP. It can render agent-authored pixel data and respond with PNG content blocks. Use [the Creator skill](../skills/pudding-creator/SKILL.md) for reference interpretation and visual review. A connected MCP client is not evidence that any particular vision model can draw. The packaged sample exercises real tool calls with fixed original art. No external model, third-party image service or user account is required for the smoke test.
