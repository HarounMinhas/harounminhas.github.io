# Haroun Minhas — website and projects

Live: https://harounminhas.be/

## Public routes

- / — freelance website (generated from the private FreelanceWebsite repository)
- /apps/ — the existing portfolio and project overview
- /MusicDiscovery/, /workforce-scheduler/, /regex-playground/, /zen-writer/, /colorhunt/, /phase10/ — existing application URLs

## Repository layout

- freelance/: generated public snapshot. Edit the source in FreelanceWebsite; do not edit the generated copy here.
- portfolio-index.html: source of the original portfolio, published under /apps/.
- MusicDiscovery/: deployed output from HarounMinhas/MusicDiscovery. Do not edit; its external deployment flow overwrites it.
- Other project directories retain their existing code and builds.
- scripts/assemble-pages.py: builds the combined deployment directory and verifies internal links, canonical URLs, and app entrypoint assets.

GitHub Actions builds Phase10, assembles and verifies the site on main and integration branches, and publishes only main to GitHub Pages. The existing custom-domain configuration is not changed. The private source repository synchronizes reviewed website files using its configured GitHub Actions credential. No private source code, workflow files or credentials are copied here.

## Local build

Build Phase10 with pnpm in phase10/, then run python3 scripts/assemble-pages.py from this repository. Serve deploy/ as the web root (e.g. python3 -m http.server 8000 --directory deploy).

## Rollback

Revert the integration commits if the original portfolio must temporarily return to the root. The app folders and their URLs are unchanged.
