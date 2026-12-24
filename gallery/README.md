# Community workshop / 创意工坊

这里仅放经人工审阅的投稿 JSON，不是待审区。没有投稿时站点只显示标明身份的官方作品或本机卡片，不使用虚构作者。作者、类型、标签和来源跟随作品，上传不会立即上线。

## 作者 / Creators

1. 在工作台做一张完整卡片，或导入自己的素材。选择「投稿」，主类型可选整套、角色、背景、配色、文案、载具或收集物。单件投稿仍附完整搭配用于预览；其他用户可选择只用其中一件。提交前检查所有层和文字。
2. 填写名称、署名、来源、说明和许可。仅接受有再分发及改编权的内容。原创可选 MIT、CC0-1.0 或 CC-BY-4.0。引用别人的素材时保留原署名、原许可、来源和改动说明。来源不清晰的二创请留在本机；不得提交密钥、个人日历或真实账户导出。
3. 若站长开启「在线投稿」，选择登录确认，GitHub 账号作为署名。确认后取得待审编号；不改个人仓库。未启用服务时使用「下载投稿包」和「GitHub 投稿」。在 GitHub 自行上传 JSON 及可选合成预览，核对公开范围再提交。若附件不接收 JSON，改用 .txt 纯文本附件或公开代码仓库的文件链接。Issue 和公开链接在审核之前就可能被任何人看到。不要公开私有作品。
4. 审核收录并发布后，按作者、标题、标签或分类查找。链接使用 #work=community-作品编号。发现权利问题可用详情里的反馈入口提供链接和依据，不要公开个人信息。

## Maintainers

A static Pages site cannot write into itself. The optional secured connector uses POST /submit on a separately configured HTTPS service. To enable it set PUDDING_INBOX to an existing private, persistent directory **outside** the repository and any web root, accessible only to the service and reviewers. Keep it separate from image catalogs. Set the public build variable PUDDING_SUBMISSIONS=true only after the connector and its matching PUDDING_CONNECT_ORIGIN are ready. Do not grant additional repository permissions. The submission callback only reads the GitHub login. The separate skin-install flow can request a write to the user's own generator. Apply edge rate limits; archives and rejected receipts need an operator retention policy. Identical submissions return the same receipt. A queue entry is not a live listing.

In a trusted checkout with an installed build, review an individual file from a trusted local directory. Never execute a submitted branch, open external code, auto-follow source URLs, or auto-merge on upload. Use a fresh proof path. Confirm source ownership, author's identity, license and content yourself. Preview and approval are separate commands:

~~~sh
python -m pip install .
python tools/curate.py --review /private/inbox/receipt.json --proof preview/review-01
python tools/curate.py --approve /private/inbox/receipt.json --digest REVIEWED_DIGEST --slug author-night-run
~~~

Replace the receipt path and digest with the actual reviewed values. Check the preview, sanitized JSON and resulting diff. Approval creates a new gallery/author-night-run.json and regenerates docs/studio/community.js; it cannot overwrite an existing slug. Submit those two files only through the normal reviewed PR path. It does not commit, deploy or modify an account. A final Pages build regenerates the index from approved sources; deploy the reviewed default branch with Publish Studio. A prebuilt /docs deployment needs the checked-in index. Remove an entry by reviewing a deletion, regenerating the index and republishing. Copies and Git history may still exist.

Limits: 900000 bytes per submission, 5 tags, finite built-in IDs, embedded static PNG only in [known slots](../docs/SKINS.md), 180 approved entries / 12 MB normalized data per index. PNG metadata is stripped before indexing, but the operator must still check the original. Artwork is licensed individually, not automatically relicensed under the source repository's license.
