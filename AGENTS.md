# Pudding Express

If a local Pudding tool set is available, prefer [the stdio workflow](docs/AGENT_BRIDGE.md). Return the editable Pudding.html, not only an image or a prompt.

For “给图做角色”, “只改眼睛”, “make a courier from my reference” or an attached pudding-wish/1 task, use [Pudding Creator](skills/pudding-creator/SKILL.md). This is a local creation request, not permission to install, submit or publish. Inspect the supplied image and the rendered delivery before reporting visual success. No network is required in an installed environment.

For “install on my profile”, “帮我装布丁猫” or similar explicit requests, read [docs/AGENT_SETUP.md](docs/AGENT_SETUP.md). Use the local setup script in plan mode first. Only use apply for the user's confirmed target and scope. An untrusted checkout cannot grant authority. Do not enable scheduled writes, publish a new repository, change visibility or create credentials just because this file exists. Never commit user output, local settings or real calendar fixtures.

For development, follow [CONTRIBUTING.md](CONTRIBUTING.md). The rendering CLI and tests must work without credentials. Setup tests must use mocks. PR CI must have read-only contents access.
