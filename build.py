"""Builds the Basan Co site (static HTML). Run: python3 build.py   (writes folder/index.html pages next to it, so URLs are /privacy/ etc.).
Edit the BRANDS list or the page texts below, then rebuild. BASE changes once a custom domain is added."""
import hashlib
import json
import os
from pathlib import Path

BASE = "https://basanco.github.io"
UPDATED = "December 12, 2026"
OUT = Path(__file__).parent
CONTACT_ENDPOINT = "https://script.google.com/macros/s/AKfycbyrjE48Kt0b9zvqdcGeIiwvZceHgXRwYLsOH5PaI1k8AOIRHCizELi876wOp12T5Z-b/exec"   # "Basan Co contact helper" Apps Script (checks reCAPTCHA)
# Google reCAPTCHA v2 ("I'm not a robot" box) on the contact form. Public site key of the "Basan Co contact" key
# (domains basanco.github.io and basanco.org). The secret key lives only in the contact helper's Script Properties.
RECAPTCHA_SITE_KEY = "6LcRRVQuAAAAAOsgskd_RKYKTeC74JxyaCFqbATd"
# Book formatting and publishing packages, sold through Fiverr (Services page). Match the live gig.
FIVERR_GIG = "https://www.fiverr.com/basantaaryal/format-and-publish-your-book-on-amazon-kdp-as-ebook-paperback-and-hardcover"
FIVERR_PACKAGES = [   # (tier, name, US$ price, what it includes, delivery days, checklist)
    ("Basic", "Ebook ready", 30, "Your ebook formatted and live on Amazon Kindle, with keywords and categories.", 3, [
        "Clean, reflowable ebook (EPUB/KPF) with a clickable table of contents",
        "Amazon KDP Kindle ebook setup",
        "7 researched keywords and 3 categories",
        "A polished book description",
        "Step-by-step help with the upload, so we never need your password",
        "ISBN options available as extras (ebooks don&rsquo;t need one)",
    ]),
    ("Standard", "Ebook + paperback", 65, "Your ebook and a print-ready paperback, set up on Amazon KDP with your cover sized to fit.", 5, [
        "Everything in Basic",
        "Print-ready paperback interior: trim size, margins, page numbers, running headers, chapter openers and drop caps",
        "Your cover sized to KDP&rsquo;s exact spine and bleed",
        "Amazon KDP paperback setup",
        "ISBN options available as extras",
    ]),
    ("Premium", "Full launch", 175, "All three Amazon KDP formats (ebook, paperback, hardcover), plus IngramSpark, Apple Books, Google Play and Kobo.", 10, [
        "Everything in Standard",
        "Print-ready hardcover interior, with your cover sized for the hardcover",
        "All three formats set up on Amazon KDP: ebook, paperback and hardcover",
        "Setup on IngramSpark, Apple Books, Google Play and Kobo",
        "Guidance through each store&rsquo;s signup",
        "The 10 days start once your store accounts are approved",
        "ISBN options available as extras",
    ]),
]
SERVICE_EXTRAS = [   # (name, US$ price, unit, what it is, extra days). Match the gig's extras.
    ("ISBN by Basan Co", 55, " per print format", "Your print book published under the Basan Co imprint, with an ISBN for each print format. A signed agreement is required.", 2),
    ("Your own ISBN setup", 25, "", "We set up your own Bowker ISBN and match your imprint on KDP and the other stores.", 2),
]
PACKAGE_SUBJECTS = __import__("json").dumps({t.lower(): f"Question about {t} ({n})" for t, n, *_ in FIVERR_PACKAGES})
SERVICE_GENRES = ["Horror and thriller", "Literary fiction", "Memoir and biography", "Mystery", "Romance",
                  "Science fiction", "Fantasy", "Self-help and wellness", "True crime", "Poetry"]

BRANDS = [
    ("ShadowMindex", "YouTube · Podcast · Social",
     "Long-form episodes on psychology and philosophy, with quotes from named, public-domain sources.",
     [("YouTube", "https://www.youtube.com/@ShadowMindex"), ("Website", "https://shadowmindex.github.io"),
      ("Spotify", "https://open.spotify.com/show/21MDP0u7GFhkWyUo2jL2SC"),
      ("Instagram", "https://www.instagram.com/shadowmindexofficial"), ("TikTok", "https://www.tiktok.com/@shadowmindex"),
      ("Threads", "https://www.threads.net/@shadowmindexofficial"), ("Facebook", "https://www.facebook.com/1376570708882713")]),
    ("QuietEscapeCanopy", "YouTube",
     "Long, calm nature soundscapes for sleep, focus and rest.",
     [("YouTube", "https://www.youtube.com/@QuietEscapeCanopy")]),
    ("FixWisely", "YouTube · Social",
     "Clear, practical how-to videos for everyday fixes.",
     [("YouTube", "https://www.youtube.com/@FixWisely"), ("Website", "https://fixwisely.github.io"),
      ("Instagram", "https://www.instagram.com/fixwisely"), ("TikTok", "https://www.tiktok.com/@fixwisely"),
      ("Threads", "https://www.threads.net/@fixwisely"), ("Facebook", "https://www.facebook.com/fixwisely")]),
    ("Smart Shelf Picks", "Website · Social",
     "A small, independent U.S. shopping guide: useful finds and real deals, with clearly marked affiliate links.",
     [("Website", "https://smartshelfpicks.github.io"), ("Pinterest", "https://www.pinterest.com/smartshelfpicks/"),
      ("Instagram", "https://www.instagram.com/smartshelfpicks/"), ("TikTok", "https://www.tiktok.com/@smartshelfpicks"),
      ("Facebook", "https://www.facebook.com/smartshelfpicks")]),
]
BRAND_NAMES = "ShadowMindex, QuietEscapeCanopy, FixWisely, Smart Shelf Picks and the author Blair Atwood"   # Blair added owner 12-21

NAV = [("/", "Home"), ("/services/", "Services"), ("/contact/", "Contact"), ("/privacy/", "Privacy"),
       ("/terms/", "Terms"), ("/data-deletion/", "Data deletion")]


def write(path, html):
    """path '/' or '/privacy/' -> writes index.html in that folder (clean URLs, no .html)."""
    d = OUT / path.strip("/")
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(html, encoding="utf-8")


