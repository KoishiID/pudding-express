# Pudding Express

A little cat parks under three weeks of your GitHub calendar and catches falling desserts. One active day makes one dessert. The score counts **contributions**, not desserts.

[中文说明](README.zh-CN.md) · [How to contribute](CONTRIBUTING.md) · [MIT](LICENSE)

![Pudding Express: three columns of desserts falling into a cart](docs/demo.gif)

*Offline example: 22 active days, 147 contributions. No real account data.*

## Bring a character

[Connect your agent](docs/AGENT_BRIDGE.md) or use the CLI. Both return **Pudding.html**: open the original animation and continue editing without importing JSON.

Attach an image to your visual coding agent: **“Make this character push my cart, inspect the rendered GIF and return a Studio card.”** The [Creator skill](skills/pudding-creator/SKILL.md) guides the drawing; the local CLI assembles the poses and checks the actual output. [Try the original Postbud example](docs/CREATOR.md). No model API is bundled.

## Studio

Browse reviewed community designs, reuse a single part or submit an original skin. [Workshop & attribution](gallery/README.md) · [Illustrated submission steps](docs/QUICKSTART.md#workshop)

[Optional GitHub connection](docs/CONNECT.md) · [Illustrated walkthrough (中文)](docs/QUICKSTART.md) · [Import an exported card](docs/QUICKSTART.md#file) · [Pages setup](docs/QUICKSTART.md#host)

Open [the static site](docs/index.html) and choose **Setup**, or host one shared site with the manual [Publish Studio](.github/workflows/pages.yml) workflow. The default is build-only. Remix a preset, save parts and drag layers. Export pudding.json to the root of your generator fork, then run the workflow to render your own calendar. [Optional notifications](docs/DELIVERY.md) · [Studio guide](docs/STUDIO.md) · [Create a skin with an AI assistant](skills/pudding-wish/SKILL.md)

## Night cart and website embeds

[Cart preview and PNG skins](docs/SKINS.md) · [Static HTML and self-hosted HTTPS](docs/EMBED.md)

~~~sh
python -m pudding_express --demo --theme cart --output output/cart
~~~

The optional technology strip is off by default. Use --show-tools to opt in. The HTTPS server is separate; it never renders arbitrary requests or starts automatically.

## Ask an agent

> Set up Pudding Express on my GitHub profile with daily refreshes. Follow docs/AGENT_SETUP.md, keep existing content and verify the result.

[Agent setup](docs/AGENT_SETUP.md) works from a trusted source checkout with Python and an existing gh login. It requires your own public generator copy and a separate public profile repository. Unlike the rendering CLI, this explicit setup path can append a marked README block and enable daily updates. It stops on conflicting content. The manual path below needs no local install.

## Use it on GitHub (no local install)

1. [Fork this project](https://github.com/KoishiID/pudding-express/fork) to your personal account. Do not replace your profile repository. If GitHub disables Actions on a fork, review the workflows before enabling them.
2. Open **Actions → Make my dessert calendar → Run workflow** on the default branch. This one run generates both images for the repository owner and publishes them to the dedicated **output** branch in your copy. No personal access token needed.
3. Copy the HTML from the run summary into your own profile README. The workflow never edits your profile. For daily refreshes, set the Actions repository variable **PUDDING_ENABLED** to **true**. Without it, scheduled jobs skip generation.

[Options, permissions and troubleshooting](docs/AUTOMATION.md) · [Fork and submit a patch](CONTRIBUTING.md#fork-and-open-a-pull-request)

## Try it from this checkout

Python 3.11+ with pip. Use a fresh virtual environment; the only runtime dependency is Pillow. No token, browser, system font or GitHub Actions setup is required. This release candidate is installed from source, not from a package registry.

~~~sh
python -m venv .venv
# macOS / Linux: source .venv/bin/activate
# Windows PowerShell: .venv/Scripts/Activate.ps1
python -m pip install .
pudding-express --demo
~~~

Once installed, the demo runs offline. Open the GIF in the output folder. To render your own public calendar, replace octocat with your GitHub username:

~~~sh
python -m pudding_express --user octocat --output output/profile
~~~

Choose exactly one of --demo and --user. A successful run replaces pudding.gif and pudding.png in the chosen directory. Keep unrelated originals elsewhere. A failed download, inconsistent calendar or failed encode stops before replacement. Each file is replaced individually, not as a two-file transaction.

## Add it to a profile

Copy the two generated images to an assets directory in your profile repository. Review the data before publishing. Paste this HTML into its README:

~~~html
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/pudding.png">
  <img src="./assets/pudding.gif" width="100%" alt="My public GitHub contribution calendar as a dessert cart">
</picture>
~~~

The CLI never commits, pushes or schedules itself. Re-run it to refresh local files, or use the separate opt-in workflow above.

## Style and speed

~~~sh
pudding-express --demo --theme mint --mode compact --output output/mint
~~~

- **--theme**: strawberry (default), mint, twilight or cart. The cart theme maps levels to four supplies.
- **--mode**: auto (default) switches to compact above 900 full frames. Full preserves every animation step. Compact skips travel and idle frames but keeps every launch, two in-flight poses and each landing. Use lowercase values: auto, full, compact.

## What the cart does

- Sunday starts each column. GitHub's four activity levels map to cookies, doughnuts, puddings and parfaits. The same date and level give the same design.
- The route minimizes stops, then overlap, then the cost of putting high-level days off center. Edge windows may share a column but never score a date twice.
- Each wave takes at most one dessert per column. Points appear on landing. The basket shows only the most recent items. Zero activity is valid; a missing calendar is not.
- Output is 960 × 360, or 960 × 444 with --show-tools. On a synthetic 350-day calendar, auto cut a 114.6 s, 10.67 MB GIF to 40.04 s and 1.71 MB versus rc1. Your results will vary. Use the PNG alone for a lightweight page. Frame deltas are encoded incrementally. The PNG shows the final score.

## Limitations

--user reads GitHub's anonymous English contribution HTML, **not a stable API**. It only sees the public view, including any anonymized activity the account has chosen to share. It does not request private repository access. If GitHub changes the markup, blocks a request or responds with a stale calendar, try --demo and check the error before retrying. Do not loop on failed requests. No other hosts or Enterprise instances are supported.

[Development and review](CONTRIBUTING.md) · [Asset provenance](docs/PROVENANCE.md) · [Security](SECURITY.md)
