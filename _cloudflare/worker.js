// basanco.org: serves the static site from public/ and sends a few requests elsewhere.
// - www.basanco.org and http:// go to https://basanco.org (301), so search engines see one address per page.
// - While TOOLS_ON_GITHUB is "1", the TikTok and Pinterest tools (/tiktok/..., /pinterest/...) go to the same page
//   on basanco.github.io (302, query kept), because the apps' registered sign-in addresses are still there.
const DOMAIN = "basanco.org";
const OLD_SITE = "https://basanco.github.io";
const TOOLS = /^\/(tiktok|pinterest)(\/|$)/;
const SECURITY = {
  "X-Content-Type-Options": "nosniff",
  "X-Frame-Options": "SAMEORIGIN",
  "Referrer-Policy": "strict-origin-when-cross-origin",
  "Strict-Transport-Security": "max-age=31536000",
};

const go = (to, status) => new Response(null, { status, headers: { Location: to, "Cache-Control": "no-store" } });

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const host = url.hostname;
    if (host === "www." + DOMAIN || (host === DOMAIN && url.protocol === "http:")) {
      return go(`https://${DOMAIN}${url.pathname}${url.search}`, 301);
    }
    if (env.TOOLS_ON_GITHUB === "1" && TOOLS.test(url.pathname)) {
      return go(`${OLD_SITE}${url.pathname}${url.search}`, 302);
    }
    const res = await env.ASSETS.fetch(req);
    const out = new Response(res.body, res);
    for (const [k, v] of Object.entries(SECURITY)) if (!out.headers.has(k)) out.headers.set(k, v);
    if (host.endsWith(".workers.dev")) out.headers.set("X-Robots-Tag", "noindex");
    return out;
  },
};
