"""Shared layout for the static Work3 site."""

import html
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://work3.ai"
PLACEHOLDERS = []
ANALYTICS = json.loads((ROOT / "site" / "data" / "analytics.json").read_text(encoding="utf-8"))
UMAMI_WEBSITE_ID = ANALYTICS.get("umamiWebsiteId") or "REPLACE_WITH_UMAMI_WEBSITE_ID"
META_PIXEL_ID = ANALYTICS.get("metaPixelId") or "REPLACE_WITH_META_PIXEL_ID"
PAID_SUBSCRIBE = "https://wrk3.substack.com/subscribe?utm_source=work3-site"


def is_placeholder_id(value):
    return (not value) or str(value).startswith("REPLACE_WITH_")


def umami_ready():
    return not is_placeholder_id(UMAMI_WEBSITE_ID)


def pixel_ready():
    return not is_placeholder_id(META_PIXEL_ID)

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def esc(value):
    return html.escape("" if value is None else str(value), quote=True)


def tbd(text, extra_class=""):
    """Record an unresolved note. Do not render it: unconfirmed copy stays off the page."""
    PLACEHOLDERS.append({"kind": "tbd", "text": text})
    return ""


def confirm(text):
    """Record an unresolved note. Do not render it: unconfirmed copy stays off the page."""
    PLACEHOLDERS.append({"kind": "confirm", "text": text})
    return ""


def strip_emoji(text):
    kept = []
    for ch in text or "":
        if unicodedata.category(ch) in {"So", "Sk", "Cn"}:
            continue
        kept.append(ch)
    return " ".join("".join(kept).split())


def fmt_date(iso):
    year, month, day = iso[:10].split("-")
    return f"{int(day)} {MONTHS[int(month) - 1]} {year}"


def load_json(name):
    return json.loads((ROOT / "site" / "data" / name).read_text(encoding="utf-8"))


def author_keys(names):
    keys = []
    for name in names:
        if name.startswith("Matteo"):
            keys.append("matteo")
        elif name.startswith("Andy"):
            keys.append("andy")
        else:
            keys.append("guest")
    return " ".join(dict.fromkeys(keys))


def access_bits(audience):
    if audience == "only_paid":
        return "Paid", "paid", "For paid subscribers", "Subscribe to read"
    if audience == "only_subscribers":
        return "Subscribers", "subscribers", "For subscribers", "Subscribe to read"
    return "Free", "free", "Free", "Read on Substack"


def essay_card(post, topic=""):
    title = strip_emoji(post["title"])
    subtitle = strip_emoji(post["subtitle"])
    names = [n for n in post.get("authors") or [] if n]
    short, access, long_label, link_text = access_bits(post.get("audience"))
    author = esc(" and ".join(names)) if names else ""
    author_html = f'<p class="essay-meta">{author}</p>' if author else ""
    longer = "" if short == long_label else f' <span class="essay-meta">{esc(long_label)}</span>'
    return f"""<article class="essay-card" data-topic="{esc(topic)}" data-authors="{esc(author_keys(names))}" data-access="{esc(access)}">
      <p class="essay-meta"><span class="badge badge-{esc(access)}">{esc(short)}</span>{longer} <time datetime="{esc(post['date'][:10])}">{esc(fmt_date(post['date']))}</time></p>
      <h3><a href="{esc(post['url'])}">{esc(title)}</a></h3>
      {f'<p>{esc(subtitle)}</p>' if subtitle else ''}
      {author_html}
      <p><a href="{esc(post['url'])}">{esc(link_text)}</a></p>
    </article>"""


def subscribe_form(micro=None, form_id="sub", convert=False):
    note = ""
    if micro:
        note += f'<p class="micro" id="{form_id}-note">{esc(micro)}</p>'
    note += "<p class=\"micro\">You'll finish on Substack. Confirm from the email they send.</p>"
    described = f' aria-describedby="{form_id}-note"' if micro else ""
    convert_attr = ' data-convert="1"' if convert else ""
    return f"""<form class="subscribe-form" action="https://wrk3.substack.com/subscribe" method="get" novalidate{convert_attr}>
      <label class="sr-only" for="{form_id}-email">Email</label>
      <input id="{form_id}-email" type="email" name="email" placeholder="you@company.com" autocomplete="email" required{described}>
      <button class="button" type="submit">Subscribe free</button>
      <input type="hidden" name="utm_source" value="work3-site">
      <p class="form-error" role="alert" hidden>That address does not look right.</p>
      {note}
    </form>"""


