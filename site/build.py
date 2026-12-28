#!/usr/bin/env python3
"""Build the static Work3 site into the repository root for GitHub Pages.

Does not deploy. A push to main publishes work3.ai, so this only writes files.
There is no scheduled workflow: a commit to main would go live without a review.
"""

import json
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageDraw, ImageFont

from lib import (
    PLACEHOLDERS,
    ROOT,
    SITE,
    access_bits,
    confirm,
    essay_card,
    esc,
    fmt_date,
    load_json,
    page,
    pixel_ready,
    redirect,
    strip_emoji,
    subscribe_form,
    tbd,
    umami_ready,
    video_button,
    write_page,
    PAID_SUBSCRIBE,
)

ESSAYS = load_json("essays.json")
TOPICS = load_json("topics.json")
TOPIC_OF = TOPICS.get("map") or {}
POSTS = ESSAYS["posts"]
COVERS = {
    "brazils-new-weekend": "/assets/covers/brazils-new-weekend.jpg",
    "excited-unprepared-distrustful-how": "/assets/covers/excited-unprepared-distrustful-how.jpg",
    "the-nonlinear-advantage-and-system": "/assets/covers/the-nonlinear-advantage-and-system.jpg",
    "future-of-work-myths": "/assets/covers/future-of-work-myths.jpg",
    "work3-work-trends-2026": "/assets/covers/work3-work-trends-2026.jpg",
}


def bullets(items):
    return "<ul>" + "".join(f"<li>{esc(item)}</li>" for item in items) + "</ul>"


def portrait(src, alt):
    return (
        f'<figure class="portrait"><img src="{esc(src)}" alt="{esc(alt)}" width="720" height="900"></figure>'
    )


def issue_mock():
    post = POSTS[0]
    title = strip_emoji(post["title"])
    subtitle = strip_emoji(post["subtitle"])
    names = " and ".join(n for n in post.get("authors") or [] if n)
    meta = f'<time datetime="{esc(post["date"][:10])}">{esc(fmt_date(post["date"]))}</time>'
    if names:
        meta += f" · {esc(names)}"
    return f"""<a class="issue-card" href="{esc(post['url'])}">
      <img src="{esc(COVERS[post['slug']])}" alt="" width="160" height="90">
      <span class="issue-copy">
        <span class="issue-kicker">Latest issue</span>
        <span class="issue-title">{esc(title)}</span>
        <span class="issue-meta">{meta}</span>
        <span class="issue-excerpt">{esc(subtitle)}</span>
      </span>
    </a>"""


def essay_visual(post, feature=False):
    title = strip_emoji(post["title"])
    subtitle = strip_emoji(post["subtitle"])
    names = [n for n in post.get("authors") or [] if n]
    short, access, long_label, link_text = access_bits(post.get("audience"))
    author = esc(" and ".join(names)) if names else ""
    cover = COVERS.get(post["slug"], "")
    image = f'<img class="essay-cover" src="{esc(cover)}" alt="" width="1200" height="675">' if cover else ""
    kind = "essay-card essay-feature" if feature else "essay-card"
    longer = "" if short == long_label else f' <span class="essay-meta">{esc(long_label)}</span>'
    author_html = f'<p class="essay-meta">{author}</p>' if author else ""
    sub = f"<p>{esc(subtitle)}</p>" if subtitle else ""
    return f"""<article class="{kind}">
      {image}
      <div class="essay-copy">
        <p class="essay-meta"><span class="badge badge-{esc(access)}">{esc(short)}</span>{longer} <time datetime="{esc(post['date'][:10])}">{esc(fmt_date(post['date']))}</time></p>
        <h3><a href="{esc(post['url'])}">{esc(title)}</a></h3>
        {sub}
        {author_html}
        <p><a href="{esc(post['url'])}">{esc(link_text)}</a></p>
      </div>
    </article>"""


def start_here():
    rows = [
        (
            "Death of Entry Level Jobs",
            "Are we building a world of work with no way for beginners to begin?",
            "https://wrk3.substack.com/p/death-of-entry-level-jobs",
        ),
        (
            "The Last Stand of the Corporate Peacock",
            "Why return-to-office mandates may be less about productivity and more about power, status and old habits refusing to die.",
            "https://wrk3.substack.com/p/the-last-stand-of-the-corporate-peacock",
        ),
        (
            "The Decentralised Workforce",
            "How freelancers, creators and one-person empires are reshaping work, wealth and the future of the firm.",
            "https://wrk3.substack.com/p/the-decentralised-workforce",
        ),
        (
            "The Global Mega Trends Shaping the Future of Work",
            "A big-picture guide to the forces unbundling jobs, organisations, careers and the social contract.",
            "https://wrk3.substack.com/p/the-global-mega-trends-shaping-the",
        ),
        (
            "Future of Jobs Report 2025",
            "What the World Economic Forum's jobs forecast gets right, and where leaders should read it with caution.",
            "https://wrk3.substack.com/p/future-of-jobs-report-2025",
        ),
        (
            "AI-geism",
            "Will AI help older workers stay relevant, or become another excuse to write them off?",
            "https://wrk3.substack.com/p/ai-geism",
        ),
        (
            "The AI Adoption Illusion",
            "Doing daft things faster",
            "https://wrk3.substack.com/p/the-ai-adoption-illusion",
        ),
        (
            "What Comes After the Job?",
            "AI will not end work. But it may force us to rebuild the institutions we once attached to the job.",
            "https://wrk3.substack.com/p/what-comes-after-the-job",
        ),
    ]
    items = []
    for title, text, url in rows:
        items.append(
            f'<li><a href="{esc(url)}">{esc(title)}</a>. {esc(text)}</li>'
        )
    return "<ol>" + "".join(items) + "</ol>"


def questions():
    cards = [
        ("The post-job economy", "What happens when the job stops being the default container for income, status and learning?"),
        ("AI operating systems", "Who owns the layer where work is planned, delegated, done, remembered and measured?"),
        ("Agentic organizations", "How do companies change when teams of people and agents share the same processes?"),
        ("Skills and memory", "When execution gets cheap, what stays scarce? Context, taste, judgment and trust, for a start."),
        ("Labor, power and ownership", "Who benefits when worker knowledge turns into data, automation and platform rent?"),
        ("Careers after platforms", "How do you build leverage, reputation and resilience in AI-native markets?"),
    ]
    html = []
    for i, (title, text) in enumerate(cards, start=1):
        feature = " bento-feature" if i == 1 else ""
        html.append(
            f'<article class="bento-tile{feature}"><p class="index-no">{i:02d}</p><h3><a href="/articles/">{esc(title)}</a></h3><p>{esc(text)}</p></article>'
        )
    return f"""<section class="section band-dark chapter">
  <div class="wrap">
    <h2>Six questions we keep asking</h2>
    <p class="narrow">The future of work is a bundle of separate markets. Here is the part of it we follow.</p>
    <div class="bento">{''.join(html)}</div>
  </div>
</section>"""


