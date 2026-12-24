# Pudding Express · 布丁特快

一只猫推着车，沿 GitHub 贡献日历捡甜品。每个活跃日期有一份甜品，落篮时才加上当天的全部贡献分。

![合成日历演示](docs/demo.gif)

示例是合成数据，22 个活跃日、147 次贡献，不代表个人履历。

## 发一张图，让自己的 Agent 创作

[直连自己的 Agent](docs/AGENT_BRIDGE.md) · [一条命令试做月光夜邮](tools/agent_demo.py)。现在双击成品 **Pudding.html** 就能看、改、导出，不必手动导入 JSON。

> 把图里的角色做成布丁特快的主角，保留最有辨识度的三个特征。画四个动作，检查实际推车效果，交回可导入的作品，不要发布。

给能看图和执行代码的 Agent 附上参考图即可。[一句话和原创示例](docs/CREATOR.md) · [Pudding Creator Skill](skills/pudding-creator/SKILL.md) · [如何只改眼睛](skills/pudding-creator/references/review.md)

## 广场与工作台

[创意工坊：投稿、拆件和博客](docs/QUICKSTART.md#workshop) · [收录与素材授权](gallery/README.md)

**[图文教程：从套用到自动更新](docs/QUICKSTART.md)** · [安装与换肤、可选授权](docs/CONNECT.md) · [下载的 JSON 放哪里？](docs/QUICKSTART.md#file) · [自己开网站](docs/QUICKSTART.md#host)

下载这个分支后用浏览器打开 [工作台](docs/index.html)，选择「安装与换肤」。站长也可以通过 [Publish Studio](.github/workflows/pages.yml) 在 Pages 托管共享站点，默认只构建、不部署。选一张卡、收藏部件、拖动排版；下载 pudding.json 放入生成副本根目录，再运行一次工作流。网页预览为合成数据，自动更新使用自己的公开日历。[说说、机器人与分发](docs/DELIVERY.md) · [完整操作](docs/STUDIO.md) · [向 AI 许愿](skills/pudding-wish/SKILL.md)

## 新增：猫车、换装与博客嵌入

[猫车实图与素材模板](docs/SKINS.md) · [两张图嵌入博客 / 自托管 HTTPS API](docs/EMBED.md)

~~~sh
python -m pudding_express --demo --theme cart --output output/cart
~~~

默认导出纯日历，传 --show-tools 可显示技术栈标签。内置猫车是原创橙猫；有自己的 PNG 时，用 --skin 指定本地素材目录。HTTPS 服务需要自行配置证书并启动，不会自动发布。

## 给 Agent 一句话

> 帮我把布丁猫装到我的 GitHub 主页，每天自动更新。按 docs/AGENT_SETUP.md 操作，保留原有内容，先核对目标，再验证效果。

在可信源码目录中使用。助手需要 Python 和已登录的 GitHub CLI；先核对你自己的公开副本和独立的同名主页仓库。脚本只在确认后追加带标记的主页区块、开启每日更新。已有自定义布丁猫会停止，不覆盖。缺少仓库或授权时，可能需要你确认。详见 [Agent 安装协议](docs/AGENT_SETUP.md)。不想给助手写权限就用下面的方法。

## 一键生成：不用在本机装 Python

1. [Fork 本项目](https://github.com/KoishiID/pudding-express/fork) 到个人账号，不要覆盖现有主页仓库。如果 Fork 默认关闭 Actions，请审阅工作流后再手动开启。
2. 在自己副本的 **Actions → Make my dessert calendar → Run workflow** 点一次运行，选择默认分支。默认读取仓库所有者的公开日历，在当前副本的 output 分支生成 GIF 和 PNG，不需要个人 Token。
3. 打开本次运行的 Summary，把生成的 HTML 粘到个人主页 README。**不会替你编辑主页。** 想每天更新，在 Settings → Secrets and variables → Actions → Variables 新增仓库变量 PUDDING_ENABLED，值为 true。不设置则只手动生成。

[自动更新、配置与排错](docs/AUTOMATION.md) · [我要 Fork 并参与开发](CONTRIBUTING.md#fork-and-open-a-pull-request)

## 从源码跑起来

使用 Python 3.11 或更新版，进入解压后的项目目录。下面是 Windows PowerShell 命令，不需要激活脚本或修改系统设置。

~~~powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install .
.venv/Scripts/python.exe -m pudding_express --demo
.venv/Scripts/python.exe -m pudding_express --user octocat --output output/profile
~~~

macOS / Linux 把上述解释器路径换成 .venv/bin/python。安装阶段需要下载依赖；安装好以后第一条演示命令无需联网。第二条把 octocat 换成自己的 GitHub 用户名即可。

- 两种输入二选一。生成的 pudding.gif 与 pudding.png 在指定目录，默认 output。会覆盖同名文件，请选专用目录。每个文件单独替换，不保证两份文件同时替换。同一份 350 天合成样例，旧版为 10.67 MB / 114.6 秒，新版自动模式为 1.71 MB / 40.04 秒。实际取决于日历分布。
- 仅读取未登录也能看到的贡献日历，包括用户选择公开的匿名贡献。依赖 GitHub 英文网页结构，页面异常或总数不一致时会停止。空日历可用，取数失败不会冒充零贡献。
- 车停在三列的正中间。一波每列最多一份；日期不重复，计数按真实贡献累加。默认不显示技术栈，不包含个人主页图片或动漫角色素材。
- 想挂到自己的主页？把两张图放进个人主页仓库的 assets 目录，按[英文说明](README.md#add-it-to-a-profile)粘贴支持减少动态效果的 HTML。本地 CLI 不写 Git；自动更新需在你自己的副本启用。

## 外观和节奏

~~~sh
pudding-express --demo --theme twilight --mode compact --output output/twilight
~~~

- --theme：strawberry 草莓粉（默认）、mint 薄荷绿、twilight 暮紫、cart 夜行猫车。
- --mode：auto 默认在完整动画超过 900 帧时切换精简模式；full 保留所有动作；compact 保留每波起跳、两个空中姿势和落篮帧，减少等待时间。不会改变得分。

## 参与开发

Fork 后克隆自己的副本，添加上游 upstream，从 upstream/main 新建短期分支。提交建议用 fix: 或 feat: 开头，正文说明为什么改、怎么验证。只提交相关源文件和测试，PR 指向上游 main。不要把个人 output 分支提回上游。详见以下指南。

[贡献规范](CONTRIBUTING.md) · [素材说明](docs/PROVENANCE.md) · [MIT 许可](LICENSE)
