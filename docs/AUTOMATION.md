# Profile automation / 自动更新

Prefer an agent? See [one-sentence setup](AGENT_SETUP.md). The workflow itself never edits another repository. Only the separate local setup helper can edit an authorized profile.

[配图步骤：下载配置、上传到正确目录、开通 Pages](QUICKSTART.md)

## First run / 首次生成

Use a public copy with the Studio workflow on its default branch (preview: feat/cart-embed), **not** a copy of the workflow file by itself. The workflow installs the Python package from that checkout. GitHub may disable Actions in forks; inspect the code before enabling it. Organization policies, billing limits or branch restrictions can prevent publication. This is a candidate workflow, tested with a local Git remote, not yet run on hosted CI.

在完整项目的公开副本中，进入 Actions → **Make my dessert calendar** → **Run workflow**，选择默认分支。运行完成后查看 Summary，复制自动生成的 HTML 到你的个人主页。手动运行也会写入副本的 output 分支。复制动作由你决定，工作流不会更改其他仓库。

The output branch must be absent or dedicated to pudding.gif and pudding.png only. If you have a different output branch, use a separate repository instead. Review the default **public** visibility: anyone can fetch these files. The input is the public calendar, including any counts the profile owner already chose to show. Private repository access is not needed.

## Change skins without changing your image URL / 原地址换装

Put the Studio export **pudding.json** on your own generator's default branch at the repository root, not in output. Run the workflow once manually. A card takes precedence over THEME, MODE and SHOW_TOOLS; the source login and schedule remain separate. Without the file, the variables below still work. Invalid settings fail before publication. The render job installs Noto CJK if missing for custom text. It has no repository write token. The publish job emits changed and revision outputs after the push; a downstream notifier can skip identical results.

已有主页先看图片地址来自哪里。链接指向旧版个人仓库时，单独升级本项目不会更换那份脚本。先在独立生成副本跑通并确认两张图，再由本人决定是否一次性改链接。相同副本里换装只更新根目录的 pudding.json，点一次 Run workflow，不动主页。想回退，恢复上一份配方后再运行；删掉配方则恢复变量设置。程序升级单独同步经审阅的源码提交，保留个人配方。运行日志的 --version 与 workflow 的源提交一起标识代码，output 的提交标识成图，三者不是同一个版本。自动刷新不等于自动升级。

## Variables / 配置

Settings → Secrets and variables → Actions → **Variables** → New repository variable. Use ordinary variables, never secrets or personal tokens.

| Name | Default | Meaning |
| --- | --- | --- |
| PUDDING_ENABLED | unset | Set to true for scheduled updates / 开启定时更新 |
| PUDDING_USER | repository owner | Public user login, not a URL / 个人账号名；组织仓库请指定用户 |
| PUDDING_THEME | strawberry | strawberry / mint / twilight / cart |
| PUDDING_SHOW_TOOLS | false | true adds an 84 px label strip / 默认隐藏技术栈，设为 true 开启 |
| PUDDING_MODE | auto | auto / full / compact |

Manual runs work without the schedule variable. With PUDDING_ENABLED=true, a change to the root pudding.json on the default branch also requests an update. This includes removing the file to restore the fallback settings. The output branch is not watched. A repeat with identical image bytes creates no output commit.

开启 PUDDING_ENABLED 后，默认分支根目录的 pudding.json 发生变化时也会刷新。删除它可恢复原来的变量配置。关闭此变量后只剩手动生成。 Changes take effect on the next run. The schedule is **03:27 UTC daily (北京时间 11:27)**; GitHub may delay or disable inactive schedules. Remove the variable to skip future scheduled updates, or disable the workflow to stop triggers entirely. Reverting the profile snippet or disabling the workflow does not remove published files or history.

## Safety and troubleshooting / 排错

- The unprivileged render job reads the source; the separate publishing job downloads only its image artifact. Its ephemeral repository token requests contents:write. The script pushes only to output without force and skips identical bytes. This is a script constraint, not a branch-scoped token. PR tests have read-only access; this workflow has no PR trigger.
- **Skipped**: check default branch and PUDDING_ENABLED. **403**: check repository policy with the maintainer rather than pasting credentials. **Missing or stale calendar**: confirm the logged-out profile works, review the source page format and try the offline demo. No fallback to invented contributions.
- **No new commit**: compare the images; an unchanged result is expected. **Old image**: check the output branch first, then allow time for GitHub caches. **Output collision**: never delete an unrelated branch to make this work.
- 渲染失败不会进入发布步骤。自动更新任务会使用 Actions 运行时间及短期制品存储，是否计费取决于账号和仓库政策。关闭自动更新不会自动删除已公开的图片和历史。
