# 给自己的广场接入 GitHub · Optional connector

**先选一种方式。** 只托管广场、手动安装和换装：用 [Pages 指南](QUICKSTART.md#host)，无需 GitHub App 或单独服务器。希望在预览后确认写入自己的 Fork：在第二个可信 HTTPS 域名运行此可选服务。未配置时不出现连接按钮。项目不提供共享登录服务；不要在网页填写令牌。

## 启用工坊投稿（与用户仓库换肤分开）

默认不启用在线队列。需要在线收稿时，先在服务端提供不在源码、Web 服务目录与图片目录内的持久私有目录，环境变量 PUDDING_INBOX 指向该路径。设置访问控制、清理期限和限速。确认服务端可用后，在 Pages 构建仓库把 PUDDING_SUBMISSIONS 设为 true，并使用已审核的连接器域名重新构建。/submit 复用用户授权，仅查询账号署名，不调用写仓库接口。投稿须明确确认，随后是人工审核和独立发布，详见 [收录指南](../gallery/README.md)。

## 访客：首次与再次使用

1. 在广场套用一张卡，点「应用到 GitHub」。新用户选「首次安装」并准备一个自己的独立公开 Fork。已有配方选「换一套皮肤」。填生成副本和实际默认分支。主页同名仓库、项目上游、output 分支不是目标。
2. 如果站点开启了授权服务，核对页面显示的域名。点「连接 GitHub 并预览变更」会把所选配方（包括内嵌 PNG）发送给该服务。只使用信任的站点。首次在 GitHub 安装应用时选 **Only select repositories**，只勾生成副本；返回继续登录。每次变更使用新的短会话，已授权的用户通常不需要重新安装应用。
3. 服务端显示 GitHub 账号、目标、旧/新名称、合成预览与完整提交内容。核对后点确认，或取消。**确认仅修改生成副本根目录的 pudding.json**，不修改主页、不开启定时任务、不创建仓库或凭证。文件变化了必须重新预览。分支保护拒绝时使用正常 PR 路径，不要关掉分支保护。
4. 成功页的链接证明配置已在返回的提交里回读，**不证明图已生成**。未启用更新的副本手动运行 Make my dessert calendar；已启用的副本看本次运行结果。检查 output 后再把固定地址放到主页。恢复上一份配方请用正常 Git 历史，不要强推。

## 站长：分两次开通

### A. 先上纯静态广场

- 将审阅过的 Publish Studio 工作流纳入默认分支后，设置 Settings → Pages → Source = GitHub Actions。**不要覆盖已有网站**。第一次运行不要勾 publish，检查 artifact；确认范围后再勾选运行并以 GitHub 返回的站点 URL 为准。没有上默认分支之前，也可按手册明确选某一分支的 /docs 做手动版，不能用该方式启用连接器。
- 构建工具先检查站点文件白名单。无需令牌的本地预览：

~~~sh
python tools/build_pages.py preview/site
python -m http.server 8080 --bind 127.0.0.1 --directory preview/site
~~~

输出目录必须是新路径。如果使用该命令，打开 http://127.0.0.1:8080/ 即可。部署时只发布所选静态文件，不公开 tools、仓库根目录、个人配置或 secrets。

### B. 再接授权

- 在 GitHub 注册 **GitHub App**（不是通用 OAuth App），回调 URL 精确设为授权服务域名下的 /callback。只需 Metadata: read 和 Contents: read and write；不要请求 Workflows、Pages、Actions 或管理权限。禁用无用 Webhooks，不需要接收推送、不需要私钥签发安装令牌。只启用用户授权。要让其他人安装，应用可见性由管理员另行选择。GitHub 的 Contents 权限覆盖被选仓库的内容，并非平台层面的单文件权限，固定文件限制由本服务执行。
- 使用独立 HTTPS 域名。访问者需信任广场的整个 origin，不能只依赖同源路径隔离。建议广场使用专用域名，避免同域托管不可信脚本。服务端通过部署平台的保密环境配置下表；**不要**写入仓库、Pages 文件、前端、Issue、浏览器存储或聊天。

| 变量 | 内容 |
| --- | --- |
| PUDDING_STUDIO_ORIGIN | 广场 HTTPS origin，例如 https://gallery.example.org ，不含路径与尾斜线 |
| PUDDING_CONNECT_ORIGIN | 授权服务 HTTPS origin，例如 https://connect.example.org ，不含路径与尾斜线 |
| PUDDING_APP_SLUG | GitHub App 安装页使用的 slug |
| PUDDING_CLIENT_ID | GitHub App 的 Client ID |
| PUDDING_CLIENT_SECRET | **仅服务端**，由站长在受保护环境注入 |

- 服务端使用包含工作流、tools 和已安装包的同一份可信源码。示例为 Linux 上一个进程的 WSGI 服务，在 HTTPS 反向代理后使用；依赖按站点策略固定。不要直接暴露测试服务器。

~~~sh
python -m pip install . gunicorn
gunicorn --workers 1 --threads 4 --bind 127.0.0.1:8000 --access-logfile /dev/null 'tools.connect:application()'
~~~

- 代理只允许受信反向代理转发，保留 Host，正确设置 HTTPS scheme 和 Origin；禁用请求体、回调查询串和凭据日志，禁止缓存，限制请求大小和单 IP 速率。服务严格校验 HTTPS、Host、来源、单次 state 和 PKCE；使用 Secure / HttpOnly / SameSite=Lax Cookie，只在进程内暂存会话。单阶段 10 分钟有效，最多 64 个待确认请求；成功或取消即消费，过期不可使用，定时清理。服务重启会失效。未使用 refresh token，不支持分布式多进程会话。
- 验证授权服务后，仅把公开的 PUDDING_CONNECT_ORIGIN 域名放入广场仓库同名 Actions **Variable**，重新构建和审核 Pages。端点只能通过构建时指定，不可由用户链接或主题配置注入。离线包、HTTP 和未设置的站点始终使用手动模式。
- 授权模式只接受同名所有者、可写的独立公开 Fork，必须直接或间接源自 KoishiID/pudding-express，默认分支和本站预期的生成工作流须相符。仅支持 Studio schema 1。最大 900000 字节；大图用手动方式。标为 Private 的配方拒绝在线申请。若存在不认识的旧文件，不覆盖。
- 用一次性测试 Fork 验证登录、取消、修改后冲突、单次写入和回读。不要拿个人主页做联调。遇超时或未知结果先查提交，绝不自动重发。下线时清空 PUDDING_CONNECT_ORIGIN 并重新发布，关闭授权服务，按需在 GitHub 撤销安装或用户授权。

## Scope and verification

The gallery works without accounts. Its optional connector uses the [GitHub App user authorization flow](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-a-user-access-token-for-a-github-app), then the [Contents API](https://docs.github.com/en/rest/repos/contents#create-or-update-file-contents) with the reviewed file SHA. It does not accept pasted tokens. It never writes from the callback; only a separate, single-use confirmation can commit. Changes are attributed to the authorizing user. This is a small single-process reference service, not a hosted account system. The local tests replace GitHub and use synthetic calendars. They do not establish hosted delivery, production readiness or permission for any account. Verify on an explicitly authorized test fork before launch.