def service_cards():
    icons = [
        '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="4" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M16 4v4M16 24v4M4 16h4M24 16h4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
        '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="5" y="7" width="9" height="7" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="18" y="7" width="9" height="7" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="5" y="18" width="9" height="7" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="18" y="18" width="9" height="7" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>',
        '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M6 24c4-8 6-12 10-12s6 4 10 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><circle cx="16" cy="10" r="2.2" fill="currentColor"/></svg>',
        '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M6 24V8M6 24h20" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path d="M10 20l5-6 4 3 6-8" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    ]
    cards = [
        ("Speaking", "Keynotes and briefings on work after jobs, agentic organizations and the AI operating system.", "/services/speaking/", "See speaking"),
        ("Workshops", "Sessions that give a team a shared language for what is changing and what to do next. 60 minutes to a full day.", "/services/workshops/", "See workshops"),
        ("Advisory", "Strategy for AI-native work: operating model, skills, workflows, organizational memory.", "/services/advisory/", "See advisory"),
        ("Custom research", "Original research and reports on a question your organization needs answered.", "/services/research/", "See research"),
    ]
    arts = [
        '<svg viewBox="0 0 360 240" aria-hidden="true"><path d="M28 196c48-18 72-96 128-104 62-8 86 54 148 28" fill="none" stroke="#ff5cc0" stroke-width="1.2" opacity="0.75"/><path d="M36 168c62-8 78-78 132-70 44 6 62 42 124 16" fill="none" stroke="#f3109d" stroke-width="1.7"/><path d="M180 28v132" stroke="#ff1f4f" stroke-width="1.15" opacity="0.9"/><circle cx="180" cy="34" r="8" fill="#f3109d"/><path d="M64 206h232" stroke="#3a3850" stroke-width="1"/><circle cx="92" cy="186" r="4.5" fill="#ff5cc0"/><circle cx="138" cy="194" r="3" fill="#ff5cc0" opacity="0.65"/><circle cx="222" cy="190" r="4.5" fill="#ff5cc0"/><circle cx="268" cy="178" r="3.5" fill="#ff1f4f"/><path d="M118 86c28 18 46 18 74 0" fill="none" stroke="#ff5cc0" stroke-width="1.2" opacity="0.8"/></svg>',
        '<svg viewBox="0 0 360 240" aria-hidden="true"><rect x="36" y="58" width="118" height="146" rx="18" fill="none" stroke="#ff5cc0" stroke-width="1.4"/><circle cx="72" cy="96" r="8" fill="none" stroke="#ff5cc0" stroke-width="1.3"/><path d="M58 150h74M58 166h52" stroke="#ff5cc0" stroke-width="1.2" opacity="0.8"/><rect x="118" y="28" width="132" height="168" rx="20" fill="#1c1b2e" stroke="#f3109d" stroke-width="1.6"/><path d="M146 72h76M146 96h58" stroke="#ff5cc0" stroke-width="1.3"/><circle cx="184" cy="132" r="16" fill="none" stroke="#f3109d" stroke-width="1.5"/><circle cx="184" cy="132" r="4" fill="#f3109d"/><rect x="206" y="70" width="118" height="132" rx="18" fill="none" stroke="#ff1f4f" stroke-width="1.4"/><path d="M230 108h70M230 126h48M230 144h62" stroke="#ff1f4f" stroke-width="1.2" opacity="0.85"/></svg>',
        '<svg viewBox="0 0 360 240" aria-hidden="true"><circle cx="178" cy="118" r="16" fill="#f3109d"/><circle cx="178" cy="118" r="34" fill="none" stroke="#ff5cc0" stroke-width="1.2" opacity="0.7"/><path d="M178 118L64 58M178 118L292 46M178 118L86 196M178 118L286 188M178 118L176 36" stroke="#f3109d" stroke-width="1.2"/><circle cx="64" cy="58" r="6" fill="none" stroke="#ff5cc0" stroke-width="1.5"/><circle cx="292" cy="46" r="7" fill="#ff1f4f"/><circle cx="86" cy="196" r="5" fill="#ff5cc0"/><circle cx="286" cy="188" r="6" fill="none" stroke="#ff5cc0" stroke-width="1.5"/><circle cx="176" cy="36" r="4" fill="#ff5cc0"/><path d="M64 58c30 40 20 70 0 96" fill="none" stroke="#ff1f4f" stroke-width="1" opacity="0.7"/><path d="M292 46c-18 48-8 78 6 110" fill="none" stroke="#ff5cc0" stroke-width="1" opacity="0.65"/></svg>',
        '<svg viewBox="0 0 360 240" aria-hidden="true"><path d="M48 196h268" stroke="#3a3850" stroke-width="1.2"/><rect x="72" y="128" width="28" height="68" rx="6" fill="#ff5cc0" opacity="0.45"/><rect x="116" y="96" width="28" height="100" rx="6" fill="#ff5cc0" opacity="0.7"/><rect x="160" y="72" width="28" height="124" rx="6" fill="#f3109d"/><rect x="204" y="108" width="28" height="88" rx="6" fill="#ff1f4f" opacity="0.85"/><rect x="248" y="54" width="28" height="142" rx="6" fill="#f3109d" opacity="0.55"/><path d="M70 150c46-62 78-18 112-48 28-24 52 8 96-46" fill="none" stroke="#fff" stroke-width="1.5" opacity="0.8"/><circle cx="278" cy="56" r="5" fill="#f3109d"/><path d="M48 48h36M48 48v18" stroke="#ff5cc0" stroke-width="1.2"/></svg>',
    ]
    html = []
    for icon, art, (title, text, href, label) in zip(icons, arts, cards):
        html.append(
            f'<article class="service-panel"><div class="panel-copy"><div class="service-icon">{icon}</div><h3>{esc(title)}</h3><p>{esc(text)}</p><p><a class="text-link" href="{href}">{esc(label)}</a></p></div><div class="panel-art">{art}</div></article>'
        )
    return '<div class="service-panels">' + "".join(html) + "</div>"


def quotes_block():
    quotes = [
        ("Outstanding speculation on the future of work.", "Hung Lee, Recruiting Brainfood"),
        ("Their thinking is consistently a few years ahead of the vast majority of analysts and consultants in our space.", "David Green, People Analytics leader"),
        ("A provocational and thoughtful piece of future-projecting.", "Perry Timms"),
    ]
    html = []
    for index, (text, name) in enumerate(quotes):
        extra = ""
        if name.startswith("Perry"):
            extra = confirm("the published quote is longer; use the exact excerpt Matteo prefers")
        kind = "pullquote" if index == 0 else "quote quote-support-item"
        html.append(
            f'<figure class="{kind}"><blockquote><p>{esc(text)}</p></blockquote><figcaption>{esc(name)}</figcaption>{extra}</figure>'
        )
    return (
        html[0]
        + '<div class="quote-support">'
        + "".join(html[1:])
        + "</div>"
        + confirm("permission to reuse each name on the site")
    )


def people_cards():
    return """<div class="grid two">
    <article class="card person">
      <img class="person-photo" src="/assets/portraits/matteo.jpg" alt="Matteo Cellini" width="720" height="900">
      <h3>Matteo Cellini</h3>
      <p>Writer and operator based in Rome. Writes about AI-native work, agents, careers and skills.</p>
      <p><a href="/about/">About Matteo</a></p>
    </article>
    <article class="card person">
      <img class="person-photo" src="/assets/portraits/andy.jpg" alt="Andy Spence" width="840" height="840">
      <h3>Andy Spence</h3>
      <p>Workforce futurist, keynote speaker, 20+ years helping organisations change how they work.</p>
      <p><a href="/about/">About Andy</a></p>
    </article>
  </div>
  <p>Both Matteo and Andy give talks and run workshops. <a href="/services/speaking/">Speaking</a> and <a href="/services/workshops/">workshops</a></p>"""


def home():
    shown = POSTS[:4]
    feature = essay_visual(shown[0], feature=True)
    rail = "".join(essay_visual(post) for post in shown[1:])
    body = f"""<section class="hero band-dark">
  <div class="wrap">
    <div class="rule" aria-hidden="true"></div>
    <h1>The future of work, minus the press release.</h1>
    <p class="lede">Work3 is a weekly newsletter and research project by Matteo Cellini and Andy Spence. We follow what AI agents, platforms and new ownership models do to jobs, companies and careers, and we skip the part where everything is "transformative."</p>
    <div class="signup-row">
      <div>
        {subscribe_form("Free. One email a week. Unsubscribe whenever you like.", "home-hero")}
        <p class="button-row"><a class="button secondary" href="/services/">Work with us</a></p>
      </div>
      {issue_mock()}
    </div>
  </div>
</section>
{questions()}
<section class="section">
  <div class="wrap">
    <h2>Latest essays</h2>
    <div class="essay-editorial"><div class="essay-feature-wrap">{feature}</div><div class="essay-rail">{rail}</div></div>
    <p><a href="/articles/">All essays</a></p>
  </div>
</section>
<section class="section band-dark chapter">
  <div class="wrap">
    <h2>If you only read a few</h2>
    <p>These are standout essays, including the pieces readers keep returning to.</p>
    {start_here()}
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Four ways to use us</h2>
    {service_cards()}
    <p><a href="/contact/">Not sure which fits? Tell us what you're trying to achieve.</a></p>
    <p>Brands that want to be part of the conversation: see <a href="/partners/">Partnerships</a>.</p>
  </div>
</section>
<section class="section band-dark chapter">
  <div class="wrap">
    <h2>What readers say</h2>
    {quotes_block()}
  </div>
</section>
<section class="section surface">
  <div class="wrap">
    <h2>Who is behind this</h2>
    {people_cards()}
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>One email a week. Mostly arguments.</h2>
    <div class="signup-row">
      <div>
        {subscribe_form(form_id="home-end")}
        <p><a href="/newsletter/#plans">See paid plans</a></p>
      </div>
      {issue_mock()}
    </div>
  </div>
</section>"""
    org = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "Work3",
        "url": SITE + "/",
        "email": "hello@work3.ai",
        "logo": SITE + "/assets/work3-logo.png",
        "description": "Weekly essays by Matteo Cellini and Andy Spence on how AI, agents and platforms change jobs, companies and careers. 29,873 readers.",
        "sameAs": ["https://wrk3.substack.com"],
    }
    return page(
        "Work3: the future of work, without the hype",
        "Weekly essays by Matteo Cellini and Andy Spence on how AI, agents and platforms change jobs, companies and careers. 29,873 readers.",
        "",
        "home",
        body,
        og_name="home",
        json_ld=org,
        page_id="home",
    )


def services():
    body = f"""<section class="hero band-dark">
  <div class="wrap">
    <div class="rule" aria-hidden="true"></div>
    <h1>Work with Work3</h1>
    <p class="lede">Four ways to put our thinking to work. They draw on the same ideas and ask for different amounts of your calendar.</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    {service_cards()}
  </div>
</section>
<section class="section band-dark chapter">
  <div class="wrap narrow">
    <h2>Not sure which fits?</h2>
    <p>A keynote and a workshop use the same material. The difference is how much your people have to do. Tell us what you want to achieve and we will suggest a route.</p>
    <p><a class="button" href="/contact/?topic=other">Start a conversation</a></p>
  </div>
</section>
<section class="section">
  <div class="wrap narrow">
    <h2>Looking to sponsor or co-create content?</h2>
    <p>That is a different conversation, with editorial rules. See Partnerships.</p>
    <p><a class="button secondary" href="/partners/">Partnerships</a></p>
  </div>
</section>"""
    return page(
        "Services: speaking, workshops, advisory, research | Work3",
        "Keynotes, workshops, advisory and custom research on AI-native work from Matteo Cellini and Andy Spence. Tell us the problem, we suggest a route.",
        "services",
        "services",
        body,
    )


COSMICO_ID = "x07Xb1z1BW8"
COSMICO_URL = "https://www.youtube.com/watch?v=x07Xb1z1BW8"
COSMICO_CHANNEL = "https://www.youtube.com/@cosmico.italia"
COSMICO_POSTER = "/assets/video/cosmico-lavoro-in-corso.jpg"
COSMICO_THUMB = "https://i.ytimg.com/vi/x07Xb1z1BW8/maxresdefault.jpg"
COSMICO_DATE = "2026-05-29"

ANDY_CHANNEL = "https://www.youtube.com/@andyspencefutureofwork"
SPEAKER_REEL_ID = "a5PoJ1Hbc2o"
SPEAKER_REEL_TITLE = "Andy Spence | Future of Work Keynote Speaker | Next Learning 2025"
SPEAKER_REEL_URL = "https://www.youtube.com/watch?v=a5PoJ1Hbc2o"
EIGHTFOLD_ID = "5NMTIYCQ55M"
EIGHTFOLD_TITLE = "Keynote: Rewriting the rules of work: Mega trends shaping the future of HR"
EIGHTFOLD_URL = "https://www.youtube.com/watch?v=5NMTIYCQ55M"
RESKILLING_ID = "oMHWoD5OOYU"
RESKILLING_TITLE = "Reskilling for the Age of AI"
RESKILLING_URL = "https://www.youtube.com/watch?v=oMHWoD5OOYU"
WORK_MATTERS_ID = "pcKObZS0jAE"
WORK_MATTERS_TITLE = "AI Adoption Is Not the Goal. Work Redesign Is. | Andy Spence"
WORK_MATTERS_URL = "https://www.youtube.com/watch?v=pcKObZS0jAE"


def youtube_ld(video_id, name, description, url, upload_date=None):
    data = {
        "@type": "VideoObject",
        "name": name,
        "description": description,
        "thumbnailUrl": f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
        "embedUrl": f"https://www.youtube-nocookie.com/embed/{video_id}",
        "contentUrl": url,
    }
    if upload_date:
        data["uploadDate"] = upload_date
    return data


def speaking_videos():
    entries = [
        (SPEAKER_REEL_ID, SPEAKER_REEL_TITLE, SPEAKER_REEL_URL, "Speaker reel, 1:07. Next Learning 2025."),
        (EIGHTFOLD_ID, EIGHTFOLD_TITLE, EIGHTFOLD_URL, "Eightfold keynote, 28:05."),
        (RESKILLING_ID, RESKILLING_TITLE, RESKILLING_URL, "The Rethinking Work Show, 48:21."),
        (WORK_MATTERS_ID, WORK_MATTERS_TITLE, WORK_MATTERS_URL, "The Work Matters Podcast, 36:15."),
    ]
    html = []
    for video_id, title, url, meta in entries:
        html.append(
            f'<article class="video-entry"><h3>{esc(title)}</h3>'
            f'<p class="essay-meta">{esc(meta)}</p>'
            f'{video_button(video_id, title)}'
            f'<p><a href="{esc(url)}">Watch on YouTube</a></p></article>'
        )
    return '<div class="video-grid">' + "".join(html) + "</div>"


def cosmico_button():
    return video_button(
        COSMICO_ID,
        "Siamo OSSESSIONATI dal lavoro, Italian interview with Matteo Cellini on Cosmico",
        poster=COSMICO_POSTER,
    )


def cosmico_video_ld():
    return {
        "@type": "VideoObject",
        "name": "Siamo OSSESSIONATI dal lavoro",
        "description": (
            "Italian-language interview with Matteo Cellini on Cosmico's series Lavoro in corso, "
            "hosted by Paolo Gervasi. They discuss how AI changes delegation, opening company "
            "processes to freelancers, the Work3 newsletter, and Matteo's experience at Alkemy."
        ),
        "thumbnailUrl": COSMICO_THUMB,
        "embedUrl": f"https://www.youtube-nocookie.com/embed/{COSMICO_ID}",
        "contentUrl": COSMICO_URL,
        "uploadDate": COSMICO_DATE,
        "inLanguage": "it",
    }