def page(fname, title, desc, body, extra_head=""):
    links = "\n      ".join(f'<a href="{h}"{" class=\"active\"" if h == fname else ""}>{t}</a>' for h, t in NAV)
    canonical = f"{BASE}{fname}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <meta name="theme-color" content="#0b0c10">
  <meta name="facebook-domain-verification" content="6kl0talxwyc3fd7uh89pgm9y7p3mi7" />
  <meta property="og:site_name" content="Basan Co">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="{BASE}/assets/og-image.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="/style.css">
{extra_head}</head>
<body>
<header>
  <div class="container nav">
    <a href="/" class="brand"><img src="/assets/logo.svg" alt="" width="36" height="36" style="border:0;border-radius:9px"><span>Basan Co</span></a>
    <nav class="nav-links">
      {links}
    </nav>
  </div>
</header>

<main class="container">
{body}
</main>

<footer>
  <div class="container footer-row">
    <div>&copy; 2026 Basan Co. Independent media and publishing.</div>
    <div class="footer-links">
      <a href="/contact/">Contact</a>
      <a href="/privacy/">Privacy Policy</a>
      <a href="/terms/">Terms of Service</a>
      <a href="/data-deletion/">Data Deletion</a>
    </div>
  </div>
</footer>
</body>
</html>
"""


def legal(badge, h1, sections):
    parts = [f'  <section>\n    <span class="badge">{badge}</span>\n    <h1>{h1}</h1>\n    <p class="lead">Last updated: {UPDATED}</p>\n    <div class="legal-box">']
    for h, paras in sections:
        parts.append(f"      <h2>{h}</h2>")
        for p in paras:
            parts.append(p if p.lstrip().startswith("<ul") else f"      <p>{p}</p>")
    parts.append("    </div>\n  </section>")
    return "\n".join(parts)


AUTHORS = [   # authors Basan Co publishes (owner 12-21); kept out of the Organization sameAs (an author is not the same entity)
    ("Blair Atwood", "Author · Crime fiction", "Author of the crime thriller <em>Call Her Back</em>.",
     [("Website", "https://blairatwood.com/"), ("Amazon", "https://www.amazon.com/author/blairatwood"),
      ("YouTube", "https://www.youtube.com/@Blair_Atwood"), ("Instagram", "https://www.instagram.com/_blairatwood_/"),
      ("TikTok", "https://www.tiktok.com/@_blairatwood_"), ("Threads", "https://www.threads.com/@_blairatwood_"),
      ("Facebook", "https://www.facebook.com/atwoodblair"), ("X", "https://x.com/_blairatwood_")]),
]


def build():
    card = lambda name, tag, desc, links: f"""      <article class="card brand-card">
        <div class="tag">{tag}</div>
        <h3>{name}</h3>
        <p>{desc}</p>
        <div class="links">{''.join(f'<a href="{u}" target="_blank" rel="noopener">{l} →</a>' for l, u in links)}</div>
      </article>"""
    authors = "\n".join(card(*a) for a in AUTHORS)
    cards = "\n".join(f"""      <article class="card brand-card">
        <div class="tag">{tag}</div>
        <h3>{name}</h3>
        <p>{desc}</p>
        <div class="links">{''.join(f'<a href="{u}" target="_blank" rel="noopener">{l} →</a>' for l, u in links)}</div>
      </article>""" for name, tag, desc, links in BRANDS)
    home = f"""  <section class="hero">
    <span class="badge">Basan Co</span>
    <h1>Independent media and publishing</h1>
    <p class="lead">Basan Co is a small, independent U.S. publisher. We publish educational and relaxing video, podcasts, guides and books on YouTube, podcast apps, social media and the web.</p>
    <div class="btn-row"><a class="btn btn-primary" href="/contact/">Contact us</a><a class="btn" href="/privacy/">Privacy Policy</a></div>
  </section>
  <section>
    <h2 style="margin-bottom:18px">Channels and websites we publish</h2>
    <div class="grid">
{cards}
    </div>
  </section>
  <section style="margin-top:36px">
    <h2 style="margin-bottom:18px">Authors we publish</h2>
    <div class="grid">
{authors}
    </div>
  </section>"""
    org = ('  <script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"Basan Co",'
           f'"url":"{BASE}/","logo":"{BASE}/assets/logo-512.png"'
           '}</script>\n')   # no sameAs: the channels are published by Basan Co, not presented as owned by it (owner 12-21)
    write("/", page("/", "Basan Co — Independent media and publishing",
                    f"Basan Co publishes {BRAND_NAMES}.", home, org))

    privacy = legal("Legal", "Privacy Policy", [
        ("1. Who we are", [f"Basan Co (&ldquo;we,&rdquo; &ldquo;our,&rdquo; &ldquo;us&rdquo;) is an independent publisher based in the United States. "
                           f"This policy covers Basan Co and the channels and websites it publishes, including {BRAND_NAMES}, and the apps we use to publish them."]),
        ("2. Information we collect", [
            "The websites we publish do not require accounts or logins. We do not ask for payment details.",
            'The one exception is our TikTok posting tool at <a href="/tiktok/" style="text-decoration:underline">basanco.github.io/tiktok</a>, which uses TikTok&rsquo;s own sign-in. Section 4 explains what it receives and keeps.',
            "If you send us a message through a contact form, we receive the name, email address and message you enter. We use them only to reply to you, and we never sell or share them.",
            'To stop spam, our contact form uses Google reCAPTCHA, which checks that a person, not a bot, is sending the message. It runs only on the contact page. Google collects details such as your IP address and how you use the page to do this, under the <a href="https://policies.google.com/privacy" style="text-decoration:underline">Google Privacy Policy</a> and <a href="https://policies.google.com/terms" style="text-decoration:underline">Terms of Service</a>.',
            "The websites we publish are hosted on GitHub Pages, which may process standard technical request logs (such as IP address, browser type and time of visit). Some of the websites we publish use Google Analytics for anonymous visit statistics; Google may use cookies for this, and you can opt out with the Google Analytics Opt-out Browser Add-on.",
            "Embedded videos are loaded from YouTube (privacy-enhanced mode where available). YouTube's own privacy policy applies when you play them."]),
        ("3. Affiliate links", ["Some of the websites we publish (such as Smart Shelf Picks) contain affiliate links. If you buy through one, we may earn a small commission at no extra cost to you. "
                                "When you click, the retailer or affiliate network may set its own cookies to track the referral; their privacy policies apply on their sites."]),
        ("4. Platforms and APIs", [
            "We use official platform APIs (including the YouTube Data API, YouTube Analytics API, Meta Graph API for Facebook, Instagram and Threads, TikTok Content Posting API and Pinterest API) only to publish to and manage the channels and accounts we publish on, and to read summary statistics about the posts we publish.",
            "Our apps are used only by us. They do not offer login to the public and do not collect, store or process personal data of other users. We do not sell, rent or harvest anyone's personal information.",
            "The one exception is our TikTok app, which any TikTok creator can also use to post their own videos, as described below.",
            "<strong>Pinterest.</strong> Our Pinterest app, &ldquo;Basan Co Pin Publisher&rdquo;, connects only to Pinterest business accounts that we manage (such as Smart Shelf Picks), and each account connects through Pinterest's own sign-in and consent screen (OAuth). With that permission it creates Pins on the boards we manage, each one chosen and scheduled by us, reads the boards we manage to pick where a Pin goes, and reads analytics for the Pins we publish and the accounts we manage. It does not read, follow, save, comment on or message other Pinners, and it does not collect or store any other Pinner's data.",
            "The Pinterest access tokens for the accounts we manage are stored privately on systems only we control, are never shared or sold, and are deleted when we disconnect the app. Pin analytics for the accounts we manage are used only to decide what to post next.",
            '<strong>TikTok.</strong> Our TikTok app, &ldquo;Media Publisher&rdquo;, posts to the TikTok accounts we manage (such as Smart Shelf Picks, ShadowMindex and FixWisely), and any TikTok creator can also use it at <a href="/tiktok/" style="text-decoration:underline">basanco.github.io/tiktok</a> to post their own videos. Every account connects through TikTok&rsquo;s own sign-in and consent screen (Login Kit). With that permission it uses the TikTok Content Posting API to upload videos the account holder chooses, either as drafts to finish in the TikTok app or as posts with the caption and settings they pick, and it reads basic profile information (and, for the accounts we manage, video statistics). On the public tool, nothing goes to TikTok until the person presses Post or Send to TikTok drafts.',
            "When another creator uses the tool, we receive from TikTok their display name, username, profile picture and the posting options TikTok allows for their account (such as who can see a post, and whether comments, Duet and Stitch are on), only to show them on the post screen. The video and caption they choose pass through a small Basan Co helper, running on Google Apps Script, straight to TikTok. We don&rsquo;t keep a copy of their video, caption or profile details, and we don&rsquo;t sell or share them.",
            "When a creator opens the My videos page, the tool also reads from TikTok, with their permission, their follower, following, like and video totals and a list of their public videos with each video&rsquo;s title, description, cover image, post date and view, like, comment and share counts, only to show them on that page. We don&rsquo;t keep these either.",
            "Another creator&rsquo;s TikTok access token is kept only in their own browser tab, never on our systems. It is removed when they sign out or close the tab, signing out also cancels it with TikTok, and it expires on its own within two hours. They can also remove Media Publisher from the connected apps in their TikTok settings at any time. To stop misuse, the posting tool limits each TikTok account to 10 posts a day. For that it keeps a scrambled (one-way hashed) form of the account&rsquo;s TikTok ID with that day&rsquo;s post count, which can&rsquo;t be turned back into the ID and is deleted the next day.",
            "The TikTok access tokens for the accounts we manage are stored privately on systems only we control, are never shared or sold, and are deleted when we disconnect the app.",
            'Our use of YouTube API Services is subject to the <a href="https://www.youtube.com/t/terms" style="text-decoration:underline">YouTube Terms of Service</a> and the <a href="https://policies.google.com/privacy" style="text-decoration:underline">Google Privacy Policy</a>.']),
        ("5. Data retention and deletion", ['See our <a href="/data-deletion/" style="text-decoration:underline">User Data Deletion &amp; Retention</a> page.']),
        ("6. Children", ["The websites we publish are not directed at children under 13, and we do not knowingly collect information from them."]),
        ("7. Changes", ["If we change this policy, we will update the date at the top of this page."]),
        ("8. Contact", ['Use our <a href="/contact/" style="text-decoration:underline">contact form</a>, or message any channel we publish on its official social accounts.']),
    ])
    write("/privacy/", page("/privacy/", "Privacy Policy — Basan Co", "Privacy policy for Basan Co and the channels and websites it publishes.", privacy))

    terms = legal("Legal", "Terms of Service", [
        ("1. Acceptance", [f"By using a Basan Co website, podcast feed or channel ({BRAND_NAMES}), you agree to these terms."]),
        ("2. Educational and informational purpose", ["The videos, podcasts, articles and guides we publish are for education, information and relaxation only. They are not medical, psychological, legal, financial or professional advice."]),
        ("3. Product information and affiliate links", ["Product picks, prices and deals are shared in good faith but change often; the retailer's page always shows the current price and terms. Some links are affiliate links (see our Privacy Policy). Purchases are made with the retailer, not with Basan Co."]),
        ("4. Intellectual property", ["Rights in the original scripts, narration and artwork that Basan Co publishes are reserved. Quotations and images from public-domain or licensed sources are credited where used. "
                                      "Personal, non-commercial sharing with a link to the original is welcome; re-uploading or commercial redistribution without permission is not allowed."]),
        ("5. Third-party services", ["The content we publish appears on and links to third-party platforms (such as YouTube, Spotify, Facebook, Instagram, TikTok and Pinterest). Their own terms apply when you use them."]),
        ("6. Limitation of liability", ["The websites, feeds and content we publish are provided &ldquo;as is&rdquo;, without warranties of any kind. Basan Co is not liable for damages arising from their use or from linked third-party services."]),
        ("7. Changes and contact", ['We may update these terms and will change the date above when we do. Questions: use our <a href="/contact/" style="text-decoration:underline">contact form</a>.']),
        ("8. Our TikTok posting tool", ['If you use our TikTok posting tool at <a href="/tiktok/" style="text-decoration:underline">basanco.github.io/tiktok</a>, you choose every video, caption and setting, and you are responsible for what you post. Your posts must follow TikTok&rsquo;s own terms and Community Guidelines, and TikTok&rsquo;s Music Usage Confirmation and Branded Content Policy apply where the tool shows them. The tool is free, is provided as is, and may sometimes be unavailable.']),
    ])
    write("/terms/", page("/terms/", "Terms of Service — Basan Co", "Terms of service for Basan Co and the channels and websites it publishes.", terms))

    dd = legal("Legal", "User Data Deletion &amp; Retention", [
        ("1. Who this covers", [f"This page covers Basan Co, the channels and websites it publishes ({BRAND_NAMES}), and every app we use to publish them, including our Meta apps &ldquo;Media Publisher&rdquo; and &ldquo;Smart Shelf Publisher&rdquo; and our TikTok and Google (YouTube) API projects."]),
        ("2. What our apps do and what they store", [
            "Our apps are used only by us, to publish videos and posts to the accounts we manage on YouTube, Facebook, Instagram, Threads, TikTok and Pinterest. They do not offer login to the public and do not collect, store or process the personal data of other users.",
            'The one exception is our TikTok app, which any TikTok creator can also use at <a href="/tiktok/" style="text-decoration:underline">basanco.github.io/tiktok</a> to post their own videos. For those creators we keep nothing: their access token stays in their own browser tab, is removed when they sign out or close the tab and expires within two hours, and their videos, captions and profile details pass straight to TikTok without a copy being kept.',
            "The only data our apps keep is about the accounts we manage: access tokens for those accounts, and summary statistics for the posts we publish (such as views and follower counts)."]),
        ("3. Data retention", [
            "Access tokens for the accounts we manage are kept only while we use them and are deleted when an app is disconnected. Summary statistics for the posts we publish are kept as long as they are needed for publishing.",
            "Contact form messages are kept only as long as needed to reply. We do not keep personal data about viewers, followers or other users."]),
        ("4. How to request deletion", ['If you believe we hold any data about you and want it deleted, send us a message through our <a href="/contact/" style="text-decoration:underline">contact form</a> with the subject &ldquo;Data deletion request&rdquo;, or message any channel we publish on its official social accounts. We will delete any data related to you within 30 days and confirm by reply.']),
        ("5. Removing an app from your account", ["You can remove an app yourself at any time: on Facebook go to Settings &amp; privacy &rarr; Settings &rarr; Apps and websites, find the app and choose Remove. On Google, go to your Google Account &rarr; Security &rarr; Third-party apps with account access. On Pinterest and TikTok, remove the app from the list of connected apps in your account settings, which ends its access right away."]),
    ])
    write("/data-deletion/", page("/data-deletion/", "User Data Deletion & Retention — Basan Co",
                                                 "How Basan Co retains and deletes data, and how to request deletion.", dd))

    # TikTok posting tool: public sign-in (/tiktok/, also the Login Kit redirect) and the post screen (/tiktok/post/).
    # A version tag from each file's contents, so phones load new code at once instead of an old cached copy.
    def _v(name):
        return hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiktok", name), "rb").read()).hexdigest()[:10]
    tt_head = ('  <link rel="stylesheet" href="/tiktok/tiktok.css?v=' + _v("tiktok.css") + '">\n'
               '  <script src="/tiktok/config.js?v=' + _v("config.js") + '"></script>\n  <script src="/tiktok/app.js?v=' + _v("app.js") + '"></script>\n')
    tt_signin = """  <section class="hero">
    <span class="badge">For TikTok creators</span>
    <h1>Post your videos to TikTok with Basan Co</h1>
    <p class="lead">Connect your own TikTok account, choose a video, write your caption and pick who can see it. Basan Co sends it to TikTok only when you press Post, and shows how your videos are doing.</p>
    <div class="btn-row"><button type="button" class="btn btn-primary" id="tt-login">Continue with TikTok</button></div>
    <p class="tt-msg" id="tt-msg"></p>
  </section>
  <section class="tt-wrap">
    <div class="tt-panel">
      <h2>What Basan Co can do with your TikTok account</h2>
      <ul class="tt-list">
        <li>Show your TikTok display name and profile picture, so you can see which account you're using.</li>
        <li>Upload a video you choose, either as a post with the caption and settings you pick, or to your TikTok drafts to finish in the TikTok app.</li>
        <li>Show your public videos with their view, like, comment and share counts, and your follower and like totals, on your My videos page.</li>
        <li>Nothing else. It doesn't read your messages or anyone else's account, and it never posts without you pressing the button.</li>
      </ul>
      <p class="tt-hint">TikTok will ask you to allow Media Publisher, the Basan Co posting app, and shows exactly what it can do before you continue. Your sign-in stays only in this browser tab, is removed when you sign out or close the tab, and Basan Co doesn't save it. You can also remove Media Publisher from the connected apps in your TikTok settings at any time.</p>
      <p class="tt-hint">See our <a class="u" href="/privacy/">Privacy Policy</a> and <a class="u" href="/terms/">Terms of Service</a>.</p>
    </div>
  </section>"""
    write("/tiktok/", page("/tiktok/", "Post to TikTok — Basan Co",
                           "Connect your TikTok account and post your own videos with Basan Co.", tt_signin, tt_head)
          .replace("<body>", '<body data-tt="signin">', 1))

    tt_post = """  <section class="tt-wrap" style="padding-top:36px">
    <div class="tt-panel tt-account">
      <div class="tt-who"><img id="tt-avatar" alt="" src="/assets/logo.svg"><div><div class="name" id="tt-name">Loading your TikTok account...</div><div class="handle" id="tt-handle"></div></div></div>
      <div class="tt-actions"><a class="btn" href="/tiktok/videos/" id="tt-videos-link">My videos</a><button type="button" class="btn" id="tt-logout">Sign out</button></div>
    </div>
    <p class="tt-msg" id="tt-top-msg"></p>
    <form id="tt-form" autocomplete="off">
      <div class="tt-panel">
        <h2>Your video</h2>
        <div class="tt-field">
          <label for="tt-file">Choose a video</label>
          <input type="file" id="tt-file" accept="video/mp4,video/quicktime,video/webm">
          <video id="tt-preview" class="tt-preview" controls playsinline></video>
          <p class="tt-msg" id="tt-file-msg"></p>
        </div>
      </div>
      <div class="tt-panel" id="tt-direct">
        <h2>Post to TikTok</h2>
        <div class="tt-field">
          <label for="tt-caption">Caption</label>
          <textarea id="tt-caption" maxlength="2200" placeholder="Write a caption. #hashtags and @mentions work here."></textarea>
          <div class="tt-hint" id="tt-count">0 / 2200</div>
        </div>
        <div class="tt-field">
          <label for="tt-privacy">Who can see this video</label>
          <select id="tt-privacy" required><option value="" selected disabled>Choose who can see it</option></select>
          <div class="tt-hint" id="tt-bc-note"></div>
          <div class="tt-note">While Basan Co is waiting for TikTok's approval, posts can only go to accounts set to private, and each post is visible only to you.</div>
        </div>
        <div class="tt-field tt-checks">
          <span class="tt-label">Let viewers</span>
          <label><input type="checkbox" id="tt-comment"> Comment</label>
          <label><input type="checkbox" id="tt-duet"> Duet</label>
          <label><input type="checkbox" id="tt-stitch"> Stitch</label>
        </div>
        <div class="tt-field tt-checks">
          <label class="tt-switch"><span><strong>Disclose video content</strong><br><span class="tt-hint">Turn on if this video promotes a brand, product or service.</span></span><input type="checkbox" id="tt-disclose"></label>
          <div class="tt-sub" id="tt-disclose-box">
            <label><input type="checkbox" id="tt-your-brand"> <span><strong>Your brand</strong> &middot; you're promoting yourself or your own business</span></label>
            <label><input type="checkbox" id="tt-branded"> <span><strong>Branded content</strong> &middot; you're promoting another brand or a third party</span></label>
            <div class="tt-hint" id="tt-label"></div>
          </div>
        </div>
        <p class="tt-declare" id="tt-declare"></p>
        <span id="tt-post-wrap" style="display:inline-block"><button type="button" class="btn btn-primary" id="tt-post" disabled>Post</button></span>
        <button type="button" class="btn" id="tt-cancel">Cancel</button>
      </div>
      <div class="tt-panel" id="tt-inbox">
        <h2>Or send it to your TikTok drafts</h2>
        <p class="tt-hint" style="margin-bottom:12px">TikTok sends you an inbox notification. Tap it in the TikTok app to add your caption, choose settings and post.</p>
        <button type="button" class="btn" id="tt-inbox-btn" disabled>Send to TikTok drafts</button>
      </div>
    </form>
    <div class="tt-progress" id="tt-progress"><div id="tt-bar"></div></div>
    <button type="button" class="btn" id="tt-stop" style="margin-top:12px;display:none">Stop upload</button>
    <p class="tt-msg" id="tt-status"></p>
  </section>"""
    write("/tiktok/post/", page("/tiktok/post/", "Post to TikTok — Basan Co",
                                "Choose a video, caption and audience, then post to your TikTok account.", tt_post, tt_head)
          .replace("<body>", '<body data-tt="post">', 1))

    tt_videos = """  <section class="tt-wrap" style="padding-top:36px">
    <div class="tt-panel tt-account">
      <div class="tt-who"><img id="tt-avatar" alt="" src="/assets/logo.svg"><div><div class="name" id="tt-name">Loading your TikTok account...</div><div class="handle" id="tt-handle"></div></div></div>
      <div class="tt-actions"><a class="btn" href="/tiktok/post/">Post a video</a><button type="button" class="btn" id="tt-logout">Sign out</button></div>
    </div>
    <p class="tt-msg" id="tt-top-msg"></p>
    <div class="tt-panel">
      <h2>Your account</h2>
      <div class="tt-stats">
        <div><span class="num" id="tt-followers">&ndash;</span><span class="lbl">Followers</span></div>
        <div><span class="num" id="tt-likes">&ndash;</span><span class="lbl">Likes</span></div>
        <div><span class="num" id="tt-vcount">&ndash;</span><span class="lbl">Videos</span></div>
      </div>
    </div>
    <div class="tt-panel">
      <div class="tt-head"><h2>Your videos</h2><button type="button" class="btn" id="tt-refresh">Refresh</button></div>
      <p class="tt-hint" style="margin-bottom:12px">Your public TikTok videos, newest first, with the counts TikTok reports right now.</p>
      <div id="tt-vlist"></div>
      <button type="button" class="btn" id="tt-more" style="display:none;margin-top:12px">Load more</button>
      <p class="tt-msg" id="tt-vmsg"></p>
    </div>
  </section>"""
    write("/tiktok/videos/", page("/tiktok/videos/", "My TikTok videos — Basan Co",
                                  "See your TikTok videos with their views, likes, comments and shares.", tt_videos, tt_head)
          .replace("<body>", '<body data-tt="videos">', 1))

    # Pinterest tool for Basan Co's own accounts: sign-in (/pinterest/, also the OAuth redirect),
    # Pins and boards (/pinterest/post/) and analytics (/pinterest/analytics/). Not linked from the menus.
    def _pv(name):
        return hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pinterest", name), "rb").read()).hexdigest()[:10]
    pn_head = ('  <meta name="robots" content="noindex">\n'
               '  <link rel="stylesheet" href="/tiktok/tiktok.css?v=' + _v("tiktok.css") + '">\n'
               '  <link rel="stylesheet" href="/pinterest/pinterest.css?v=' + _pv("pinterest.css") + '">\n'
               '  <script src="/pinterest/config.js?v=' + _pv("config.js") + '"></script>\n  <script src="/pinterest/app.js?v=' + _pv("app.js") + '"></script>\n')
    pn_account = """    <div class="tt-panel tt-account">
      <div class="tt-who"><img id="pn-avatar" alt="" src="/assets/logo.svg"><div><div class="name" id="pn-name">Loading your Pinterest account...</div><div class="handle" id="pn-handle"></div></div></div>
      <div class="tt-actions">{links}<button type="button" class="btn" id="pn-logout">Sign out</button></div>
    </div>
    <p class="tt-msg" id="pn-top-msg"></p>"""
    pn_signin = """  <section class="hero">
    <span class="badge">Basan Co Pin Publisher</span>
    <h1>Post Pins and see analytics for Basan Co's Pinterest accounts</h1>
    <p class="lead">This page is for Basan Co's own Pinterest accounts, such as Smart Shelf Picks. Connect an account to create boards, post Pins you choose and see how they're doing.</p>
    <div class="btn-row"><button type="button" class="btn btn-primary" id="pn-login">Continue with Pinterest</button><button type="button" class="btn" id="pn-login-test">Continue in Test mode</button></div>
    <p class="tt-msg" id="pn-msg"></p>
  </section>
  <section class="tt-wrap">
    <div class="tt-panel">
      <h2>What Basan Co Pin Publisher can do with the account</h2>
      <ul class="tt-list">
        <li>Show the account's name and profile picture, so you can see which account you're using.</li>
        <li>List its boards, create a new board, and post a Pin you choose, with the image, title, description and link you enter.</li>
        <li>Show the account's Pins and their analytics: impressions, saves, Pin clicks and link clicks.</li>
        <li>Nothing else. It doesn't read, follow or message other Pinners, and it never posts without you pressing the button.</li>
      </ul>
      <p class="tt-hint">Pinterest asks you to allow Basan Co Pin Publisher and shows what it can do before you continue. Only Basan Co's own accounts can connect. The sign-in stays only in this browser tab and is removed when you sign out or close the tab. You can also remove Basan Co Pin Publisher from the connected apps in your Pinterest settings at any time.</p>
      <p class="tt-hint">Test mode uses Pinterest's sandbox: Pins and boards made there are visible only to you. See our <a class="u" href="/privacy/">Privacy Policy</a> and <a class="u" href="/terms/">Terms of Service</a>.</p>
    </div>
  </section>"""
    write("/pinterest/", page("/pinterest/", "Pinterest — Basan Co Pin Publisher",
                              "Basan Co Pin Publisher: post Pins and see analytics for Basan Co's own Pinterest accounts.", pn_signin, pn_head)
          .replace("<body>", '<body data-pn="signin">', 1))

    pn_post = """  <section class="tt-wrap" style="padding-top:36px">
