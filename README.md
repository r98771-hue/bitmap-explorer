# Bitmap Explorer

Automatic daily update of Bitcoin block data for [Bitmap Explorer](https://bitmap-gallery.surge.sh/explorer.html).

The workflow `.github/workflows/update-blocks.yml` runs every day at 05:23 UTC (06:23 CET in winter, 07:23 CEST in summer) and can also be started manually.

It appends new blocks from mempool.space into `site/blocks.bin` and `site/blocks.json`. Existing records are never rewritten. If the download fails or a height is missing, the run stops and the previous data stays unchanged.

`site/index.html` and `site/cz.html` are the public gallery pages already served by the live site. They are not stored in this repository. Immediately before a deploy, the workflow downloads the currently live copies and checks that each one is a large HTML page. If that download fails, nothing is deployed, so those pages are not removed.

Deploy uses the Surge CLI with repository secrets `SURGE_LOGIN` and `SURGE_TOKEN`.