def video_button(youtube_id, title, poster=None):
    klass = "lite-video has-poster" if poster else "lite-video"
    style = f' style="background-image:url({esc(poster)})"' if poster else ""
    return f"""<button type="button" class="{klass}" data-youtube-id="{esc(youtube_id)}" data-title="{esc(title)}"{style}>
      <span class="play-mark" aria-hidden="true">Play</span>
      <span class="sr-only">Play video: {esc(title)}. Loads YouTube only after this click.</span>
    </button>"""


def head(title, description, path, robots=None, og_name="home", json_ld=None):
    canonical = f"{SITE}/" if not path else f"{SITE}/{path.strip('/')}/"
    if path == "404.html":
        canonical = f"{SITE}/404.html"
    og = f"{SITE}/assets/og/{og_name}.png"
    robots_tag = f'<meta name="robots" content="{esc(robots)}">' if robots else ""
    ld = ""
    if json_ld:
        ld = '<script type="application/ld+json">' + json.dumps(json_ld, ensure_ascii=False) + "</script>"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{canonical}">
  {robots_tag}
  <meta property="og:site_name" content="Work3">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{og}">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
  <link rel="icon" type="image/png" sizes="512x512" href="/assets/favicon-512.png">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <meta name="theme-color" content="#121121">
  <link rel="preload" href="/assets/fonts/inter-latin-400.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/inter-latin-700.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/newsreader-latin-500.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/styles.css">
  <!-- Analytics IDs live in site/data/analytics.json. Rebuild after changing them.
       Placeholder IDs that start with REPLACE_WITH_ never load Umami or the Meta pixel. -->
  <script>
    window.WORK3_ANALYTICS = {{
      umamiWebsiteId: "{esc(UMAMI_WEBSITE_ID)}",
      metaPixelId: "{esc(META_PIXEL_ID)}"
    }};
    (function () {{
      var websiteId = window.WORK3_ANALYTICS.umamiWebsiteId;
      if (!websiteId || websiteId.indexOf("REPLACE_WITH_") === 0) return;
      var script = document.createElement("script");
      script.defer = true;
      script.src = "https://cloud.umami.is/script.js";
      script.setAttribute("data-website-id", websiteId);
      document.head.appendChild(script);
    }})();
  </script>
  {ld}
</head>"""


def current(key, active):
    return ' aria-current="page"' if key == active else ""


def header(active, layout="site"):
    if layout == "landing":
        return """<a class="skip" href="#main">Skip to content</a>
<header class="site-header landing-header">
  <div class="header-inner">
    <a class="brand" href="/join/"><img src="/assets/work3-symbol-transparent.png" width="40" height="40" alt="Work3"></a>
    <a class="landing-privacy" href="/privacy/">Privacy</a>
  </div>
</header>"""
    service_keys = {"services", "speaking", "workshops", "advisory", "research"}
    services_current = ' aria-current="page"' if active in service_keys else ""
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="/"><img src="/assets/work3-symbol-transparent.png" width="40" height="40" alt="Work3"></a>
    <nav class="primary-nav" id="site-nav" aria-label="Primary">
      <a href="/articles/"{current("articles", active)}>Essays</a>
      <a href="/video/"{current("video", active)}>Video</a>
      <a href="/charts/"{current("charts", active)}>7 Charts</a>
      <a href="/talks/"{current("talks", active)}>Talks</a>
      <div class="dropdown">
        <a href="/services/"{services_current}>Services</a>
        <button type="button" class="dropdown-toggle" aria-expanded="false" aria-controls="services-menu" aria-label="Open the services menu"><span class="chevron" aria-hidden="true"></span></button>
        <div class="dropdown-panel" id="services-menu">
          <a href="/services/speaking/"{current("speaking", active)}>Speaking</a>
          <a href="/services/workshops/"{current("workshops", active)}>Workshops</a>
          <a href="/services/advisory/"{current("advisory", active)}>Advisory</a>
          <a href="/services/research/"{current("research", active)}>Research</a>
        </div>
      </div>
      <a href="/partners/"{current("partners", active)}>Partners</a>
      <a href="/about/"{current("about", active)}>About</a>
    </nav>
    <a class="button header-subscribe" href="/newsletter/"{current("newsletter", active)}>Subscribe</a>
    <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav">Menu</button>
  </div>
</header>"""