""" + pn_account.replace("{links}", '<a class="btn" href="/pinterest/analytics/">Analytics</a>') + """
    <div class="tt-panel">
      <h2>Where to post</h2>
      <div class="pn-modes">
        <label><input type="radio" name="pn-mode" id="pn-mode-live"> Live Pinterest</label>
        <label><input type="radio" name="pn-mode" id="pn-mode-test"> Test mode <span class="pn-badge">only you see it</span></label>
      </div>
      <div class="tt-note" id="pn-mode-note"></div>
    </div>
    <div class="tt-panel" id="pn-connect" style="display:none">
      <p class="tt-hint" style="margin-bottom:12px">Connect your Pinterest account for this mode. Each mode has its own sign-in.</p>
      <button type="button" class="btn btn-primary" id="pn-connect-btn">Connect Pinterest</button>
    </div>
    <div id="pn-work" style="display:none">
      <div class="tt-panel">
        <h2>Board</h2>
        <div class="tt-field">
          <label for="pn-board">Post to this board</label>
          <select id="pn-board"><option value="" selected disabled>Loading your boards...</option></select>
        </div>
        <div class="tt-field">
          <span class="tt-label">Or create a new board</span>
          <div class="pn-row">
            <input type="text" id="pn-new-name" maxlength="50" placeholder="Board name">
            <input type="text" id="pn-new-desc" maxlength="500" placeholder="Description (optional)">
          </div>
          <button type="button" class="btn" id="pn-new-btn" style="margin-top:10px">Create board</button>
          <p class="tt-msg" id="pn-board-msg"></p>
        </div>
      </div>
      <div class="tt-panel">
        <h2>Your Pin</h2>
        <div class="tt-field">
          <label for="pn-file">Choose an image (JPEG or PNG, under 10 MB)</label>
          <input type="file" id="pn-file" accept="image/jpeg,image/png">
          <div class="tt-hint">Or paste an image address:</div>
          <input type="url" id="pn-url" placeholder="https://..." style="margin-top:6px">
          <img id="pn-preview" class="pn-preview" alt="">
          <p class="tt-msg" id="pn-file-msg"></p>
        </div>
        <div class="tt-field"><label for="pn-title">Title</label><input type="text" id="pn-title" maxlength="100" placeholder="Up to 100 characters"></div>
        <div class="tt-field">
          <label for="pn-desc">Description</label>
          <textarea id="pn-desc" maxlength="800" placeholder="Up to 800 characters"></textarea>
          <div class="tt-hint" id="pn-desc-count">0 / 800</div>
        </div>
        <div class="tt-field"><label for="pn-link">Link</label><input type="url" id="pn-link" placeholder="https://... where the Pin leads"></div>
        <div class="tt-field"><label for="pn-alt">Alt text</label><input type="text" id="pn-alt" maxlength="500" placeholder="Describe the image for people using screen readers"></div>
        <button type="button" class="btn btn-primary" id="pn-post" disabled>Post Pin</button>
        <button type="button" class="btn" id="pn-cancel">Cancel</button>
        <p class="tt-msg" id="pn-status"></p>
      </div>
      <div class="tt-panel">
        <h2>Recent Pins</h2>
        <div id="pn-pins"></div>
        <button type="button" class="btn" id="pn-more-pins" style="display:none;margin-top:12px">Load more</button>
        <p class="tt-msg" id="pn-pins-msg"></p>
      </div>
    </div>
  </section>"""
    write("/pinterest/post/", page("/pinterest/post/", "Pins and boards — Basan Co Pin Publisher",
                                   "Create boards and post Pins to Basan Co's own Pinterest accounts.", pn_post, pn_head)
          .replace("<body>", '<body data-pn="post">', 1))

    pn_analytics = """  <section class="tt-wrap" style="padding-top:36px">