def speaking():
    andy_talks = [
        ("Rewriting the Rules of Work (signature keynote)", "The assumptions behind how we hire, manage and organise work are coming undone. Drawing on the global mega trends, the talk connects technology, demographics and changing employment models and shows which assumptions to challenge and which decisions cannot wait."),
        ("Work After Jobs", "For a century the job has been the building block of organisations and careers. AI is challenging that. What happens when work is organised around tasks, skills and outcomes instead, and who benefits?"),
        ("The Agentic Organisation", "AI agents can coordinate and carry out work, not only assist. What does that mean for teams, managers and accountability, and who controls the systems through which work gets done?"),
        ("A Day in the Working Life 2035", "A story-led keynote that makes the future tangible, then brings the audience back to Monday morning."),
        ("The New Talent Equation", "Your organisation may already have the skills it needs, hidden behind job titles and structures. How can leaders find them, develop people and move talent toward changing priorities?"),
    ]
    talk_html = []
    for title, text in andy_talks:
        talk_html.append(f"<h3>{esc(title)}</h3><p>{esc(text)}</p>")
    stages = "Cultivate Talent Summit by Eightfold (London), Corporate Research Forum (Lisbon), Next Learning (Den Bosch), Global Leaders Summit (Istanbul), Global HR Summit (Istanbul), TALiNT Partners (London), Future.Works (Lisbon), Hartmanns Academy (Denmark), NHS, Zoho, UNLEASH, Blockchain Live, TechHR Singapore, large HR conferences in Shanghai and Beijing"
    body = f"""<section class="hero band-dark">
  <div class="wrap">
    <div class="rule" aria-hidden="true"></div>
    <h1>Keynotes on the future of work, without the hype</h1>
    <p class="lede">Most organisations do not have a future of work strategy. They have a collection of assumptions that no longer hold. Our talks help leaders see which ones, and what to do before the next planning cycle.</p>
    <p><a class="button" href="/contact/?topic=speaking">Discuss your event</a></p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Two speakers, one argument</h2>
    <p>Work3 talks are given by Andy Spence and Matteo Cellini, separately or together. Tell us your audience and we suggest who fits.</p>
    <div class="grid two">
      <article class="card">
        <h3>Andy Spence</h3>
        {portrait("/assets/portraits/andy.jpg", "Andy Spence")}
        <p>Andy combines a master's in Cognitive Science and Artificial Intelligence with more than 20 years of helping organisations change how they work. He has 13 years of speaking experience across more than 20 countries. Expect a clear point of view, global data, real transformation stories and a dash of humour.</p>
        {video_button(SPEAKER_REEL_ID, SPEAKER_REEL_TITLE)}
        <p class="essay-meta">Speaker reel, 1:07. <a href="{esc(SPEAKER_REEL_URL)}">Watch on YouTube</a>. More talks are below.</p>
        <p><a href="{esc(ANDY_CHANNEL)}">Andy Spence on YouTube</a></p>
      </article>
      <article class="card">
        <h3>Matteo Cellini</h3>
        {portrait("/assets/portraits/matteo.jpg", "Matteo Cellini")}
        <p>Matteo Cellini is the founder of Work3, the weekly newsletter on the future of work he writes with Andy Spence. Based in Rome, he has spent his career in digital marketing, at Yahoo!, Expedia Group, the startup DayBreakHotels and the consultancy Alkemy. He has taught at Luiss Business School and is writing the book Knowledge Capital.</p>
        {confirm("Alkemy title, and whether to name Alkemy. The CVs list the role as 2020 to present, with different titles: Director, AI and Growth Marketing; Director, Digital Marketing; Director, Growth Marketing. A May 2026 podcast description says Chief Marketing Officer.")}
        {confirm("Whether Luiss Business School teaching is current. Two CVs say 2023 to present, one says 2023 to 2025, and one does not list it. A Luiss email of 22 December 2025 still addressed him as Prof. Cellini for the Executive Programme in Managing Artificial Intelligence.")}
        {cosmico_button()}
        <p class="essay-meta">Cosmico, <a href="{esc(COSMICO_CHANNEL)}">Lavoro in corso</a>. In Italian. <time datetime="{COSMICO_DATE}">29 May 2026</time>. <a href="/video/#cosmico">About this interview</a>.</p>
        <p>Languages: Italian, native or bilingual; English, full professional proficiency; French, limited working proficiency.</p>
        <p><a href="https://www.linkedin.com/in/matteocellini">LinkedIn</a></p>
        <p><a href="/about/">More about Matteo</a></p>
      </article>
    </div>
  </div>
</section>
<section class="section band-dark chapter">
  <div class="wrap narrow">
    <h2>The question behind the talks</h2>
    <p>Many leaders ask "How do we implement AI?" There is a bigger question: "What kind of organisation do we want to become?" The talks start there.</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Talks, all adapted to your audience</h2>
    <h3>Talks by Andy Spence</h3>
    {''.join(talk_html)}
    <p>Every talk is tailored, and the best ones leave a room arguing productively over lunch.</p>
    <h3>Talks by Matteo Cellini</h3>
    <h3>Human + AI: Come farli funzionare insieme per sbloccare nuovi scenari ed opportunità nel futuro del lavoro</h3>
    <p>From hype to practice: trends, non-linear careers, and exponential and decentralised organisations. We Make Future 2024, BolognaFiere, 15 June 2024. <a href="https://www.wemakefuture.it/2024/relatori/">Speaker list</a>.</p>
    {tbd("Talk titles and descriptions beyond We Make Future 2024. His current talk topics are not in the dossier. UrbeTalks 2022 is left off: the slot was inferred, not confirmed.")}
    <h2>Watch Andy on stage and in conversation</h2>
    {speaking_videos()}
    <h2>Podcasts and interviews</h2>
    <ul>
      <li><a href="https://open.spotify.com/episode/2vx2vTMhXadsj0sGYbYrMu">Human Cloud, Ep. 82: Matteo Cellini, CMO and Founder of Work 3</a>, 6 February 2023.</li>
      <li><a href="{esc(COSMICO_URL)}">Cosmico, Lavoro in corso: Siamo OSSESSIONATI dal lavoro</a>. Italian interview with Paolo Gervasi, 29 May 2026.</li>
      <li><a href="{esc(RESKILLING_URL)}">The Rethinking Work Show: Reskilling for the Age of AI</a>.</li>
      <li><a href="{esc(WORK_MATTERS_URL)}">The Work Matters Podcast: AI Adoption Is Not the Goal. Work Redesign Is.</a>.</li>
    </ul>
    {confirm("The Human Cloud episode title says CMO, and the Cosmico description says Chief Marketing Officer di Alkemy. Those titles are not confirmed. See the Alkemy title note above.")}
  </div>
</section>
<section class="section surface">
  <div class="wrap">
    <h2>Formats</h2>
    {bullets(["Conference keynotes (20 to 45 minutes)", "Executive briefings", "Leadership offsites", "Fireside chats and panels", "Keynote plus workshop, to turn ideas into action"])}
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Selected stages</h2>
    <p>{esc(stages)}</p>
    {confirm("list is copied from the published speaker page")}
    {tbd("image files and permission. Photo strip named in the brief: Next Learning Den Bosch April 2025, RST Forum Shanghai, Global HR Summit Istanbul June 2024. No image files are included.")}
  </div>
</section>
<section class="section surface">
  <div class="wrap">
    <h2>What organisers say</h2>
    <div class="quote-grid">
      <figure class="card quote"><blockquote><p>Genuinely passionate, and highly professional.</p></blockquote><figcaption>Andy tailored his keynote thoughtfully to our audience, delivered it with calmness and humour, and even visited the venue a day early to prepare. Sam van der Schans, Conference Manager, Next Learning</figcaption></figure>
      <figure class="card quote"><blockquote><p>A unique ability to understand global trends and connect them to technology.</p></blockquote><figcaption>Our audience was captivated by his insight. Chris Laney, CareerSource Suncoast, State of Talent Conference</figcaption></figure>
      <figure class="card quote"><blockquote><p>Interesting, to the point, challenging for the traditional business mindset, and engaging.</p></blockquote><figcaption>Aggeliki Korre, Conference Producer, Digi HR Athens</figcaption></figure>
    </div>
    {confirm("all three are copied from the published speaker page")}
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Why it works</h2>
    {bullets([
        "Grounded in practice. 20+ years in workforce strategy and 30+ transformation programmes, with clients including the NHS, John Lewis Partnership, Novartis and Deloitte.",
        "Early on AI. An MSc in Cognitive Science and AI in the 1990s, and early published research on blockchain and work alongside Don Tapscott.",
        "Built to start arguments. The talks challenge common myths about AI and work and send audiences home with questions for their teams, not only slides.",
        "An audience behind it. The Work3 newsletter has 29,873 subscribers, and 43% of readers are in the US, followed by Europe and Asia.",
        "Affiliation: Andy is an Adjunct Senior Industry Fellow at RMIT University.",
    ])}
    {confirm("all claims copied from the published speaker page")}
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>Planning an event?</h2>
    <p>Send the date, city, audience size and theme, and tell us if you have Andy, Matteo or both in mind. We reply with ideas and availability.</p>
    <p><a class="button" href="/contact/?topic=speaking">Send an enquiry</a></p>
    <p>There is no booking calendar. The enquiry form is the only way in.</p>
    {tbd("PDF does not exist yet. Download the one-sheet (PDF) stays hidden as a file and is shown here as a placeholder.")}
  </div>
</section>"""
    video = {
        "@context": "https://schema.org",
        "@graph": [
            youtube_ld(SPEAKER_REEL_ID, SPEAKER_REEL_TITLE, "Speaker reel from Next Learning 2025.", SPEAKER_REEL_URL, "2026-11-18"),
            youtube_ld(EIGHTFOLD_ID, EIGHTFOLD_TITLE, EIGHTFOLD_TITLE, EIGHTFOLD_URL, "2025-08-05"),
            youtube_ld(RESKILLING_ID, RESKILLING_TITLE, RESKILLING_TITLE, RESKILLING_URL, "2025-07-09"),
            youtube_ld(WORK_MATTERS_ID, WORK_MATTERS_TITLE, WORK_MATTERS_TITLE, WORK_MATTERS_URL, "2026-06-22"),
            cosmico_video_ld(),
        ],
    }
    return page(
        "Future of work keynote speakers | Work3",
        "Keynotes on AI, talent and organisational design without the hype, from Andy Spence and Matteo Cellini. Ask Work3 about a talk for your event.",
        "services/speaking",
        "speaking",
        body,
        json_ld=video,
    )


