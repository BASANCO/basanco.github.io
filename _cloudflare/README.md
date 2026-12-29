# basanco.org (Cloudflare)

This folder makes Cloudflare publish this same repository at https://basanco.org.
GitHub Pages leaves folders that start with "_" out of https://basanco.github.io, so this folder never shows there.
Both addresses stay up and show the same pages: commit a change once, and both update.

- Cloudflare Worker: basanco-site (Workers & Pages), connected to BASANCO/basanco.github.io, branch main
- Build command: `python3 _cloudflare/build.py` (copies the site into `_cloudflare/public/` and points its full
  https://basanco.github.io links at https://basanco.org)
- Deploy command: `npx wrangler deploy --config _cloudflare/wrangler.jsonc`
- Custom domains: basanco.org and www.basanco.org (www and http:// go to https://basanco.org)
- `/tiktok/...` and `/pinterest/...` on basanco.org forward to basanco.github.io while `TOOLS_ON_GITHUB` is "1",
  because the TikTok and Pinterest apps' sign-in addresses are registered there.