""" + pn_account.replace("{links}", '<a class="btn" href="/pinterest/post/">Pins and boards</a>') + """
    <div class="tt-panel" id="pn-connect" style="display:none">
      <p class="tt-hint" style="margin-bottom:12px">Analytics come from live Pinterest. Connect your account to see them.</p>
      <button type="button" class="btn btn-primary" id="pn-connect-btn">Connect Pinterest</button>
    </div>
    <div id="pn-work" style="display:none">
      <div class="tt-panel">
        <div class="tt-head"><h2>Your account</h2>
          <div class="tt-actions"><select id="pn-range" class="btn"><option value="7">Last 7 days</option><option value="30" selected>Last 30 days</option><option value="90">Last 90 days</option></select>
          <button type="button" class="btn" id="pn-refresh">Refresh</button></div></div>
        <div class="pn-sum" id="pn-sum" style="margin-top:14px"></div>
        <div class="pn-days" id="pn-days"></div>
        <p class="tt-msg" id="pn-sum-msg"></p>
      </div>
      <div class="tt-panel">
        <h2>Top Pins</h2>
        <div id="pn-top"></div>
        <p class="tt-msg" id="pn-top-msg2"></p>
      </div>
      <div class="tt-panel">
        <h2>Your Pins</h2>
        <p class="tt-hint" style="margin-bottom:12px">Newest first. Press Show stats for a Pin's numbers in the range above.</p>
        <div id="pn-apins"></div>
        <button type="button" class="btn" id="pn-amore" style="display:none;margin-top:12px">Load more</button>
        <p class="tt-msg" id="pn-apins-msg"></p>
      </div>
    </div>
  </section>"""
    write("/pinterest/analytics/", page("/pinterest/analytics/", "Pinterest analytics — Basan Co Pin Publisher",
                                        "Analytics for Basan Co's own Pinterest accounts.", pn_analytics, pn_head)
          .replace("<body>", '<body data-pn="analytics">', 1))

    # Services: book formatting and publishing, ordered through Fiverr (owner 12-29). Owner 12-29: every detail on
    # the Fiverr gig belongs here too, so visitors never need Fiverr to understand a package. Keep packages, prices,
    # delivery times, extras and FAQ the same as the live gig; edit FIVERR_PACKAGES / SERVICE_EXTRAS when it changes.
    def pkg_card(tier, name, price, desc, days, items):
        pkg_url = f"{FIVERR_GIG}?pckg_id={[t for t, *_ in FIVERR_PACKAGES].index(tier) + 1}"   # opens that package's tab
        li = "\n".join(f"            <li>{x}</li>" for x in items)
        return f"""      <article class="card pkg-card">
        <div class="tag">{tier}</div>
        <h3>{name}</h3>
        <p class="pkg-price">US${price}</p>
        <p>{desc}</p>
        <p class="pkg-time">Delivery: {days} days</p>
        <details class="pkg-more">
          <summary>See what&rsquo;s included</summary>
          <ul class="pkg-list">
{li}
          </ul>
        </details>
        <div class="btn-row"><a class="btn btn-primary" href="{pkg_url}" target="_blank" rel="noopener">Order on Fiverr</a><a class="btn" href="/contact/?package={tier.lower()}">Contact me</a></div>
      </article>"""
    pkg_cards = "\n".join(pkg_card(*p) for p in FIVERR_PACKAGES)
    extras = "\n".join(f"""        <li><strong>{n}: US${pr}</strong>{u}, adds {d} days. {w}</li>""" for n, pr, u, w, d in SERVICE_EXTRAS)
    genres = ", ".join(SERVICE_GENRES)
    faq = [
        ("Do I keep the rights and royalties to my book?",
         "Yes. You keep your copyright and every royalty. You pay once for the package."),
        ("Do I need an ISBN?",
         "Not for ebooks. Print books need one per format: use KDP&rsquo;s free one, buy your own from Bowker (we can set it up), or publish under the Basan Co imprint with an ISBN included."),
        ("What does &ldquo;Published by Basan Co&rdquo; mean?",
         "Basan Co is listed as the publisher and supplies the ISBN for each print format, used on every store. We sign a short agreement first. You keep your copyright and royalties, and the book stays in your own KDP account."),
        ("Can I move a Basan Co ISBN to another publisher later?",
         "No. That ISBN belongs to the Basan Co edition. A new edition with another publisher needs its own ISBN."),
        ("What file should I send?",
         "A Word file (.docx) or Google Doc works best. Send your front cover as a high-resolution JPG or PDF. If you need a cover designed from scratch, message us first."),
        ("Will my book become a bestseller?",
         "No one can honestly promise that. We make sure your book is formatted correctly, accepted by the stores and set up with strong keywords and categories."),
        ("Do you need my KDP password?",
         "No. We prepare every file and walk you through the upload step by step. Never send us a password."),
        ("How long do IngramSpark, Apple Books, Google Play and Kobo take?",
         "Each store needs an account in your name with your own tax and bank details, which only you can enter. Approval times vary by store. Premium&rsquo;s 10 days start once your accounts are approved, and we guide you through each signup."),
    ]
    faq_html = "\n".join(f"""      <details class="faq-item">
        <summary>{q}</summary>
        <p>{ans}</p>
      </details>""" for q, ans in faq)
    services = f"""  <section>
    <span class="badge">Services</span>
    <h1>Book formatting and publishing</h1>
    <p class="lead">Finished your manuscript? We turn it into a professional ebook, paperback or hardcover and get it live on the stores. We publish our own books the same way, so we know where uploads get rejected and how to avoid it.</p>
  </section>
  <section>
    <h2 style="margin-bottom:18px">Packages</h2>
    <div class="grid">
{pkg_cards}
    </div>
    <p class="pkg-note">Prices are Fiverr prices, before Fiverr&rsquo;s service fee; Fiverr shows the final total at checkout. Questions first? <a href="/contact/" style="text-decoration:underline">Send us a message</a>.</p>
  </section>
  <section style="margin-top:36px">
    <h2 style="margin-bottom:12px">Extras</h2>
    <div class="card">
      <ul class="svc-list">
{extras}
      </ul>
      <p>Prefer KDP&rsquo;s free ISBN? That costs nothing extra.</p>
    </div>
  </section>
  <section style="margin-top:36px">
    <h2 style="margin-bottom:12px">Why work with us</h2>
    <div class="card">
      <ul class="svc-list">
        <li>We publish our own books, so we know where uploads get rejected and how to avoid it.</li>
        <li>You keep every right and every royalty.</li>
        <li>Clear updates at each step.</li>
        <li>No promises of rankings or sales. We make sure your book is ready to compete.</li>
      </ul>
      <p>Genres we work with: {genres}.</p>
    </div>
  </section>
  <section style="margin-top:36px">
    <h2 style="margin-bottom:12px">What we need from you</h2>
    <div class="card">
      <ul class="svc-list">
        <li>Your manuscript (Word or Google Doc preferred) and your cover, if you have one.</li>
        <li>Your book title, subtitle and author name exactly as they should appear, and the formats you want.</li>
        <li>Your ISBN choice for print, and your trim size (for example 6 x 9 in), or we can pick it.</li>
        <li>Your genre, a short summary, and anything special about the layout: images, tables, footnotes, a dedication or an author bio.</li>
      </ul>
      <p>If your book has many images, tables or a special layout, <a href="/contact/" style="text-decoration:underline">send us a message</a> before ordering.</p>
    </div>
  </section>
  <section style="margin-top:36px">
    <h2 style="margin-bottom:12px">Questions</h2>
    <div class="card faq">
{faq_html}
    </div>
  </section>"""
    svc_style = """  <style>
    .pkg-card .pkg-price { font-size: 1.6rem; font-weight: 700; margin: 4px 0 8px; }
    .pkg-card .pkg-time { font-size: 0.9rem; opacity: 0.8; }
    .pkg-more { margin: 12px 0 16px; }
    .pkg-more summary, .faq-item summary { cursor: pointer; font-weight: 600; }
    .pkg-more summary { text-decoration: underline; text-underline-offset: 3px; }
    .pkg-list { margin: 10px 0 0 20px; line-height: 1.6; font-size: 0.95rem; }
    .pkg-card .btn-row { margin-top: 8px; }
    .pkg-note { margin-top: 14px; font-size: 0.9rem; opacity: 0.85; }
    .svc-list { margin: 8px 0 8px 20px; line-height: 1.7; }
    .faq-item { padding: 12px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.1); }
    .faq-item:last-child { border-bottom: 0; }
    .faq-item p { margin-top: 8px; }
  </style>
