# 布丁特快 · 图文上手

[套用一张卡](#pick)　·　[投稿与拆件](#workshop)　·　[下载和导入](#file)　·　[个人日历](#personal)　·　[共享广场](#host)　·　[下次怎么换](#again)　·　[常见问题](#faq)

**想先看效果？** 下载包含 Studio 的源码，解压后双击 [docs/index.html](index.html)。在 GitHub 的文件浏览页点 HTML 只会看到源码。也可以使用已经开通的共享站点。试用版代码在 [feat/cart-embed](https://github.com/KoishiID/pudding-express/tree/feat/cart-embed)，不是旧版默认分支。

<a id="pick"></a>
## 1. 套用一张卡

![点击卡片右下角的套用](guide/cards.png)

点封面先看作品详情和动态效果，点右下角 **套用** 直接进入工作台。切换角色、搭档、背景与颜色。选中图层后拖动。不想覆盖原来的作品？修改顶部名称再保存。

![换装选项和其他角色](guide/parts.png)

**保存**只存在本机这个浏览器。**分享**可交给朋友。**导出**用于下载。**应用到 GitHub** 打开安装或换肤引导，预览不会自行提交。

![保存、分享、投稿、导出和应用到 GitHub](guide/save.png)

<a id="workshop"></a>
## 创意工坊：投稿、拆件与博客

![七种可单独取用的部件](guide/mix.png)

**只想用一个部件？** 打开作品，核对创作者与许可。点主角、搭档、背景、配色、文案、载具或收集物，只替换工作台相应部件，其他搭配不变。点整套会替换当前草稿，请先保存。已收录的玩家作品靠前显示，可按作者、作品名、标签查找。离线版只展示打包时的内容。

**自己创作？** 「素材」接受指定像素尺寸的静态 PNG；「配色」可导入六个 #RRGGBB 组成的 JSON 数组，也可选择一份配方只取配色；「文案」能从 JSON 取标题、副标题、站点和标签。工作台的搭配可以反复修改和收藏。

![投稿填写作品类型、许可与署名](guide/submission.png)

**投稿到广场**：填作品名、署名、主打类型、许可和素材来源。单件投稿也会附上完整的搭配预览，必须检查其余素材。手动模式请把下载的投稿包和预览附到公开 GitHub Issue，或提供公开文件链接，自行确认发送。开启在线队列后，可以登录确认作者、预览并提交审核。只有审核通过且站点重新发布后作品才会出现在广场。保存和下载都不是发布。详见[投稿与审核规则](../gallery/README.md)。

**博客或个人主页**：在详情点「挂到博客」，填已生成图片的仓库，选择 HTML、Markdown、GIF URL 或 PNG URL。链接显示仓库实际生成的最后一版，不会自动推送草稿。不填仓库时下载两张图，与文章放在同一目录。按作品许可保留署名和来源。

<a id="file"></a>
## 2. 下载的 JSON 放哪里？

![在导出对话框内选择下载配置 JSON](guide/download.png)

| 你要做什么 | 选择 | 下一步 |
|---|---|---|
| 换设备、分享、换成自己的贡献 | 下载配置 JSON | 保存为 `pudding.json`，里面是搭配、文字和内嵌图片，不是播放文件 |
| 现在发给朋友看 | 下载演示 GIF | GIF 会循环，不会联网更新；示例是合成日历 |
| 需要截图 | 当前帧 PNG | 只保存当前画面 |

下次点广场顶部的 **导入配置**，选择刚下载的文件。不需要用文本编辑器打开。导入后另存可避免替换已有作品。

![广场顶部的导入配置按钮](guide/import.png)

<a id="personal"></a>
## 3. 用自己的日历，每天自动刷新

**先准备独立的生成副本，别拿个人主页仓库做试验。** 新建 [Fork](https://github.com/KoishiID/pudding-express/fork) 时如果上游 main 还没有 Studio，取消“只复制默认分支”，在自己的新副本中把包含 Studio 的分支（试用期是 feat/cart-embed）设为默认分支。已有副本请先备份并审阅更新，不要替换无关文件。工作流必须在该副本默认分支包含读取 pudding.json 的步骤。先检查工作流，再按需在副本启用 Actions。

~~~text
你的账号/pudding-express     ← 独立生成仓库的默认分支
├─ .github/workflows/profile.yml
├─ docs/index.html          ← 广场入口
├─ README.md
└─ pudding.json             ← 上传到这里（不是 docs，也不是 output）
~~~

1. 首页点 **安装与换肤**，或先在工作台选好作品，再点 **应用到 GitHub**。选择「首次安装」或「换一套皮肤」。输入生成副本，如 octocat/pudding-express 和实际默认分支。「记住仓库」只在本机保存仓库名和分支。手动模式只生成链接，不验证仓库是否存在。
2. 首次下载配置。若浏览器重名成 pudding (1).json，请改回 pudding.json。点 **打开上传页**，或在 GitHub 仓库 Code → Add file → Upload files。先看差异，确认无敏感文字、密钥或无权分享的图片，点 Commit changes。公开仓库中的内嵌图片也会公开。
3. 打开 **Actions → Make my dessert calendar → Run workflow**，选择默认分支。等成功后点该次运行的 Summary，复制图片 HTML，放到个人主页 README 或博客。工作流只写自己的 output 分支，不会擅自改你的主页。
4. 想自动更新：在生成副本 Settings → Secrets and variables → Actions → Variables → New repository variable 添加 **PUDDING_ENABLED** = **true**。启用后每天计划更新，默认分支根目录提交配方变更也会触发。调度可能延迟。删除变量后改回手动。只有内容变化才产生新的图片提交。

<a id="host"></a>
## 4. 给大家开一个网站（站长才需要）

用一个公开项目仓库即可，不用购买服务器。已有网站先确认不要覆盖别的发布源。仓库管理员在 GitHub 上完成以下设置：

~~~text
Settings → Pages → Build and deployment
  Source: Deploy from a branch
  Branch: 包含 docs/index.html 的分支    Folder: /docs
  Save → 等待 Pages 部署成功 → Visit site
~~~

用 **Visit site** 给出的地址，不要猜域名。访客共用一个静态编辑器，作品草稿保存在各自浏览器中。网站本身没有登录用户的权限，也不需要粘贴令牌。

正式部署推荐：先审阅代码并使发布流程进入默认分支。在 Settings → Pages 把 Source 设为 **GitHub Actions**，再到 Actions → **Publish Studio**。首次保持 publish 关闭，只构建白名单静态包。检查通过后，由管理员明确勾选 publish 并运行，通过 github-pages 环境批准后以任务显示的网址为准。无需为每个访客重复建站。无授权服务时保持 PUDDING_CONNECT_ORIGIN 未设置。请勿向站点变量填入任何令牌或客户端密钥。

<a id="again"></a>
## 5. 下次换皮肤，不用再下载文件

**站点已开启授权？** 选择「换一套皮肤」→ 核对生成仓库 →「连接 GitHub 并预览变更」。只授权自己的生成副本。核对实际账号、分支、预览和 JSON 后，再点一次确认。只有配置回执不代表图片已更新。详见 [授权说明与站长开通步骤](CONNECT.md)。未连接的站点和本地文件仍可手动使用。

有配置后：**套用 → 应用到 GitHub → 换一套皮肤 → 下一步 → 复制整份配置 → 编辑现有配置**。在 GitHub 编辑器全选、粘贴、确认提交。只复制配置文本，不复制账号密钥。开启了自动刷新就等新图；没开就手动 Run workflow。想撤回，恢复前一份配置再运行。只要生成副本和 output 地址没变，主页和博客的图片链接就不需要改。

<a id="faq"></a>
## 常见卡点

- **教程里的按钮找不到？** 工作台右上角有图文教程；导出菜单也有“下载后怎么用？”。手机上可滚动查看步骤。
- **为什么看不到个人皮肤？** 官方版只包含项目有权分发的素材。个人角色可从 JSON 导入，或用“素材”上传 PNG。项目预设在“官方搭配”中。没有上传授权时请只在本地使用。
- **换了配方怎么没变？** 确认生成副本的默认分支和工作流版本，检查最近一次运行、output 图片和主页实际引用的仓库，再排除缓存。不要把生成副本和个人同名仓库混用。
- **只有自己能看，怎么给朋友？** 直接发 JSON；或在 HTTPS 页面生成纯预设配方链接。收藏不等于发布。看[投稿规则](../gallery/README.md)。

[GitHub 官方：Pages 发布源](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) · [手动运行条件](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) · [自动化详情](AUTOMATION.md) · [博客嵌入](EMBED.md) · [角色素材尺寸](SKINS.md)