def workshops():
    steps = [
        "The future of work, minus the myths. What five technology cycles over 250 years teach us about what happens next.",
        "Five global mega trends, each with signals, analysis and big questions: The Global Talent Reset (from build, buy and borrow to bundle, bots and barter). The Unbundling of Work (from jobs to tasks, from employees to ecosystems). The Human-AI Partnership (rewriting roles in an augmented workplace). The Rise of Self-Organised Teams (the drive for autonomy, flexibility and equity). The New Social Contract for Work (public policy responses to labour market change).",
        "Table discussions. Each table takes one trend, with a one-page worksheet and scenario cards, dystopian and utopian, to test the impact on its industry, organisation and HR.",
        "Feedback to the room. A few tables share what they found and the room draws it together.",
        "Live poll and next steps. Which trend will hit your organisation hardest in the next 5 to 10 years? We vote live, then show how to keep going.",
    ]
    body = f"""<section class="hero band-dark">
  <div class="wrap">
    <div class="rule" aria-hidden="true"></div>
    <h1>Give your team a shared language for work after jobs</h1>
    <p class="lede">Most organisations do not lack information about the future of work. They lack a way to decide which changes matter and what to do about them. Our workshops combine global research, real examples and structured table discussion, so people leave with shared vocabulary and clear priorities.</p>
    <p><a class="button" href="/contact/?topic=workshop">Request a proposal</a></p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Evolve or Endure? Designing a future-fit organisation</h2>
    <p class="narrow">A fast, participative session built around five global mega trends. Teams see how each trend already shows up across industries, then work out what it means for their own industry, organisation and HR function.</p>
    <ul class="proof">
      <li><p class="proof-value">60–90</p><p class="proof-label">minutes</p></li>
      <li><p class="proof-value">8–200</p><p class="proof-label">participants at tables of about ten</p></li>
      <li><p class="proof-value">In person</p><p class="proof-label">or virtual</p></li>
    </ul>
  </div>
</section>
<section class="section band-dark chapter">
  <div class="wrap">
    <h2>How the session runs</h2>
    <ol class="steps">{''.join(f'<li>{esc(step)}</li>' for step in steps)}</ol>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>What your people take away</h2>
    {bullets([
        "A clearer view of what is changing and what is overhyped",
        "A simple way to test workforce and organisational strategy",
        "Practical examples from Buurtzorg, Haier, GitLab and others",
        "A shared language across functions",
        'A copy of the Work3 PDF report "Nine Global Mega Trends Shaping the Future of Work"',
    ])}
  </div>
</section>
<section class="section surface">
  <div class="wrap">
    <h2>AI-native work</h2>
    <p>For teams moving from scattered AI experiments to a clear model of agents, skills, workflows and organisational change.</p>
    <h3>Modules</h3>
    {bullets([
        "Foundations (what is changing, what is overhyped, which assumptions no longer hold).",
        "Workflow redesign (map real work, find the delegation points, separate automation theatre from durable leverage).",
        "Skills, memory and agents (the new capability stack of judgment, context, orchestration and reusable agent skills).",
    ])}
  </div>
</section>
<section class="section">
  <div class="wrap grid two">
    <div>
      <h2>Formats</h2>
      {bullets([
          "60 to 90 minute keynote with built-in table discussion",
          "90 minute executive briefing",
          "Half-day team workshop",
          "Full-day strategy sprint",
          "Custom series for HR, product, leadership or transformation teams",
      ])}
    </div>
    <div>
      <h2>Who it is for</h2>
      {bullets([
          "Executive and leadership teams.",
          "HR and people leaders.",
          "Strategy and transformation teams.",
          "Technology and innovation leaders.",
          "Conferences, member forums and cross-functional groups dealing with change.",
      ])}
    </div>
  </div>
</section>
<section class="section surface">
  <div class="wrap">
    <h2>Where we have run them</h2>
    <p>Workshops for European pharma companies and executive masterclasses in Singapore. Recent events include Rethink Work with Corporate Research Forum in Lisbon and the Future of Talent Summit in London with TALiNT Partners.</p>
    {confirm("copied from the published Work with Work3 page; no client names beyond those")}
    <p>Facilitators: Andy Spence and Matteo Cellini. Workshops are run by Andy, by Matteo, or by both together.</p>
    <p>Andy: workforce futurist with 20+ years helping organisations change how they work, and the author of the "Evolve or Endure?" workshop.</p>
    {confirm("from the published speaker page")}
    <p>Matteo: co-writer of Work3, on AI-native work, agents, careers and skills.</p>
    {tbd("Matteo's workshop bio, the sessions he runs, and languages")}
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>Tell us what you are working on</h2>
    <p>Every session is tailored to your people and priorities. Send a short brief and we will return a proposal within two working days.</p>
    <p><a class="button" href="/contact/?topic=workshop">Request a proposal</a></p>
  </div>
</section>"""
    return page(
        "Future of work workshops for teams | Work3",
        "Interactive workshops on AI, skills and organisational change. 60 minutes to a full day, 8 to 200 people, in person or online. Proposal in two days.",
        "services/workshops",
        "workshops",
        body,
    )


def advisory():
    body = f"""<section class="hero band-dark">
  <div class="wrap">
    <div class="rule" aria-hidden="true"></div>
    <h1>Strategy for AI-native work</h1>
    <p class="lede">Work3 helps organisations work out how AI agents, workflows, skills and organisational memory change their market, operating model and talent strategy. We are paid to say what the vendor decks leave out.</p>
    <p><a class="button" href="/contact/?topic=advisory">Bring us a question</a></p>
  </div>
</section>
<section class="section">
  <div class="wrap grid two">
    <div>
      <h2>Best for</h2>
      {bullets([
          "Founders building work, talent, HR, education or productivity products",
          "Leadership teams rethinking the operating model around AI",
          "People, talent and transformation teams planning AI adoption beyond a tool rollout",
          "Investors and strategists mapping the future-of-work market",
      ])}
    </div>
    <div>
      <h2>What an engagement can include</h2>
      {bullets([
          "AI-native work strategy and opportunity mapping",
          "Agentic organisation design",
          "Market and category narrative and positioning",
          "Workflow, skill and organisational-memory audits",
          "Research briefings and executive memos",
      ])}
    </div>
  </div>
</section>
<section class="section surface">
  <div class="wrap">
    <h2>From question to next move</h2>
    <ol class="steps">
      <li>A 30-minute call to define the question. {tbd("confirm length")}</li>
      <li>A written scope with deliverables and timing. {tbd("typical timing")}</li>
      <li>The work, with a short readout for your team. {tbd("Matteo and Andy to confirm the process and the engagement sizes. Pricing: on request until they decide.")}</li>
    </ol>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Who you work with</h2>
    <p>Matteo Cellini and Andy Spence. <a href="/about/">About Matteo and Andy</a>.</p>
    {tbd("Which of the two leads which kind of engagement")}
    {tbd("Matteo and Andy to name any advisory engagements that can be shown publicly. No placeholder logos are used. The selected-work heading stays off the page until there is something to show.")}
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>Bring a concrete question</h2>
    <p>A market, a product or a transformation problem is enough. We will help turn the shift into a sharper map and a practical next move.</p>
    <p><a class="button" href="/contact/?topic=advisory">Send the question</a></p>
  </div>
</section>"""
    return page(
        "AI-native work strategy and advisory | Work3",
        "Strategy advice on agents, workflows, skills and organisational memory for leadership, HR and product teams. Work with Matteo Cellini and Andy Spence.",
        "services/advisory",
        "advisory",
        body,
    )


def research():
    body = f"""<section class="hero band-dark">
  <div class="wrap">
    <div class="rule" aria-hidden="true"></div>
    <h1>Research you can put in front of a board</h1>
    <p class="lede">Generic trend reports are easy to find. If your question is specific (a sector, a workforce, a decision), Work3 can research it and write it up in plain language, with the charts to prove it.</p>
    <p><a class="button" href="/contact/?topic=research">Describe your question</a></p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>What we can do</h2>
    <ul>
      <li>Original research and reports on a question you choose. {tbd("typical formats: survey, desk research, interviews, benchmarks")}</li>
      <li>Briefings and executive summaries for leadership teams</li>
      <li>Charts and data stories in the style of the Work3 "7 Charts" series</li>
      <li>Optional launch: webinar, roundtable or co-published essay. {tbd("confirm which of these are available outside a partnership")}</li>
    </ul>
  </div>
</section>
<section class="section surface">
  <div class="wrap">
    <h2>What it looks like</h2>
    <p>Our own flagship report, "Nine Global Mega Trends Shaping the Future of Work", runs to 30+ pages with 65 further resources and a Q&amp;A worksheet. Custom work can follow the same shape, scaled to your question.</p>
    {confirm("figures are from the published Community page")}
    {tbd("Matteo to choose a public sample, for example an extract of the mega trends report. Download a sample report is not linked.")}
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>How it works</h2>
    {tbd("confirm the steps")}
    <ol class="steps">
      <li>Define the question.</li>
      <li>Agree method and timeline.</li>
      <li>Deliver the report and a readout.</li>
      <li>Publish, if the client wants it published.</li>
    </ol>
    {tbd("Timeline is not set. Price: on request.")}
    <h2>Editorial independence</h2>
    <p>We write what the evidence says. If you commission research, you can shape the question and not the conclusion.</p>
    {confirm("rule must match the partnership editorial principles")}
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>What do you need to know?</h2>
    <p>Tell us the question, and anything that sets the scope: audience, deadline, format. We reply with an approach and a quote.</p>
    <p>Custom research is priced on request.</p>
    <p><a class="button" href="/contact/?topic=research">Send the brief</a></p>
  </div>
</section>"""
    return page(
        "Custom future of work research | Work3",
        "Original research and reports on work, AI and talent, written for your organisation by the team behind the Work3 newsletter and mega trends reports.",
        "services/research",
        "research",
        body,
    )


def partners():
    articles = [
        ("LinkedIn", "Learning AI Feels Like a Second Job", "https://wrk3.substack.com/p/learning-ai-feels-like-a-second-job"),
        ("LinkedIn", "Skilling Me Softly: How to Manage Your Career When Job Titles Become Meaningless", "https://wrk3.substack.com/p/skilling-me-softly-how-to-manage"),
        ("Glean", "The Enterprise Graph: The Missing Layer in Your AI Stack", "https://wrk3.substack.com/p/the-enterprise-graph-the-missing"),
        ("Eightfold", "Eight Big Shifts Redefining Work Today", "https://wrk3.substack.com/p/eight-big-shifts-redefining-work"),
        ("Eightfold", "Rebuilding the People Function", "https://wrk3.substack.com/p/rebuilding-the-people-function"),
        ("ServiceNow", "Seven Tips for Using Technology to Make Work Better", "https://workforcefuturist.substack.com/p/tips-for-making-work-better"),
        ("Visier", "Don't Be Just Another Person With Data", "https://workforcefuturist.substack.com/p/making-better-organisational-decisions"),
    ]
    items = "".join(
        f'<li>{esc(partner)}: <a href="{esc(url)}">{esc(title)}</a></li>'
        for partner, title, url in articles
    )
    body = f"""<section class="hero band-dark">
  <div class="wrap">
    <div class="rule" aria-hidden="true"></div>
    <h1>Partner with Work3</h1>
    <p class="lede">We work with a small number of organisations each year. A partnership is a few months of shared work on ideas that matter to our readers. If you want a banner, we are the wrong place.</p>
    <p class="button-row"><a class="button" href="/contact/?topic=partnership">Start a conversation</a> <a class="button secondary" href="#partner-kit">Partner kit</a></p>
    {tbd("no media kit PDF exists. Download the media kit stays off the page as a file. It is not linked.")}
  </div>
</section>
<section class="section" id="partner-kit">
  <div class="wrap">
    <h2>Partner kit</h2>
    <p>Use this page as the working kit: audience, formats, editorial rules, and past partnership articles. A PDF media kit is not published yet.</p>
    <h2>Who is on the other end</h2>
    <p>29,873 subscribers worldwide. 43% of readers are in the US, followed by Europe and Asia. HR leaders, organisational designers, strategists, founders and technology decision-makers. (Figures from the Work3 media deck, Nov 2026.)</p>
    <ul class="proof">
      <li><p class="proof-value">29,873</p><p class="proof-label">subscribers</p></li>
      <li><p class="proof-value">24%</p><p class="proof-label">open rate (last 6 months)</p></li>
      <li><p class="proof-value">43%</p><p class="proof-label">of readers are in the US, followed by Europe and Asia</p></li>
    </ul>
  </div>
</section>
<section class="section surface">
  <div class="wrap">
    <h2>Themes we cover</h2>
    {bullets(["AI and the future of work.", "Talent and workforce strategy.", "Learning and skills.", "Employee experience.", "Organisational design.", "Workplace technology.", "New models of leadership and coordination."])}
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Built around your goals</h2>
    <p>Most partnerships combine several of these.</p>
    {bullets([
        "Co-created articles and editorial series, with your expertise shaped by our editorial voice",
        "Original research and reports",
        "Webinars and roundtable discussions",
        "Interviews with experts and organisational leaders",
        "Event participation",
        "Sponsored newsletter placements: four over 16 weeks, with prominent positioning, a clear link to a Work3 theme and a direct call to action. Spread over four months, your message builds instead of appearing once and vanishing.",
        "Distribution across Work3 and partner channels, including LinkedIn, X, Bluesky, Scoop.it and Flipboard",
    ])}
    <p>Partnerships are scoped individually. Tell us your goals and we will send a proposal.</p>
    <h2>Editorial principles</h2>
    <p>We assess every partnership for editorial relevance, credibility and value to readers. Sponsored placements are always clearly labelled. Partners never influence our independent editorial.</p>
  </div>
</section>
<section class="section surface">
  <div class="wrap">
    <h2>Articles from past partnerships</h2>
    <p>Past work includes Glean, Eightfold, ServiceNow, Visier and LinkedIn.</p>
    <ul>{items}</ul>
    {confirm("each partner is happy to be named on the new site; logos need permission, so names are text until confirmed")}
    <h2>How we start</h2>
    {tbd("confirm these steps")}
    <ol class="steps">
      <li>You send an enquiry about your goals.</li>
      <li>A written proposal with formats, dates and price.</li>
      <li>A calendar of placements and a launch date.</li>
    </ol>
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>Tell us about your goals</h2>
    <p><a class="button" href="/contact/?topic=partnership">Send enquiry</a></p>
    <p>The form opens with Sponsorship selected.</p>
  </div>
</section>"""
    return page(
        "Sponsor and partner with Work3 | 29,873 readers",
        "Co-created articles, research, events and clearly labelled sponsored placements in front of 29,873 readers. A few partners a year. Start a conversation.",
        "partners",
        "partners",
        body,
    )