"""
    write("/services/", page("/services/", "Services: book formatting and publishing — Basan Co",
                             "Book formatting and publishing on Amazon KDP and other stores, from ebook to hardcover. Packages from US$30, ordered through Fiverr.",
                             services, svc_style))

    style = """  <style>
    .contact-card { max-width: 680px; margin-top: 20px; }
    .form-group { margin-bottom: 18px; }
    .form-group label { display: block; font-weight: 600; margin-bottom: 6px; font-size: 0.95rem; }
    .form-group input, .form-group textarea { width: 100%; padding: 12px 14px; border-radius: 8px;
      border: 1px solid rgba(255, 255, 255, 0.16); background: rgba(255, 255, 255, 0.04); color: inherit; font: inherit; }
    .form-group input:focus, .form-group textarea:focus { outline: none; border-color: var(--accent-hover); }
    .form-group textarea { min-height: 150px; resize: vertical; }
    .form-note { margin-top: 14px; font-size: 0.9rem; }
    .status-ok { display: none; color: #4ade80; font-weight: 600; }
    .status-err { display: none; color: #f87171; font-weight: 600; }
    .human-check { margin: 4px 0 18px; min-height: 78px; }
  </style>
  <script src="https://www.google.com/recaptcha/api.js" async defer></script>
"""
    contact = f"""  <section>
    <span class="badge">Get in touch</span>
    <h1>Contact Basan Co</h1>
    <p class="lead">Questions about anything we publish, partnerships, or a data request? Send a message and we will reply by email.</p>
    <div class="card contact-card">
      <form id="contact-form" method="POST">
        <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
        <div class="form-group"><label for="n">Your name</label><input type="text" id="n" name="name" required></div>
        <div class="form-group"><label for="m">Your email address</label><input type="email" id="m" name="email" placeholder="you@example.com" required></div>
        <div class="form-group"><label for="s">Subject</label><input type="text" id="s" name="subject" placeholder="Partnership, question, data deletion request..." required></div>
        <div class="form-group"><label for="t">Message</label><textarea id="t" name="message" required></textarea></div>
        <div class="g-recaptcha human-check" data-sitekey="{RECAPTCHA_SITE_KEY}" data-theme="dark"></div>
        <noscript><p class="form-note">The form needs JavaScript on to check that you&rsquo;re a person.</p></noscript>
        <div class="btn-row"><button type="submit" id="submit-btn" class="btn btn-primary">Send message</button></div>
        <p id="status-ok" class="form-note status-ok">Thank you! Your message has been sent.</p>
        <p id="status-human" class="form-note status-err" role="alert">Please tick &ldquo;I&rsquo;m not a robot&rdquo; first. If it shows pictures, pick the ones it asks for, or press the headphones button to hear an audio puzzle.</p>
        <p id="status-err" class="form-note status-err">Could not send right now. Please try again in a moment.</p>
      </form>
    </div>
  </section>
<script>
const ENDPOINT_URL = "{CONTACT_ENDPOINT}";
const form = document.getElementById('contact-form'), btn = document.getElementById('submit-btn');
const okEl = document.getElementById('status-ok'), errEl = document.getElementById('status-err');
const humanEl = document.getElementById('status-human');
// Owner 12-29: a package's "Contact me" button opens /contact/?package=<tier>; fill the subject, still editable.
const PACKAGE_SUBJECTS = {PACKAGE_SUBJECTS};
const pkgKey = new URLSearchParams(location.search).get('package');
const subjEl = document.getElementById('s');
if (pkgKey && Object.prototype.hasOwnProperty.call(PACKAGE_SUBJECTS, pkgKey) && !subjEl.value) {{ subjEl.value = PACKAGE_SUBJECTS[pkgKey]; }}
form.addEventListener('submit', async function (e) {{
  e.preventDefault();
  humanEl.style.display = 'none';
  if (!window.grecaptcha || !grecaptcha.getResponse()) {{ humanEl.style.display = 'block'; return; }}
  btn.disabled = true; btn.textContent = 'Sending...'; okEl.style.display = 'none'; errEl.style.display = 'none';
  try {{
    const params = new URLSearchParams(new FormData(form));
    const res = await fetch(ENDPOINT_URL, {{ method: 'POST', body: params }});
    if (!res.ok) throw new Error('HTTP ' + res.status);
    const result = await res.json();
    if (!result.ok) throw new Error(result.error || 'failed');
    form.reset(); okEl.style.display = 'block';
  }} catch (err) {{ (String(err.message) === 'human_check' ? humanEl : errEl).style.display = 'block'; }}
  finally {{ btn.disabled = false; btn.textContent = 'Send message'; if (window.grecaptcha) grecaptcha.reset(); }}
}});
</script>"""
    write("/contact/", page("/contact/", "Contact — Basan Co", "Contact Basan Co.", contact, style))

    pages = ["", "services/", "contact/", "privacy/", "terms/", "data-deletion/", "tiktok/"]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"  <url><loc>{BASE}/{p}</loc></url>\n" for p in pages) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    (OUT / "README.md").write_text("# Basan Co\n\nSite of Basan Co (sole proprietor trade name), the publisher of: "
                                   f"{BRAND_NAMES}.\n\nLegal pages here cover everything Basan Co publishes and every app. Edit `build.py`, run `python3 build.py`, commit.\n")


if __name__ == "__main__":
    build()
    print("built", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("index.html")))
