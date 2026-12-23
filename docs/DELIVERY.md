# One output, many destinations / 一次生成，多处展示

**No listener required.** The core output is a looping GIF with a PNG fallback. It does not update itself. A scheduled generator replaces the images at stable URLs. Use the [HTML snippet](EMBED.md) on a portfolio, blog or README. A link ending in /output/pudding.gif follows refreshes. A URL pinned to the full output commit captures that day's image as long as the commit remains available. Image proxies can cache either form. Do not put tokens in URLs.

**默认没有主动发送。** 主页或博客直接嵌入固定图片地址即可。历史说说使用输出提交对应的快照，避免以后显示成别的一天。需要主动发消息时，只在生成仓库内设置授权，和广场、网页及只读服务分离。不要给前端或配方任何密钥。消息接收、平台确认、用户可见是三件不同的事。

## One dry run / 先看要发什么

~~~sh
python -m pudding_express.notify --repo octocat/pudding-express --revision 0123456789abcdef0123456789abcdef01234567 --target webhook
~~~

The SHA above is an example, not a live image. Use the generator's **output** revision (not its source SHA). Without --send this only prints the payload, even if a secret is present. Select one destination at a time and review it. Keep tokens in the destination step's secret environment only. No forced retry on an ambiguous timeout. Check the destination using the full revision before repeating. If your GitHub raw URLs cannot be fetched by a platform, place the files on an allowed HTTPS host instead.

| Destination | What is sent | Credentials / boundary |
| --- | --- | --- |
| memos | Markdown with a snapshot GIF URL; defaults to PRIVATE. --public explicitly requests public visibility. | PUDDING_MEMOS_ENDPOINT is the full HTTPS create URL, PUDDING_MEMOS_TOKEN is a Bearer credential. Current API: POST /api/memos; older forks may use /api/v1/memos. Verify your instance. A successful response needs a memos/ resource name. |
| webhook | HTTPS JSON: event=pudding.updated, repository, revision, gif, png, latest. Idempotency-Key is the full output revision. | PUDDING_WEBHOOK and PUDDING_WEBHOOK_TOKEN. Use Header Auth: Authorization with value Bearer followed by a space and the token. Redirects rejected. Deduplicate at the recipient. |
| apprise | A short notification with the snapshot URL, not an uploaded file. | Install the optional extra with python -m pip install ".[notify]". Configure PUDDING_APPRISE_URL for your trusted service; verify its transport and link handling. |

### Existing automation / 已有工具

- [Optional Actions job](../examples/notify-job.yml): copy the job **under jobs** in your own default-branch profile workflow only after reviewing it. Set both webhook secrets, then PUDDING_NOTIFY=webhook in Actions variables. No change → no notification. Disable by unsetting that variable. Use the existing publish job outputs; do not depend on a second workflow triggered by a bot push. The example is not enabled in this repository.
- [n8n import](../examples/n8n.json): starts disabled. Bind your own Header Auth credential before activation. The second node selects the six fields; connect your existing destination there. Check the repository and event, deduplicate by revision, and apply frequency limits. For testing use the Test URL only while listening; for ongoing use publish the flow and switch to the Production URL. A 2xx webhook response by itself does not prove message delivery.
- [Koishi v4 example](../examples/koishi): load the local module in an existing trusted Koishi workspace with the official adapter. Set repository to OWNER/REPO, not a URL. The pudding command (alias 布丁猫) replies on demand. The QQ adapter gets PNG, not an unsupported promise of inline GIF. Set linkOnly=true to return the animation link where links are permitted. Other adapters can opt into animation=true. No automatic group posts or subscriptions. Do not put bot credentials here.
- [Memos API](https://usememos.com/docs/api/latest/memoservice/CreateMemo) · [Koishi QQ](https://koishi.chat/zh-CN/plugins/adapter/qq.html) · [QQ media types](https://bot.q.qq.com/wiki/develop/api-v2/autogen/api/v2_groups_group_openid_files.post.html) · [Apprise](https://github.com/caronc/apprise) · [n8n](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/)

### 实测边界

离线测试验证参数、私密默认、幂等键、超时不重发及工作流变化标记。示例必须由站长自己配置目标。真实平台授权、图片展示、群内可见性、n8n 导入和公开域名都需独立验收。禁止把社区投稿传入任何带密钥的执行步骤。