def articles():
    cards = []
    for index, post in enumerate(POSTS):
        hidden = " hidden" if index >= 12 else ""
        card = essay_card(post, TOPIC_OF.get(post["slug"], ""))
        if hidden:
            card = card.replace("<article ", "<article hidden ", 1)
        cards.append(card)
    topic_options = "".join(
        f'<option value="{esc(name)}">{esc(name)}</option>' for name in TOPICS["topics"]
    )
    topic_filter = ""
    topic_hubs = ""
    if TOPIC_OF:
        topic_filter = f"""<label>Topic
        <select id="filter-topic">
          <option value="all">All topics</option>
          {topic_options}
        </select>
      </label>"""
        hub_links = "".join(
            f'<a href="/articles/?topic={quote(name)}">{esc(name)}</a>' for name in TOPICS["topics"]
        )
        topic_hubs = f'<nav class="topic-hubs" aria-label="Essay topics">{hub_links}</nav>'
    snapshot = ESSAYS.get("fetched_at") or "15 Dec 2026"
    try:
        snapshot_label = fmt_date(snapshot)
    except Exception:
        snapshot_label = snapshot
    untitled = [strip_emoji(post["title"]) for post in POSTS if not post.get("authors")]
    byline_note = ""
    if len(untitled) == 1:
        byline_note = f" {untitled[0]} has an empty byline, so no author is shown."
    elif untitled:
        byline_note = f" {', '.join(untitled[:-1])} and {untitled[-1]} have empty bylines, so no author is shown."
    browse = (
        "Browse by topic, author or access, or start with the most read."
        if TOPIC_OF
        else "Filter by author or access, or start with the most read."
    )
    body = f"""<section class="section">
  <div class="wrap">
    <h1>Essays</h1>
    <p class="narrow">Weekly essays, written to be argued with. {browse}</p>
    {confirm("topic names come from the May 2026 relaunch post; the slug map is an editorial proposal from titles and subtitles and still needs Matteo's approval")}
    {tbd("Reading time is not shown: the archive gives a word count, not a reading time.")}
    {tbd("Posts before 2025, including the Workforce Futurist archive, are not imported.")}
    {topic_hubs}
    <p class="source-note">Essay list is a snapshot from the Work3 Substack archive on {esc(snapshot_label)}.{esc(byline_note)}</p>
    <div class="filters">
      {topic_filter}
      <label>Author
        <select id="filter-author">
          <option value="all">All authors</option>
          <option value="matteo">Matteo</option>
          <option value="andy">Andy</option>
          <option value="guest">Guest</option>
        </select>
      </label>
      <label>Access
        <select id="filter-access">
          <option value="all">All access</option>
          <option value="free">Free</option>
          <option value="subscribers">Subscribers</option>
          <option value="paid">Paid</option>
        </select>
      </label>
    </div>
    <h2>Start here</h2>
    {start_here()}
    <div class="essay-list" id="essay-list">{''.join(cards)}</div>
    <p id="essay-empty" hidden>Nothing here yet. Try another filter.</p>
    <p><button type="button" class="button secondary" id="essay-more">Load more</button></p>
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>Get the next one in your inbox</h2>
    {subscribe_form(form_id="articles-end")}
  </div>
</section>"""
    return page(
        "Essays on the future of work | Work3",
        "Work3's essays on AI, jobs, skills, ownership and careers, by Matteo Cellini and Andy Spence. Filter by topic or author, or start with the most read.",
        "articles",
        "articles",
        body,
    )


def video():
    body = f"""<section class="section">
  <div class="wrap">
    <h1>Video</h1>
    <p>Talks, interviews and longer conversations from Andy Spence and Matteo Cellini.</p>
    {tbd("Walt reported a video of that name planned for Wed 16 Dec. Matteo to confirm title, URL and publish time. No player is embedded.")}
    <h2>Talks on video</h2>
    {speaking_videos()}
    <p><a href="{esc(ANDY_CHANNEL)}">Andy Spence on YouTube</a></p>
    <h2>Interviews</h2>
    <article class="video-entry" id="cosmico">
      <h3>Siamo OSSESSIONATI dal lavoro</h3>
      <p class="essay-meta"><a href="{esc(COSMICO_CHANNEL)}">Cosmico</a> · Lavoro in corso · in Italian · <time datetime="{COSMICO_DATE}">29 May 2026</time></p>
      <p>Paolo Gervasi, Head of Content at Cosmico, interviews Matteo Cellini. The conversation is in Italian. Every delegation has a cost, and AI makes the choice sharper: what to hand off, and what to keep doing. They also talk about mapping a company's processes and opening them to freelancers, the Work3 newsletter, and Matteo's years at Alkemy.</p>
      {cosmico_button()}
      <p><a href="{esc(COSMICO_URL)}">Watch on YouTube</a></p>
    </article>
    {tbd("Work3 YouTube channel URL. Subscribe on YouTube is not linked.")}
    <p>More soon. The newsletter is the fastest way to get them.</p>
    {tbd("Matteo to approve the line: More soon. The newsletter is the fastest way to get them.")}
    {subscribe_form(form_id="video-sub")}
  </div>
</section>"""
    video_ld = {
        "@context": "https://schema.org",
        "@graph": [
            youtube_ld(SPEAKER_REEL_ID, SPEAKER_REEL_TITLE, "Speaker reel from Next Learning 2025.", SPEAKER_REEL_URL, "2026-11-18"),
            youtube_ld(EIGHTFOLD_ID, EIGHTFOLD_TITLE, EIGHTFOLD_TITLE, EIGHTFOLD_URL, "2025-08-05"),
            youtube_ld(RESKILLING_ID, RESKILLING_TITLE, RESKILLING_TITLE, RESKILLING_URL, "2025-07-09"),
            youtube_ld(WORK_MATTERS_ID, WORK_MATTERS_TITLE, WORK_MATTERS_TITLE, WORK_MATTERS_URL, "2026-06-22"),
            cosmico_video_ld(),
        ],
    }
    return page(
        "Work3 video: future of work in short films",
        "Talks and interviews from Andy Spence and Matteo Cellini on AI, jobs and the future of work. Watch here or on YouTube.",
        "video",
        "video",
        body,
        json_ld=video_ld,
    )


def charts():
    body = f"""<section class="section">
  <div class="wrap">
    <h1>7 Charts</h1>
    <p>Seven charts, one argument each, and the source printed under every one. Nobody gets to say "studies show."</p>
    {tbd("tone check by Matteo")}
    <article class="card">
      <p class="essay-meta"><span class="badge badge-paid">Paid</span> <span class="essay-meta">For paid subscribers</span> Andy Spence, 1 Oct 2026</p>
      <h2><a href="https://wrk3.substack.com/p/the-world-of-work-in-7-charts">The World of Work in 7 Charts</a></h2>
      <p>On Substack, paid subscribers only. Public summary published on Substack: AI creates and destroys jobs at once, labour's share of output is at a record low, and the real question is who owns the value and who pays if the bet fails.</p>
      {confirm("wording from the post's public preview")}
    </article>
    {tbd("which charts are public. Four charts from the Nonlinear Advantage essay exist as images: jobs by age (NLSY), skills change, 100k independents (MBO), four capitals framework. They are not shown. Share-this-chart needs a public image, so there is no share button yet.")}
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>Get the next chart</h2>
    {subscribe_form(form_id="charts-end")}
  </div>
</section>"""
    return page(
        "7 Charts: the world of work in numbers | Work3",
        'The Work3 "7 Charts" series: seven charts that show where jobs, pay, skills and ownership are heading, with the argument behind each.',
        "charts",
        "charts",
        body,
    )


def talks():
    stages = [
        "Next Learning (Den Bosch, April 2025)",
        "Eightfold Cultivate (London, June 2025)",
        "Corporate Research Forum (Lisbon)",
        "Global HR Summit (Istanbul, June 2024)",
        "RST Forum (Shanghai)",
        "TALiNT Partners Future of Talent (London)",
    ]
    body = f"""<section class="section">
  <div class="wrap">
    <h1>Talks, podcasts and live sessions</h1>
    <p>Where we speak, where we are interviewed, and the live conversation we run for members.</p>
    {tbd("list of dated events. Nothing is confirmed, so no upcoming event is published.")}
    <h2>Past stages</h2>
    {bullets(stages)}
    {confirm("dates from published pages")}
    {tbd("Public links for these stages were not in the brief, so the names are text only.")}
    <h2>Talks on video</h2>
    {speaking_videos()}
    <h2>Podcasts</h2>
    {tbd("Matteo to confirm whether the Workforce Futurist podcast is still active and whether Work3 has its own. The speaker-page URL was not copied into the brief, so it is not linked.")}
    <p>Matteo has been a guest on:</p>
    <ul>
      <li><a href="https://open.spotify.com/episode/2vx2vTMhXadsj0sGYbYrMu">Human Cloud, Ep. 82</a>, 6 February 2023.</li>
    </ul>
    <p>Andy has appeared on:</p>
    <ul>
      <li><a href="{esc(RESKILLING_URL)}">The Rethinking Work Show: Reskilling for the Age of AI</a></li>
      <li><a href="{esc(WORK_MATTERS_URL)}">The Work Matters Podcast: AI Adoption Is Not the Goal. Work Redesign Is.</a></li>
    </ul>
    <h2>Interviews</h2>
    <article class="video-entry" id="cosmico">
      <h3>Siamo OSSESSIONATI dal lavoro</h3>
      <p class="essay-meta"><a href="{esc(COSMICO_CHANNEL)}">Cosmico</a> · Lavoro in corso · in Italian · <time datetime="{COSMICO_DATE}">29 May 2026</time></p>
      <p>Paolo Gervasi, Head of Content at Cosmico, interviews Matteo Cellini. They talk about delegation in the age of AI, opening company processes to freelancers, the Work3 newsletter, and Alkemy. <a href="/video/#cosmico">On the video page</a>.</p>
      {cosmico_button()}
      <p><a href="{esc(COSMICO_URL)}">Watch on YouTube</a></p>
    </article>
    <h2>Work3 Brains Trust</h2>
    <p>A live conversation for paid Work3 subscribers on the future of work. Recent topics: <a href="https://wrk3.substack.com/p/join-the-work3-brains-trust-what">What Comes After the Job?</a> and <a href="https://wrk3.substack.com/p/invitation-to-join-the-work3-brains">If AI Does the Work, Who Owns the Value?</a> (Brains Trust #7).</p>
    <p><a href="/newsletter/#plans">Join as a paid subscriber</a></p>
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>Want one of us at your event?</h2>
    <p><a class="button" href="/services/speaking/">Speaking</a></p>
  </div>
</section>"""
    talks_ld = {
        "@context": "https://schema.org",
        "@graph": [
            youtube_ld(SPEAKER_REEL_ID, SPEAKER_REEL_TITLE, "Speaker reel from Next Learning 2025.", SPEAKER_REEL_URL, "2026-11-18"),
            youtube_ld(EIGHTFOLD_ID, EIGHTFOLD_TITLE, EIGHTFOLD_TITLE, EIGHTFOLD_URL, "2025-08-05"),
            cosmico_video_ld(),
        ],
    }
    return page(
        "Talks, podcasts and live sessions | Work3",
        "Where to hear Matteo Cellini and Andy Spence: conference keynotes, podcasts, interviews and the monthly Work3 Brains Trust live conversation.",
        "talks",
        "talks",
        body,
        json_ld=talks_ld,
    )


