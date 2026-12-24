# Pudding Express Studio · 逛广场、做卡片

**运行**：打开这个目录的 index.html 就可以试。所有图片、可拖动层与演示时间轴都来自本地，不加载第三方脚本。Pages 不是必需条件。若已决定启用公开托管，仓库管理员可在 Settings → Pages 选择包含此目录的分支和 /docs；这里只提供源码，不自动开启 Pages。

[图文上手](QUICKSTART.md) · [配置文件](QUICKSTART.md#file) · [个人日历](QUICKSTART.md#personal) · [托管站点](QUICKSTART.md#host) · [换装与回退](QUICKSTART.md#again)

## 第一次使用

有头像或角色参考图？参阅 [给一张图，让自己的 Agent 创作](CREATOR.md)。

1. 广场优先显示审核通过的玩家作品。没有投稿时显示官方示例和投稿入口。按作者、作品、标签或部件查找；点封面预览，点「套用」直接进入工作台。[图解：素材导入、只取一件、投稿和博客](QUICKSTART.md#workshop)。
2. 点整张卡的 ♡ 收藏作品。进入工作台后，角色、背景、配色、车和物品各自有 ♡。在「我的收藏」按类别找单件，点一下替换当前作品对应部件。搭档可关闭。收藏和草稿用当前站点的浏览器存储，不绑定 GitHub，也不跨设备同步。清除浏览器数据会丢失；跨设备请导出 JSON。
3. 选择图层后拖动画布，或在画布上用方向键微调，Shift 一次移动 5 像素。复位只重置当前层。可移动标题、说明、分数、站点、日历、两个角色、车和背景。移动角色不改变其出场路径；这是相对移动锚点。按「撤销」取消最近的误改。
4. 在配色里套用色板或改六种颜色；背景本身有独立光照。文案里编辑标题、说明、站点词和四个底栏标签。界面可以切换中文、英文或日文。自定义文字由作者自己翻译；日历语言控制月份样式，不会替你翻译内容。
5. 导出菜单支持当前帧 PNG、示例 GIF 和配置 JSON。浏览器录制的是 22 个活跃日、147 次贡献的合成日历，包含简化帧和颜色量化；不代表个人贡献。真实数据使用 Python 或你自己副本的工作流渲染，字体和像素取整可能略有不同。

## 如何使用朋友的作品

- 朋友发布的是配方链接：先检查域名。配方存在 URL 的 # 后，页面只按资料解析，不能加载外部图片脚本。打开后先预览，再另存为自己的版本。只有部署在 HTTPS 上的页面才提供链接分享。
- 朋友分享了 pudding.json：点「导入配置」选择文件。上传的 PNG 会随配方导入；请检查素材权利和隐私，避免把第三方授权素材放在公共仓库。预览不满意不要覆盖同名收藏。
- 找开源作品：浏览 [pudding-express 主题标签](https://github.com/topics/pudding-express) 或搜索 [配方文件](https://github.com/search?q=filename%3Apudding.json+%22schema%22&type=code)。搜索结果不是审核背书，可能需要登录，也可能还没有投稿。只拿 JSON 和 PNG，不执行陌生脚本。
- 分享自己的作品：在文案中填写作者和实际许可。用分享菜单复制纯配方链接，或者把 JSON、预览 PNG 和署名许可一起放进自己的公开仓库并添加 pudding-express topic。要申请收入广场，点「投稿」填妥信息。可下载投稿包并自行在 GitHub 公开提交；接入私有审核队列的站点也可登录后确认提交。审核收录且重新发布站点后才会出现在广场。**不会自动提交、自动代发或替你重新授权素材。**

[投稿规范 / Community shelf](../gallery/README.md) · [AI 许愿流程 / Wish skill](../skills/pudding-wish/SKILL.md) · [自动刷新和升级 / Workflow](AUTOMATION.md)

## Local renderer / 本地真实输出

~~~sh
python -m pip install .
python -m pudding_express --version
python -m pudding_express --demo --settings pudding.json --output output/check
python -m pudding_express --user octocat --settings pudding.json --output output/live
~~~

Use your public GitHub login instead of octocat. See [asset dimensions](SKINS.md) and [website integration](EMBED.md). The site runs from a relative subpath; no backend, tracking SDK or GitHub token is required. Only GitHub Actions or your own scheduled job refreshes the real picture. A downloaded GIF loops but does not fetch new data.

## Maintainer notes

After changing artwork or timing, use an environment installed from the same source and run **python tools/build_gallery.py**. Review the generated media together with the UI. The generated media contains synthetic dates only. Do not import personal fixtures, third-party sprites, tokens, or local preferences into the website.
