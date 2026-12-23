# Community shelf / 社区投稿架

Only reviewed, data-only Studio recipes belong here. The shelf starts empty; bundled examples are not user submissions. To try a friend's card privately, use Studio → Import JSON. Nothing is automatically published.

1. Start in the Studio. Save a card, set a unique name, author and accurate license. Export JSON. Only public, built-in parts are accepted here. Custom artwork needs a separate provenance review. Do not add executable code or URLs.
2. Render it from a trusted checkout with python -m pudding_express --demo --settings pudding.json --output output/check. Review both images. Share a synthetic preview, the card and asset attribution in an issue; request feedback before sending a PR. Never upload tokens or a real calendar snapshot.
3. After agreement, add only gallery/your-slug.json to a topic branch. Run python tools/curate.py; stage the regenerated docs/studio/community.js with the recipe. An accepted entry appears after the maintainer merges and publishes the site, not when you click Save.

先在工作台导入、预览和收藏。投稿时先填作者、名称、许可，只用内置部件，附合成预览和创作说明。外部 PNG 可在本机自由替换，进入公共库前需单独审核。用 GitHub Issue 先沟通，获同意后只提交配方与重新生成的索引。维护者检查权利、内容和预览后再收录。站点没有投稿时不会伪装已有社区作品。