def cookie_banner():
    if not pixel_ready():
        return ""
    if umami_ready():
        copy = (
            "We use Umami, a cookieless analytics tool, to see which pages help readers. "
            "With your permission we also load the Meta pixel to measure our ads."
        )
    else:
        copy = "With your permission we load the Meta pixel to measure our ads."
    return f"""<div class="cookie-banner" id="cookie-banner" hidden>
  <div class="cookie-inner" role="dialog" aria-labelledby="cookie-title">
    <h2 id="cookie-title" class="sr-only">Cookies</h2>
    <p>{esc(copy)}</p>
    <div class="cookie-actions">
      <button type="button" class="button" id="cookie-accept">Accept</button>
      <button type="button" class="button secondary" id="cookie-reject">Reject</button>
      <a href="/privacy/">Privacy</a>
    </div>
  </div>
</div>
"""


_FOOTER = None
_LANDING_FOOTER = None


def footer(layout="site"):
    global _FOOTER, _LANDING_FOOTER
    if layout == "landing":
        if _LANDING_FOOTER is None:
            _LANDING_FOOTER = _landing_footer_html()
        return _LANDING_FOOTER
    if _FOOTER is None:
        _FOOTER = _footer_html()
    return _FOOTER


def cookie_settings_html():
    if not pixel_ready():
        return ""
    return '<p><button type="button" class="link-button" id="cookie-settings">Cookie settings</button></p>'


def _landing_footer_html():
    return f"""<footer class="site-footer band-dark landing-footer">
  <div class="wrap">
    <p>Work3. Research and writing on work after jobs.</p>
    <div class="footer-base">
      <p><a href="/privacy/">Privacy</a> · <a href="mailto:hello@work3.ai">hello@work3.ai</a></p>
      {cookie_settings_html()}
    </div>
  </div>
</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>"""


def _footer_html():
    social = tbd(
        "X, Bluesky, Instagram and a YouTube channel URL are not confirmed. "
        "LinkedIn and Substack profiles for Matteo and Andy are on the About page."
    )
    return f"""<footer class="site-footer band-dark">
  <div class="wrap">
    <img class="footer-logo" src="/assets/work3-symbol-transparent.png" width="64" height="64" alt="Work3">
    <p>Work3. Research and writing on work after jobs.</p>
    <div class="footer-grid">
      <div>
        <h2>Read</h2>
        <ul>
          <li><a href="/articles/">Essays</a></li>
          <li><a href="/video/">Video</a></li>
          <li><a href="/charts/">7 Charts</a></li>
          <li><a href="/talks/">Talks</a></li>
        </ul>
      </div>
      <div>
        <h2>Work with us</h2>
        <ul>
          <li><a href="/services/speaking/">Speaking</a></li>
          <li><a href="/services/workshops/">Workshops</a></li>
          <li><a href="/services/advisory/">Advisory</a></li>
          <li><a href="/services/research/">Research</a></li>
          <li><a href="/partners/">Partnerships</a></li>
        </ul>
      </div>
      <div>
        <h2>Work3</h2>
        <ul>
          <li><a href="/about/">About</a></li>
          <li><a href="/contact/">Contact</a></li>
          <li><a href="/newsletter/">Newsletter</a></li>
          <li><a href="/privacy/">Privacy</a></li>
          <li><a href="mailto:hello@work3.ai">hello@work3.ai</a></li>
        </ul>
      </div>
    </div>
    {('<h2>Social</h2>' + social) if social else ''}
    <div class="footer-base">
      <p>Sponsored content is always labelled.</p>
      {cookie_settings_html()}
    </div>
  </div>
</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>"""


def page(title, description, path, active, body, robots=None, og_name=None, json_ld=None, page_id=None, layout="site"):
    og_name = og_name or (path.strip("/") or "home").split("/")[-1] or "home"
    if path in {"", "index.html"}:
        og_name = "home"
    pid = page_id or active or "page"
    return (
        head(title, description, path, robots=robots, og_name=og_name, json_ld=json_ld)
        + f'\n<body data-page="{esc(pid)}">\n'
        + header(active, layout=layout)
        + cookie_banner()
        + f'\n<main id="main">\n{body}\n</main>\n'
        + footer(layout=layout)
    )


def write_page(rel, html_text):
    dest = ROOT / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html_text, encoding="utf-8")
    return dest


def redirect(target, label):
    url = f"{SITE}{target}"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Moved</title>
  <link rel="canonical" href="{url}">
  <meta http-equiv="refresh" content="0; url={target}">
  <script>location.replace("{target}")</script>
</head>
<body>
  <p><a href="{target}">This page has moved. Continue to {esc(label)}.</a></p>
</body>
</html>
"""