def about():
    matteo_essays = [
        ("Managing AI Employees", "https://wrk3.substack.com/p/managing-ai-employees"),
        ("The Nonlinear Advantage and Systems Thinking", "https://wrk3.substack.com/p/the-nonlinear-advantage-and-system"),
        ("A Share of the Rent", "https://wrk3.substack.com/p/a-share-of-the-rent"),
        ("Excited, Reformed, Distrustful: How Italy, Spain and the UK Are Betting on AI", "https://wrk3.substack.com/p/excited-unprepared-distrustful-how"),
    ]
    andy_essays = [
        ("Five Myths About the Future of Work", "https://wrk3.substack.com/p/future-of-work-myths"),
        ("The Future of Leisure", "https://wrk3.substack.com/p/the-future-of-leisure"),
        ("The Punk Playbook: What 1976 Taught Us About Making a Living", "https://wrk3.substack.com/p/the-punk-playbook"),
        ("Brazil's New Weekend", "https://wrk3.substack.com/p/brazils-new-weekend"),
    ]

    def essay_links(rows):
        return "<ul>" + "".join(f'<li><a href="{esc(url)}">{esc(title)}</a></li>' for title, url in rows) + "</ul>"

    body = f"""<section class="section">
  <div class="wrap">
    <h1>Two writers and one stubborn question</h1>
    <p class="narrow">Work3 is a weekly newsletter and research project on work after jobs. It started in 2021, and in March 2025 the Workforce Futurist newsletter merged into it. We write for operators, founders, executives, people leaders, policy thinkers and workers who want a sharper map of the transition.</p>
    {confirm("Founding year is shown as 2021. The CVs say Work3 started in 2022. The Substack archive's first post is 30 June 2021, and a July 2023 LinkedIn article says it had been more than a year since launch.")}
  </div>
</section>
<section class="section surface">
  <div class="wrap grid two">
    <article>
      <h2>Matteo Cellini</h2>
      {portrait("/assets/portraits/matteo.jpg", "Matteo Cellini")}
      <p>Matteo Cellini is the founder of Work3, a weekly newsletter and research project on the future of work that he writes with Andy Spence. He started Work3 from Rome, where he is based.</p>
      <p>He has worked in digital marketing since 2007, starting as a social media analyst at Yahoo! in London. He then spent seven years at Expedia Group in Rome, first in SEO and social media and later as Director, Performance Marketing, with global responsibility for campaigns in 29+ markets and 12 languages. From 2017 to 2020 he was Chief Marketing and Operations Officer at the startup DayBreakHotels. Since 2020 he has been a marketing director at the consultancy Alkemy, where he led a team of 50+ marketers across 5 markets and designed AI tools for internal use.</p>
      <p>He has taught in Luiss Business School's Executive Programme in Managing Artificial Intelligence. He is writing the book Knowledge Capital.</p>
      {confirm("Alkemy title, and whether to name Alkemy. The CVs list the role as 2020 to present, with different titles: Director, AI and Growth Marketing; Director, Digital Marketing; Director, Growth Marketing. A May 2026 podcast description says Chief Marketing Officer.")}
      {confirm("Whether Luiss Business School teaching is current. Two CVs say 2023 to present, one says 2023 to 2025, and one does not list it. A Luiss email of 22 December 2025 still addressed him as Prof. Cellini for the Executive Programme in Managing Artificial Intelligence.")}
      {confirm("Talent Management, Harvard University, 2022, appears only in the April 2026 CV. It is not in the May 2026 CV, so it is not stated here as a credential.")}
      <h3>Career</h3>
      <ul>
        <li>2007 to 2008. Social Media Analyst, Yahoo!, London.</li>
        <li>2009 to 2013. Head of SEO and Social Media Marketing, Expedia Group, Rome. Joined as a junior SEO specialist and took team leadership after two years.</li>
        <li>2013 to 2016. Director, Performance Marketing, Expedia Group, Rome. Global responsibility for performance channels in 29+ markets and 12 languages.</li>
        <li>2017 to 2020. Chief Marketing and Operations Officer, DayBreakHotels, Rome.</li>
        <li>2020 to present. Marketing director, Alkemy, Rome, leading a team of 50+ marketers across 5 markets.</li>
        <li>Founder, Work3, Rome.</li>
      </ul>
      <h3>Teaching</h3>
      <p>Luiss Business School, Executive Programme in Managing Artificial Intelligence. The Leadership Lab module is taught in Italian: developing AI products for marketing and putting them into practice.</p>
      <p>Languages: Italian, native or bilingual; English, full professional proficiency; French, limited working proficiency.</p>
      <p>Lens: AI-native work and the post-job economy</p>
      <p>Recurring questions: What replaces jobs, what becomes a skill, and who owns the work graph?</p>
      <h3>Selected essays</h3>
      {essay_links(matteo_essays)}
      <p>Matteo gives talks and runs workshops. <a href="/services/speaking/">Speaking</a></p>
      <p>In May 2026, Paolo Gervasi interviewed him in Italian for Cosmico's series Lavoro in corso. The episode is <a href="{esc(COSMICO_URL)}">Siamo OSSESSIONATI dal lavoro</a>. <a href="/video/#cosmico">Watch it here</a>.</p>
      <p><a href="https://www.linkedin.com/in/matteocellini">LinkedIn</a></p>
      <p><a href="https://substack.com/@wrk3">Substack profile</a></p>
      <p>Contact via <a href="mailto:hello@work3.ai">hello@work3.ai</a></p>
      {confirm("Social handles other than LinkedIn and the Work3 Substack profile. X @matteocellini is not confirmed. The personal site matteocellini.is is on one CV and did not respond on 15 December 2026. Bluesky, Instagram and YouTube are not listed.")}
    </article>
    <article>
      <h2>Andy Spence</h2>
      {portrait("/assets/portraits/andy.jpg", "Andy Spence")}
      <p>Andy is a workforce futurist and keynote speaker with a master's in Cognitive Science and Artificial Intelligence and more than 20 years of helping organisations change how they work. He has spoken in more than 20 countries and is an Adjunct Senior Industry Fellow at RMIT University.</p>
      {confirm("all facts from the published speaker page")}
      <p>Lens: organisations, strategy and adoption</p>
      <p>Recurring questions: How should teams change, where does value move, and what should leaders do now?</p>
      <h3>Selected essays</h3>
      {essay_links(andy_essays)}
      <p><a href="https://www.linkedin.com/in/andrewspencehrtransformation">LinkedIn</a></p>
      <p><a href="https://substack.com/@workforcefuturist">Substack profile</a></p>
      <p>Contact via <a href="mailto:hello@work3.ai">hello@work3.ai</a></p>
    </article>
  </div>
</section>
<section class="section band-dark chapter">
  <div class="wrap">
    <h2>Editorial independence</h2>
    <p>Sponsored content is always labelled. Partners never influence our editorial. We write what we think, including about the technologies and companies that pay to sit near us.</p>
    {confirm("second sentence, voice suggestion")}
    <h2>What readers say</h2>
    {quotes_block()}
    {tbd("Hélène Stanway, Global Head of Technology Innovation, AXA, and Stowe Boyd, Work Futures, are named only if cleared. Their quotes are not in the copy, so they are not shown.")}
    {confirm("reuse permission for any further names")}
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>Read us for a few weeks. It is free, and you can leave in one click.</h2>
    {subscribe_form(form_id="about-end")}
  </div>
</section>"""
    people = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Person",
                "name": "Matteo Cellini",
                "description": "Founder of Work3, based in Rome. Writes the newsletter with Andy Spence.",
                "homeLocation": {"@type": "Place", "name": "Rome"},
                "email": "hello@work3.ai",
                "url": SITE + "/about/",
                "sameAs": [
                    "https://www.linkedin.com/in/matteocellini",
                    "https://substack.com/@wrk3",
                ],
            },
            {
                "@type": "Person",
                "name": "Andy Spence",
                "description": "Workforce futurist and keynote speaker.",
                "email": "hello@work3.ai",
                "url": SITE + "/about/",
                "sameAs": [
                    "https://www.linkedin.com/in/andrewspencehrtransformation",
                    "https://substack.com/@workforcefuturist",
                ],
            },
        ],
    }
    return page(
        "About Matteo Cellini and Andy Spence | Work3",
        "Work3 is written by Matteo Cellini and Andy Spence. Who we are, what we cover and how we keep sponsors out of the editorial.",
        "about",
        "about",
        body,
        json_ld=people,
    )


def contact():
    body = f"""<section class="section">
  <div class="wrap">
    <h1>Tell us what you are working on</h1>
    <p class="narrow">One form, a few lines. For events, the date, audience and goal help. For research, the question helps.</p>
    <!-- FormSubmit stays pointed at hello@work3.ai. The mailbox is being created.
         Activation happens on the first real submission. Do not swap in a random token until that email arrives. -->
    <form class="enquiry-form" action="https://formsubmit.co/hello@work3.ai" method="post" accept-charset="UTF-8">
      <input type="hidden" name="_subject" value="Work3 website enquiry: Other">
      <input type="hidden" name="_next" value="https://work3.ai/thanks/">
      <input type="hidden" name="_template" value="table">
      <input type="hidden" name="_captcha" value="false">
      <input type="text" name="_honey" class="honey" tabindex="-1" autocomplete="off" aria-hidden="true">
      <input type="hidden" name="_replyto" value="">
      <label>Name
        <input name="name" autocomplete="name" required>
      </label>
      <label>Work email
        <input type="email" name="email" autocomplete="email" required>
      </label>
      <label>Organisation <span class="optional">(optional)</span>
        <input name="organisation" autocomplete="organization">
      </label>
      <label>What is your enquiry about?
        <select name="enquiry" required>
          <option>Sponsorship</option>
          <option>Talks/workshops</option>
          <option>Custom research</option>
          <option selected>Other</option>
        </select>
      </label>
      <label>Message
        <textarea name="message" required></textarea>
        <span class="hint">For events, the date, city and audience size help.</span>
      </label>
      <div class="check">
        <input id="privacy-ok" type="checkbox" name="privacy" value="I agree that Work3 can use these details to reply to me." required>
        <label for="privacy-ok">I agree that Work3 can use these details to reply to me. <a href="/privacy/">Privacy</a></label>
      </div>
      <p><button class="button" type="submit">Send enquiry</button></p>
      <p class="form-error" role="alert" hidden>Something broke on our side. Please email <a href="mailto:hello@work3.ai">hello@work3.ai</a> instead.</p>
    </form>
    <p>Prefer email? Write to <a href="mailto:hello@work3.ai">hello@work3.ai</a>. (Every enquiry goes to both Matteo and Andy.)</p>
    <p>There is no booking calendar and no call scheduling.</p>
    {tbd("X, Bluesky, Instagram and a YouTube channel URL are not confirmed. LinkedIn and Substack profiles are on the About page.")}
    <p>Press and podcast invitations: <a href="mailto:hello@work3.ai">hello@work3.ai</a></p>
  </div>
</section>"""
    contact_ld = {
        "@context": "https://schema.org",
        "@type": "ContactPage",
        "url": SITE + "/contact/",
        "mainEntity": {
            "@type": "Organization",
            "name": "Work3",
            "email": "hello@work3.ai",
            "url": SITE + "/",
        },
    }
    return page(
        "Contact Work3: speaking, workshops, partnerships",
        "Send an enquiry to Matteo Cellini and Andy Spence about sponsorship, talks, workshops, advisory or custom research. Or email hello@work3.ai.",
        "contact",
        "contact",
        body,
        json_ld=contact_ld,
        page_id="contact",
    )


def newsletter():
    body = f"""<section class="hero band-dark">
  <div class="wrap">
    <div class="rule" aria-hidden="true"></div>
    <h1>One email a week about work, and why it keeps changing</h1>
    <p class="lede">Essays, charts and a few strong opinions on AI-native work. Free to read. Unsubscribe in one click.</p>
    <div class="signup-row">
      <div>
        {subscribe_form(form_id="news-hero")}
        <p class="micro">Powered by Substack. We will not sell your address.</p>
      </div>
      {issue_mock()}
    </div>
    {confirm("sentence matches Substack's terms and Matteo's intent")}
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>What you get</h2>
    {bullets([
        "Essays on AI, agents, jobs, ownership and careers",
        'Charts and data stories ("7 Charts")',
        "A monthly round-up with our actual opinions",
        "Invitations to live Brains Trust sessions for paid members",
    ])}
    {confirm("cadence and free-tier rules. The May 2026 post says three essays a month, a monthly round-up, and one free essay a month on the free plan, but the archive shows more free posts than that. That count is not published as a promise.")}
  </div>
</section>
<section class="section surface" id="plans">
  <div class="wrap">
    <h2>Plans</h2>
    <div class="grid three">
      <article class="card">
        <h3>Free</h3>
        <p>Reads the free essays and the monthly round-up.</p>
        <p><a class="button" href="#news-hero-email">Subscribe free</a></p>
      </article>
      <article class="card">
        <h3>Futurist</h3>
        <p class="plan-price">$8 per month or $80 per year</p>
        <p>All essays, the round-up, Brains Trust invitations, the mega trends PDF report and future quarterly reports, early access to the tools we are building.</p>
        <p><a class="button paid-subscribe" href="{esc(PAID_SUBSCRIBE)}&amp;utm_medium=newsletter&amp;utm_content=futurist-monthly">Subscribe monthly, $8</a></p>
        <p><a class="button secondary paid-subscribe" href="{esc(PAID_SUBSCRIBE)}&amp;utm_medium=newsletter&amp;utm_content=futurist-yearly">Subscribe yearly, $80</a></p>
        {confirm("prices and benefits from the May 2026 post; check the live Substack plan page before launch")}
      </article>
      <article class="card">
        <h3>Founding Member</h3>
        <p class="plan-price">$250 per year</p>
        <p>Limited to 100 people. Everything in Futurist, plus 1:1 time with Andy and Matteo and input on the roadmap.</p>
        <p><a class="button paid-subscribe" href="{esc(PAID_SUBSCRIBE)}&amp;utm_medium=newsletter&amp;utm_content=founding">Become a Founding Member</a></p>
        {confirm("still on sale and how many seats are left")}
      </article>
    </div>
    <p><a class="paid-subscribe" href="{esc(PAID_SUBSCRIBE)}">Open the Substack subscribe page</a>. Choose the plan on Substack. These links do not preselect a plan.</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Most-read essays</h2>
    {start_here()}
    <h2>FAQ</h2>
    <h3>Is it really free?</h3>
    <p>Yes, the free plan stays free. Paid plans add the full archive and the live sessions.</p>
    {confirm("free plan wording")}
    {tbd("cadence. The how-often question stays off the page until the free-tier rhythm is settled.")}
    <h3>Can I read the archive first?</h3>
    <p>Yes. See <a href="/articles/">Essays</a>.</p>
    <h3>Can I sponsor it?</h3>
    <p>See <a href="/partners/">Partnerships</a>.</p>
    <p>Privacy: <a href="/privacy/">Privacy</a></p>
  </div>
</section>"""
    return page(
        "Subscribe to the Work3 newsletter | Free weekly essays",
        "Join 29,873 readers. Weekly essays on AI, jobs, skills and ownership by Matteo Cellini and Andy Spence. Free, with paid plans for more.",
        "newsletter",
        "newsletter",
        body,
    )


def privacy():
    if umami_ready():
        umami_now = "Umami is loaded on this site. It is cookieless and does not collect personal data."
    else:
        umami_now = "Umami is not loaded on this site yet, because no Umami website ID is configured."
    if pixel_ready():
        pixel_now = (
            "The Meta pixel loads only after you choose Accept in the cookie banner. "
            "You can change that choice later with Cookie settings in the footer."
        )
        cookie_now = "If you accept advertising cookies, we store that choice in your browser so we do not ask on every visit."
    else:
        pixel_now = "The Meta pixel is not loaded on this site yet, because no Meta pixel ID is configured."
        cookie_now = "This site does not currently set analytics or advertising cookies, and Cookie settings stay hidden until the pixel is configured."
    body = f"""<section class="section">
  <div class="wrap narrow privacy-policy">
    <h1>Privacy</h1>
    <p>This policy explains how Work3 handles personal data when you visit work3.ai, send an enquiry, or subscribe to the newsletter. Last updated 28 December 2026.</p>
    <!-- Data controller: replace the names below with a legal entity if Matteo provides one. -->
    <p class="controller-line"><strong>Data controller:</strong> Work3 / Matteo Cellini &amp; Andrew Spence<br>
    Website: <a href="https://work3.ai/">work3.ai</a><br>
    Contact: <a href="mailto:hello@work3.ai">hello@work3.ai</a></p>
    {confirm("controller identity is a working line for Matteo to approve or replace with a legal entity name. No registered address was available.")}

    <h2>Who we are</h2>
    <p>Work3 is a weekly newsletter and research project run by Matteo Cellini and Andrew Spence. Every website enquiry goes to both of them at hello@work3.ai.</p>

    <h2>What we collect</h2>
    <h3>Enquiries</h3>
    <p>The contact form asks for your name, work email, organisation (optional), enquiry type and message. You also confirm that Work3 can use these details to reply to you. We use FormSubmit.co to deliver the form by email to hello@work3.ai. FormSubmit processes the submission so it can reach that inbox. We use the details only to reply and to continue the conversation you started.</p>
    <h3>Newsletter</h3>
    <p>Subscribe forms on this site send you to Substack at wrk3.substack.com. Substack is the processor for newsletter signups, billing for paid plans, and the emails themselves. If you subscribe, Substack collects the email address and any details you give on its pages, under Substack's own terms and privacy policy.</p>
    <h3>Analytics and advertising cookies</h3>
    <p>{esc(umami_now)} When Umami is enabled, it is used to see which pages help readers. It does not use cookies and it does not collect personal data.</p>
    <p>{esc(pixel_now)} When the Meta pixel is enabled, it is used to measure ads and loads only with your permission.</p>
    <p>{esc(cookie_now)}</p>

    <h2>Why we use the data</h2>
    <ul>
      <li>To reply to enquiries you send us.</li>
      <li>To send the newsletter if you subscribe on Substack.</li>
      <li>To understand, in aggregate, which pages are useful, if analytics is enabled.</li>
      <li>To measure advertising, if you accept the Meta pixel.</li>
    </ul>
    <p>The legal bases are your consent (enquiry checkbox, newsletter signup, and advertising cookies) and our legitimate interest in answering you and running the site.</p>

    <h2>Who we share it with</h2>
    <p>We do not sell your data. We share it only with the processors named above: FormSubmit.co for enquiry delivery, Substack for the newsletter, Umami for cookieless analytics when configured, and Meta for the advertising pixel when you consent and the pixel is configured. Those services may process data outside your country. Their own policies apply to that processing.</p>

    <h2>How long we keep it</h2>
    <p>Enquiry emails are kept for as long as needed to handle the request and any follow-up, then deleted or archived when they are no longer needed. Newsletter data is kept by Substack for as long as you remain subscribed, or as their policy describes. Browser consent for the Meta pixel stays until you clear it or change Cookie settings.</p>

    <h2>Your rights</h2>
    <p>If GDPR applies to you, you can ask for access, correction, deletion, restriction, or a copy of your personal data, and you can object to certain processing. You can withdraw consent at any time. You can also complain to your local data protection authority. To exercise these rights, email <a href="mailto:hello@work3.ai">hello@work3.ai</a>. For newsletter data held by Substack, you can also use Substack's own account and unsubscribe tools.</p>

    <h2>Contact</h2>
    <p>Questions about this policy: <a href="mailto:hello@work3.ai">hello@work3.ai</a>.</p>
  </div>
</section>"""
    return page(
        "Privacy | Work3",
        "How Work3 handles your data when you subscribe, contact us or browse this site.",
        "privacy",
        "privacy",
        body,
    )


def thanks():
    body = """<section class="section">
  <div class="wrap narrow">
    <h1>Got it.</h1>
    <p>Your message is in. We read every enquiry and reply by email. While you wait, the essays are here.</p>
    <p><a href="/articles/">Essays</a></p>
  </div>
</section>"""
    return page(
        "Got it | Work3",
        "Your message is in.",
        "thanks",
        "thanks",
        body,
        robots="noindex",
        page_id="thanks",
    )


def join():
    essays = [
        ("Death of Entry Level Jobs", "https://wrk3.substack.com/p/death-of-entry-level-jobs"),
        ("The AI Adoption Illusion", "https://wrk3.substack.com/p/the-ai-adoption-illusion"),
        ("What Comes After the Job?", "https://wrk3.substack.com/p/what-comes-after-the-job"),
        ("The Decentralised Workforce", "https://wrk3.substack.com/p/the-decentralised-workforce"),
    ]
    essay_html = "".join(
        f'<li><a href="{esc(url)}">{esc(title)}</a></li>' for title, url in essays
    )
    body = f"""<section class="hero band-dark">
  <div class="wrap">
    <div class="rule" aria-hidden="true"></div>
    <h1>The future of work, minus the press release.</h1>
    <p class="lede">Join nearly 30,000 HR, people and workforce leaders who read Work3. Weekly essays by Matteo Cellini and Andy Spence on AI, jobs, skills and ownership. Free. Unsubscribe whenever you like.</p>
    {subscribe_form("Free. One email a week.", "join-hero", convert=True)}
  </div>
</section>
<section class="section">
  <div class="wrap">
    <h2>Who reads Work3</h2>
    <p>29,873 subscribers worldwide. 43% of readers are in the US, followed by Europe and Asia. HR leaders, organisational designers, strategists, founders and technology decision-makers.</p>
    <ul class="proof">
      <li><p class="proof-value">29,873</p><p class="proof-label">subscribers</p></li>
      <li><p class="proof-value">24%</p><p class="proof-label">open rate (last 6 months)</p></li>
      <li><p class="proof-value">43%</p><p class="proof-label">of readers are in the US, followed by Europe and Asia</p></li>
    </ul>
  </div>
</section>
<section class="section band-dark chapter">
  <div class="wrap">
    <h2>Start with these essays</h2>
    <ul>{essay_html}</ul>
    {quotes_block()}
  </div>
</section>
<section class="section band-dark chapter cta-band">
  <div class="wrap">
    <h2>One email a week. Mostly arguments.</h2>
    {subscribe_form(form_id="join-end", convert=True)}
  </div>
</section>"""
    return page(
        "Join Work3: weekly essays on the future of work",
        "Join nearly 30,000 HR, people and workforce leaders. Free weekly essays by Matteo Cellini and Andy Spence on AI, jobs, skills and ownership.",
        "join",
        "join",
        body,
        og_name="join",
        page_id="join",
        layout="landing",
    )


def missing():
    body = """<section class="section">
  <div class="wrap narrow">
    <h1>This page left the building.</h1>
    <p>It may have been automated. Try the essays or go back home.</p>
    <p class="button-row"><a class="button" href="/articles/">Essays</a> <a class="button secondary" href="/">Home</a></p>
  </div>
</section>"""
    return page(
        "Page not found | Work3",
        "This page left the building.",
        "404.html",
        "missing",
        body,
        robots="noindex",
        og_name="not-found",
    )


def render_og():
    font_path = ROOT / "site" / "fonts" / "inter-700.ttf"
    small_path = ROOT / "site" / "fonts" / "inter-400.ttf"
    logo = Image.open(ROOT / "assets" / "work3-logo-transparent.png").convert("RGBA")
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)
    pages = {
        "home": ("The future of work, minus the press release.", "minus the press release."),
        "services": ("Work with Work3", "Work3"),
        "speaking": ("Keynotes on the future of work, without the hype", "without the hype"),
        "workshops": ("Give your team a shared language for work after jobs", "work after jobs"),
        "advisory": ("Strategy for AI-native work", "AI-native work"),
        "research": ("Research you can put in front of a board", "in front of a board"),
        "partners": ("Partner with Work3", "Work3"),
        "articles": ("Essays", "Essays"),
        "video": ("Video", "Video"),
        "charts": ("7 Charts", "7 Charts"),
        "talks": ("Talks, podcasts and live sessions", "live sessions"),
        "about": ("Two writers and one stubborn question", "one stubborn question"),
        "contact": ("Tell us what you are working on", "what you are working on"),
        "newsletter": ("One email a week about work, and why it keeps changing", "why it keeps changing"),
        "privacy": ("Privacy", "Privacy"),
        "thanks": ("Got it.", "Got it."),
        "join": ("The future of work, minus the press release.", "minus the press release."),
        "not-found": ("This page left the building.", "left the building."),
    }
    out_dir = ROOT / "assets" / "og"
    out_dir.mkdir(parents=True, exist_ok=True)
    target_h = 430
    ratio = target_h / logo.height
    logo_s = logo.resize((int(logo.width * ratio), target_h), Image.Resampling.LANCZOS)
    for name, (headline, accent) in pages.items():
        image = Image.new("RGB", (1200, 630), "#121121")
        image.paste(logo_s, (56, (630 - target_h) // 2), logo_s)
        draw = ImageDraw.Draw(image)
        font = ImageFont.truetype(str(font_path), 54)
        small = ImageFont.truetype(str(small_path), 28)
        x = 56 + logo_s.width + 48
        max_w = 1200 - x - 56
        size = 54
        while size > 32:
            font = ImageFont.truetype(str(font_path), size)
            if _widest(draw, headline, font) <= max_w or size == 34:
                break
            size -= 2
        draw.text((x, 150), "Work3", font=small, fill="#c9c7d6")
        _draw_rich(draw, headline, accent, font, (x, 200), max_w)
        path = out_dir / f"{name}.png"
        image.save(path, "PNG", optimize=True)


def _widest(draw, text, font):
    return max(font.getlength(word) for word in text.split())


def _draw_rich(draw, text, accent, font, origin, max_w):
    if accent and accent in text:
        pre, mid, post = text.partition(accent)
        chunks = [(pre, "#ffffff"), (mid, "#f3109d"), (post, "#ffffff")]
    else:
        chunks = [(text, "#ffffff")]
    words = []
    for chunk, color in chunks:
        for part in chunk.split():
            words.append((part, color))
    lines = []
    current = []
    width = 0
    space = font.getlength(" ")
    for word, color in words:
        word_w = font.getlength(word)
        extra = word_w if not current else space + word_w
        if current and width + extra > max_w:
            lines.append(current)
            current = [(word, color)]
            width = word_w
        else:
            current.append((word, color))
            width = word_w if len(current) == 1 else width + extra
    if current:
        lines.append(current)
    x0, y = origin
    line_h = int(font.size * 1.18)
    for line in lines:
        x = x0
        for index, (word, color) in enumerate(line):
            draw.text((x, y), word, font=font, fill=color)
            x += font.getlength(word)
            if index < len(line) - 1:
                x += space
        y += line_h
    draw.rectangle((x0, y + 12, x0 + 72, y + 18), fill="#f3109d")


def sitemap():
    paths = [
        "",
        "services/",
        "services/speaking/",
        "services/workshops/",
        "services/advisory/",
        "services/research/",
        "partners/",
        "articles/",
        "video/",
        "charts/",
        "talks/",
        "about/",
        "contact/",
        "newsletter/",
        "join/",
    ]
    urls = []
    for path in paths:
        loc = SITE + "/" + path
        urls.append(
            f"  <url><loc>{loc}</loc><lastmod>2026-12-28</lastmod></url>"
        )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nDisallow: /thanks/\n\nSitemap: https://work3.ai/sitemap.xml\n",
        encoding="utf-8",
    )
    manifest = {
        "name": "Work3",
        "short_name": "Work3",
        "icons": [
            {"src": "/assets/favicon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "/assets/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"},
        ],
        "theme_color": "#121121",
        "background_color": "#121121",
        "display": "standalone",
    }
    (ROOT / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")


def check():
    text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in ROOT.rglob("*.html"))
    problems = []
    if "hello@work3.co" in text or "work3.co" in text:
        problems.append("old work3.co address is still in the HTML")
    analytics = load_json("analytics.json")
    umami_id = analytics.get("umamiWebsiteId") or ""
    pixel_id = analytics.get("metaPixelId") or ""
    js = (ROOT / "assets" / "site.js").read_text(encoding="utf-8")
    analytics_blob = json.dumps(analytics)
    if umami_id.startswith("REPLACE_WITH_"):
        if umami_id not in text:
            problems.append("Umami placeholder missing")
        if 'src="https://cloud.umami.is/script.js"' in text:
            problems.append("Umami script tag loads while the website ID is still a placeholder")
    elif umami_id not in text:
        problems.append("Umami website ID from analytics.json is missing in HTML")
    if pixel_id.startswith("REPLACE_WITH_"):
        if pixel_id not in js and pixel_id not in text:
            problems.append("Meta pixel placeholder missing")
        if "fbevents.js" in text:
            problems.append("Meta pixel script tag loads while the pixel ID is still a placeholder")
    elif pixel_id not in text and pixel_id not in js:
        problems.append("Meta pixel ID from analytics.json is missing")
    if "1473589161254534" in js or "1473589161254534" in text or "1473589161254534" in analytics_blob:
        problems.append("retired Meta pixel id is still present")
    if "https://formsubmit.co/hello@work3.ai" not in text:
        problems.append("FormSubmit action missing")
    for marker in ("Still open", "Confirm before launch", "[TBD]", "[CONFIRM]"):
        if marker in text:
            problems.append("visible internal note: " + marker)
    if b"work3.ai" != (ROOT / "CNAME").read_bytes():
        problems.append("CNAME changed")
    required = [
        "index.html",
        "services/index.html",
        "services/speaking/index.html",
        "services/workshops/index.html",
        "services/advisory/index.html",
        "services/research/index.html",
        "partners/index.html",
        "articles/index.html",
        "video/index.html",
        "charts/index.html",
        "talks/index.html",
        "about/index.html",
        "contact/index.html",
        "newsletter/index.html",
        "privacy/index.html",
        "thanks/index.html",
        "404.html",
        "services/consulting.html",
        "services/speaking.html",
        "services/workshops.html",
        "about.html",
        "speaking/index.html",
        "essays/index.html",
        "workshops/index.html",
        "advisory/index.html",
        "research/index.html",
        "consulting/index.html",
        "subscribe/index.html",
        "join/index.html",
        "sitemap.xml",
        "robots.txt",
    ]
    for rel in required:
        if not (ROOT / rel).exists():
            problems.append("missing " + rel)
    h1s = {
        "index.html": "The future of work, minus the press release.",
        "services/index.html": "Work with Work3",
        "contact/index.html": "Tell us what you are working on",
        "about/index.html": "Two writers and one stubborn question",
        "privacy/index.html": "Privacy",
        "404.html": "This page left the building.",
    }
    for rel, h1 in h1s.items():
        if h1 not in (ROOT / rel).read_text(encoding="utf-8"):
            problems.append(f"{rel} missing H1 {h1}")
    if problems:
        raise SystemExit("\n".join(problems))
    kinds = {}
    for item in PLACEHOLDERS:
        kinds.setdefault(item["kind"], []).append(item["text"])
    (ROOT / "site" / "data" / "placeholders.json").write_text(
        json.dumps(PLACEHOLDERS, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"pages ok. placeholders: {len(kinds.get('tbd', []))} TBD, {len(kinds.get('confirm', []))} CONFIRM")


def main():
    old_css = ROOT / "styles.css"
    if old_css.exists():
        old_css.unlink()
    render_og()
    pages = {
        "index.html": home(),
        "services/index.html": services(),
        "services/speaking/index.html": speaking(),
        "services/workshops/index.html": workshops(),
        "services/advisory/index.html": advisory(),
        "services/research/index.html": research(),
        "partners/index.html": partners(),
        "articles/index.html": articles(),
        "video/index.html": video(),
        "charts/index.html": charts(),
        "talks/index.html": talks(),
        "about/index.html": about(),
        "contact/index.html": contact(),
        "newsletter/index.html": newsletter(),
        "privacy/index.html": privacy(),
        "thanks/index.html": thanks(),
        "join/index.html": join(),
        "404.html": missing(),
        "services/consulting.html": redirect("/services/advisory/", "Advisory"),
        "services/speaking.html": redirect("/services/speaking/", "Speaking"),
        "services/workshops.html": redirect("/services/workshops/", "Workshops"),
        "about.html": redirect("/about/", "About"),
        "speaking/index.html": redirect("/services/speaking/", "Speaking"),
        "essays/index.html": redirect("/articles/", "Essays"),
        "workshops/index.html": redirect("/services/workshops/", "Workshops"),
        "advisory/index.html": redirect("/services/advisory/", "Advisory"),
        "research/index.html": redirect("/services/research/", "Research"),
        "consulting/index.html": redirect("/services/advisory/", "Advisory"),
        "subscribe/index.html": redirect("/newsletter/", "Newsletter"),
    }
    for rel, html in pages.items():
        write_page(rel, html)
    sitemap()
    check()


if __name__ == "__main__":
    main()
