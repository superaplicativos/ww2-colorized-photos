"""Builds the whole archive from the catalog: website pages (GitHub Pages), READMEs,
sitemap, llms.txt and CSV. Run from the repository root:

    python tools/build_site.py

Edit catalog/*.json, never the generated files."""
import json, os, html, csv, datetime, re
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n): return json.load(open(os.path.join(R, 'catalog', n), encoding='utf-8'))
S = load('site.json'); P = load('photos.json'); C = load('collections.json'); V = {v['id']: v for v in load('videos.json')}; B = load('books.json')
U = S['site_url'].rstrip('/'); TODAY = datetime.date.today().isoformat()
E = lambda s: html.escape(str(s), quote=True)
def write(path, text):
    path = os.path.join(R, path); os.makedirs(os.path.dirname(path) or R, exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)
COLL = {c['slug']: c for c in C}
for c in C: c['photos'] = [p for p in P if p['collection'] == c['slug']]
CL = load('clips.json') if os.path.exists(os.path.join(R, 'catalog', 'clips.json')) else []
for c in C: c['clips'] = [k for k in CL if k['collection'] == c['slug']]
def clip_ld(k):
    return {"@type": "VideoObject", "name": f"{k['title']} ({k['date']}), restored film in color", "description": (k['story'] or k['title']) + f" Original: {k['original']['film']}.",
            "uploadDate": "2026-12-17", "duration": f"PT{int(round(k['duration']))}S", "thumbnailUrl": f"{U}/{k['poster']}", "contentUrl": f"{U}/{k['file']}",
            "publisher": {"@id": U + "/#org"}, "isBasedOn": k['original']['url']}
def clip_card(k, up):
    w = ''.join(f' · <a href="{yt(v["id"], v["t"])}" rel="noopener">see it in the documentary at {ts(v["t"])}</a>' for v in k['videos'][:1])
    return f"""<div class="col-lg-4 col-md-6 col-sm-6" id="{k['slug']}"><div class="portfolio__item">
<div class="film-item"><video controls preload="none" playsinline muted poster="{up}{k['poster']}" aria-label="{E(k['title'])}"><source src="{up}{k['file']}" type="video/mp4"></video></div>
<div class="portfolio__item__text"><h4>{E(k['title'])}</h4><ul><li>{E(k['date'])}</li><li>{E(k['place'].split(',')[0])}</li><li>{k['duration']:.0f} s</li></ul>
<p style="color:#adadad;font-size:14px">Original: <a href="{E(k['original']['url'])}" rel="noopener">{E(k['original']['film'])}</a>, public domain{w}</p></div></div></div>"""
def img(p): return f"images/{p['collection']}/{p['slug']}.jpg"
def thumb(p): return f"thumbs/{p['collection']}/{p['slug']}.webp"
def page_url(p): return f"photos/{p['slug']}.html"
def yt(v, t=0): return f"https://www.youtube.com/watch?v={v}" + (f"&t={t}s" if t else '')
def ytthumb(v): return f"https://i.ytimg.com/vi/{v}/hqdefault.jpg"
def ts(t): return f"{t // 60}:{t % 60:02d}"
def alt(p): return f"{p['title']} ({p['date']}), colorized photograph"
ORG = {"@type": "Organization", "@id": U + "/#org", "name": S['brand'], "url": S['youtube'],
       "sameAs": [S['youtube'], S['repo_url'], S['amazon_series']['English (amazon.com)']],
       "founder": {"@type": "Person", "name": S['author']}}
def video_ld(v):
    v = V[v]
    return {"@type": "VideoObject", "name": v['title'], "description": v['description'], "uploadDate": v['date'],
            "duration": v['duration'], "thumbnailUrl": ytthumb(v['id']), "embedUrl": f"https://www.youtube.com/embed/{v['id']}",
            "url": yt(v['id']), "publisher": {"@id": U + "/#org"}}
CREDIT_LINE = f"Colorized by {S['brand']} ({S['youtube']})"

# ---------------------------------------------------------------- html shell (Videograph template by Colorlib, war theme)
VG_CSS = ['bootstrap.min.css', 'font-awesome.min.css', 'elegant-icons.css', 'owl.carousel.min.css', 'magnific-popup.css', 'slicknav.min.css', 'style.css']
VG_JS = ['jquery-3.3.1.min.js', 'bootstrap.min.js', 'jquery.magnific-popup.min.js', 'mixitup.min.js', 'masonry.pkgd.min.js', 'jquery.slicknav.js', 'owl.carousel.min.js']
def shell(title, desc, path, body, ld, image=None, depth=0, active=''):
    up = '../' * depth
    image = image or f"{U}/assets/og-image.jpg"
    canon = f"{U}/{path}" if path else f"{U}/"
    css = ''.join(f'<link rel="stylesheet" href="{up}assets/vg/css/{c}">\n' for c in VG_CSS)
    js = ''.join(f'<script src="{up}assets/vg/js/{j}"></script>\n' for j in VG_JS)
    act = lambda k: ' class="active"' if k == active else ''
    coll_links = ''.join(f'<li><a href="{up}collections/{c["slug"]}/index.html">{E(c["short"])}</a></li>' for c in C)
    doc_links = ''.join(f'<li><a href="{yt(v)}" rel="noopener">{E(V[v]["title"][:46])}…</a></li>' for v in list(V)[:4])
    amz = ''.join(f'<li><a href="{v}" rel="noopener">{E(k)}</a></li>' for k, v in list(S['amazon_series'].items())[:4])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="google-site-verification" content="Ti_ocqoKkhviHMyl84iGh_a7lhfOhPaRMrYRpkjdWzI" />
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="{E(S['name'])}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{image}">
<link rel="alternate" type="text/plain" title="llms.txt" href="{up}llms.txt">
<link href="https://fonts.googleapis.com/css2?family=Play:wght@400;700&family=Josefin+Sans:wght@300;400;600;700&display=swap" rel="stylesheet">
{css}<link rel="stylesheet" href="{up}assets/war.css">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False)}</script>
</head>
<body>
<div id="preloder"><div class="loader"></div></div>
<header class="header">
<div class="container"><div class="row">
<div class="col-lg-3"><div class="header__logo"><a class="logo-text" href="{up}index.html">Before the Number<small>WW2 in Color · Archive</small></a></div></div>
<div class="col-lg-9"><div class="header__nav__option">
<nav class="header__nav__menu mobile-menu"><ul>
<li{act('home')}><a href="{up}index.html">Home</a></li>
<li{act('coll')}><a href="{up}index.html#collections">Collections</a><ul class="dropdown">{coll_links}</ul></li>
<li><a href="{up}index.html#documentaries">Documentaries</a></li>
<li><a href="{up}index.html#books">Books</a></li>
<li{act('rights')}><a href="{up}rights.html">Credits</a></li>
</ul></nav>
<div class="header__nav__social"><a href="{S['youtube']}" rel="noopener" aria-label="YouTube"><i class="fa fa-youtube-play"></i></a><a href="{S['repo_url']}" rel="noopener" aria-label="GitHub"><i class="fa fa-github"></i></a><a class="sub-btn" href="{S['youtube_subscribe']}" rel="noopener">Subscribe</a></div>
</div></div>
</div><div id="mobile-menu-wrap"></div></div>
</header>
{body}
<section class="callto spad set-bg" data-setbg="{up}{img(CTA_PHOTO)}">
<div class="container"><div class="row"><div class="col-lg-8"><div class="callto__text">
<h2>Every number was once a name.</h2>
<p>New colorized photographs and documentaries every week</p>
<a href="{S['youtube_subscribe']}" rel="noopener">Subscribe on YouTube</a>
</div></div></div></div>
</section>
<footer class="footer">
<div class="container">
<div class="footer__top"><div class="row">
<div class="col-lg-6 col-md-6"><div class="footer__top__logo"><a class="logo-text" href="{up}index.html">Before the Number<small>WW2 in Color · Archive</small></a></div></div>
<div class="col-lg-6 col-md-6"><div class="footer__top__social"><a href="{S['youtube']}" rel="noopener" aria-label="YouTube"><i class="fa fa-youtube-play"></i></a><a href="{S['repo_url']}" rel="noopener" aria-label="GitHub"><i class="fa fa-github"></i></a><a href="{S['amazon_series']['English (amazon.com)']}" rel="noopener" aria-label="Amazon"><i class="fa fa-amazon"></i></a></div></div>
</div></div>
<div class="footer__option"><div class="row">
<div class="col-lg-4 col-md-6 col-sm-6"><div class="footer__option__item"><h5>About the archive</h5>
<p>{E(S['tagline'])} Created by {E(S['brand'])}, the history channel about the people behind the prisoner numbers.</p>
<a href="{S['youtube_subscribe']}" class="read__more" rel="noopener">Subscribe <span class="arrow_right"></span></a></div></div>
<div class="col-lg-2 col-md-3 col-sm-3"><div class="footer__option__item"><h5>Collections</h5><ul>{coll_links}<li><a href="{up}rights.html">Credits &amp; rights</a></li></ul></div></div>
<div class="col-lg-3 col-md-3 col-sm-6"><div class="footer__option__item"><h5>Documentaries</h5><ul>{doc_links}</ul></div></div>
<div class="col-lg-3 col-md-12"><div class="footer__option__item"><h5>The books</h5><ul>{amz}</ul></div></div>
</div></div>
<div class="footer__copyright"><div class="row"><div class="col-lg-12 text-center">
<p class="disclaimer">Colorizations by {E(S['brand'])} ({E(S['author'])}); original photographs belong to the archives credited on each page. Colorization is an interpretation and may not be historically exact.</p>
<!-- Link back to Colorlib can't be removed. Template is licensed under CC BY 3.0. -->
<p class="footer__copyright__text">Copyright &copy; {datetime.date.today().year} {E(S['brand'])}. All rights reserved | This template is made with <i class="fa fa-heart-o" aria-hidden="true"></i> by <a href="https://colorlib.com" target="_blank" rel="noopener">Colorlib</a></p>
<!-- Link back to Colorlib can't be removed. Template is licensed under CC BY 3.0. -->
</div></div></div>
</div>
</footer>
{js}<script src="{up}assets/site.js"></script>
</body>
</html>
"""
PID = {p['id']: p for p in P}
CTA_PHOTO = PID.get('AC-17', P[0])
def bg_img(p, up, cls='cover-img'):
    return f'<img class="{cls}" src="{up}{thumb(p)}" alt="{E(alt(p))}" loading="lazy">'
def play(p):
    v = p['videos'][0] if p['videos'] else None
    return f'<a href="{yt(v["id"], v["t"])}" class="play-btn video-popup" aria-label="Watch the story on YouTube"><i class="fa fa-play"></i></a>' if v else ''
def filt(p):
    t = (p['title'] + ' ' + p['place']).lower()
    for k, rx in [('solahutte', 'solah'), ('hospital', 'hospital'), ('mine', 'coal mine'), ('hunting', 'hunting|shotgun'), ('shooting', 'shooting|target'),
                  ('funeral', 'funeral'), ('aerial', 'aerial|bombing'), ('arrivals', 'hungarian'), ('liberation', 'liberat|survivor|after|1945')]:
        if re.search(rx, t): return k
    return 'camp'
FILTER_NAMES = {'solahutte': 'Solahütte retreat', 'hospital': 'SS hospital', 'mine': 'Coal mine', 'hunting': 'Hunting', 'shooting': 'Shooting range',
                'funeral': 'Funeral', 'aerial': 'Aerial photos', 'arrivals': 'Arrivals 1944', 'liberation': 'Liberation 1945', 'camp': 'In the camp'}
def portfolio_item(p, up):
    return f"""<div class="col-lg-4 col-md-6 col-sm-6 mix {filt(p)}"><div class="portfolio__item">
<div class="portfolio__item__video"><a href="{up}{page_url(p)}" aria-label="{E(p['title'])}">{bg_img(p, up)}</a>{play(p)}</div>
<div class="portfolio__item__text"><h4><a href="{up}{page_url(p)}">{E(p['title'])}</a></h4><ul><li>{E(p['date'])}</li><li>{E(p['place'].split(',')[0])}</li></ul></div>
</div></div>"""
def video_slider(ids, up):
    items = ''.join(f"""<div class="col-lg-4"><div class="blog__item latest__item">
<a class="video-card video-popup" href="{yt(v)}"><img src="{ytthumb(v)}" alt="{E(V[v]['title'])}" loading="lazy"><span class="play-btn"><i class="fa fa-play"></i></span></a>
<h4>{E(V[v]['title'])}</h4><ul><li>{E(V[v]['date'])}</li><li>{int(re.search(r'(\d+)M', V[v]['duration']).group(1))} min</li></ul>
<p>{E(V[v]['description'])}</p><a href="{yt(v)}" rel="noopener">Watch on YouTube <span class="arrow_right"></span></a></div></div>""" for v in ids)
    return f'<div class="row"><div class="latest__slider owl-carousel">{items}</div></div>'
def breadcrumb(h1, lead, crumbs, bg, up):
    links = ''.join(f'<a href="{u}">{E(t)}</a>' for t, u in crumbs[:-1]) + f'<span>{E(crumbs[-1][0])}</span>'
    return f"""<div class="breadcrumb-option spad set-bg" data-setbg="{up}{img(bg)}"><div class="container"><div class="row"><div class="col-lg-12 text-center"><div class="breadcrumb__text">
<span class="file-tag">Archive · {E(crumbs[-1][0])}</span><h1>{E(h1)}</h1>{f'<p>{E(lead)}</p>' if lead else ''}<div class="breadcrumb__links">{links}</div></div></div></div></div></div>"""

# ---------------------------------------------------------------- photo pages
for c in C:
    ph = c['photos']
    for i, p in enumerate(ph):
        prev, nxt = ph[i - 1], ph[(i + 1) % len(ph)]
        o = p['original']
        orig = E(o['archive']) + (f' · {E(o["id"])}' if o['id'] else '') + (f' · <a href="{E(o["url"])}" rel="noopener">original record</a>' if o['url'] else '')
        vids = ''.join(f'<a class="watch-btn video-popup" href="{yt(v["id"], v["t"])}"><i class="fa fa-play"></i> Watch the story{(" at " + ts(v["t"])) if v["t"] else ""}</a>' for v in p['videos'])
        tags = ''.join(f'<a href="../collections/{c["slug"]}/index.html">{E(x)}</a>' for x in p['people'])
        desc = (p['caption'][:150] + '…') if len(p['caption']) > 155 else p['caption']
        body = f"""<section class="blog-hero spad set-bg" data-setbg="../{img(p)}"><div class="container"><div class="row d-flex justify-content-center"><div class="col-lg-10"><div class="blog__hero__text">
<span class="file-tag">Archive file · {E(p['id'])}</span><h1>{E(p['title'])} <small>(colorized)</small></h1>
<ul><li>{E(p['date'])}</li><li>{E(p['place'])}</li><li><a href="../collections/{c['slug']}/index.html">{E(c['short'])}</a></li></ul></div></div></div></div></section>
<div class="blog-details spad"><div class="container"><div class="row d-flex justify-content-center"><div class="col-lg-10"><div class="blog__details__content">
<figure class="photo-figure"><a href="../{img(p)}"><img src="../{img(p)}" alt="{E(alt(p))}" width="{p['width']}" height="{p['height']}"></a>
<figcaption>{E(p['place'])} · {E(p['date'])} · {E(CREDIT_LINE)}</figcaption></figure>
<div class="blog__details__text"><h2>What the photograph shows</h2><p>{E(p['caption'])}</p></div>
{f'<div class="blog__details__quote"><p>{E(p["story"])}</p><h6>From the documentary narration</h6><i class="fa fa-quote-right"></i></div>' if p['story'] else ''}
<div>{vids}<a class="watch-btn" href="{S['youtube_subscribe']}" rel="noopener" style="background:#00bfe7"><i class="fa fa-youtube-play"></i> Subscribe</a></div>
<dl class="details-list"><dt>Archive ID</dt><dd>{E(p['id'])}</dd><dt>Date</dt><dd>{E(p['date'])}</dd><dt>Place</dt><dd>{E(p['place'])}</dd>
<dt>People identified</dt><dd>{', '.join(E(x) for x in p['people']) or 'Not identified'}</dd><dt>Original photograph</dt><dd>{orig}</dd>
<dt>Colorization</dt><dd>Digital restoration and colorization by {E(S['brand'])}, 2026</dd><dt>Full resolution</dt><dd><a href="../{img(p)}">{p['width']} × {p['height']} px JPEG</a></dd>
<dt>How to credit</dt><dd>"{E(CREDIT_LINE)}. Original: {E(o['credit'])}."</dd></dl>
{f'<div class="blog__details__tags"><span><i class="fa fa-tag"></i> People:</span>{tags}</div>' if tags else ''}
<div class="blog__details__option"><div class="row">
<div class="col-lg-6 col-md-6 col-sm-6"><a href="{prev['slug']}.html" class="blog__details__option__item"><h5><i class="fa fa-angle-left"></i> Previous photo</h5>
<div class="blog__details__option__item__img"><img src="../{thumb(prev)}" alt="{E(alt(prev))}" loading="lazy"></div><div class="blog__details__option__item__text"><h6>{E(prev['title'][:70])}</h6><span>{E(prev['date'])}</span></div></a></div>
<div class="col-lg-6 col-md-6 col-sm-6"><a href="{nxt['slug']}.html" class="blog__details__option__item blog__details__option__item--right"><h5>Next photo <i class="fa fa-angle-right"></i></h5>
<div class="blog__details__option__item__img"><img src="../{thumb(nxt)}" alt="{E(alt(nxt))}" loading="lazy"></div><div class="blog__details__option__item__text"><h6>{E(nxt['title'][:70])}</h6><span>{E(nxt['date'])}</span></div></a></div>
</div></div>
</div></div></div></div></div>"""
        ld = [ORG, {"@type": "ImageObject", "@id": f"{U}/{page_url(p)}#image", "name": p['title'] + " (colorized)", "description": p['caption'],
                    "contentUrl": f"{U}/{img(p)}", "thumbnailUrl": f"{U}/{thumb(p)}", "width": p['width'], "height": p['height'],
                    "encodingFormat": "image/jpeg", "creator": {"@id": U + "/#org"}, "creditText": f"{CREDIT_LINE}. Original: {o['credit']}.",
                    "copyrightNotice": f"Colorization: {S['brand']}. Original photograph: {o['credit']}.",
                    "acquireLicensePage": f"{U}/rights.html", "contentLocation": {"@type": "Place", "name": p['place']},
                    "isBasedOn": {"@type": "Photograph", "name": p['title'], "dateCreated": p['date'], **({"url": o['url']} if o['url'] else {})},
                    "about": [{"@type": "Person", "name": x} for x in p['people']] + [{"@type": "Thing", "name": "The Holocaust"}],
                    "isPartOf": {"@type": "Collection", "name": c['title'], "url": f"{U}/collections/{c['slug']}/index.html"},
                    "subjectOf": [video_ld(v['id']) for v in p['videos']]},
              {"@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Archive", "item": U + "/"},
                  {"@type": "ListItem", "position": 2, "name": c['short'], "item": f"{U}/collections/{c['slug']}/index.html"},
                  {"@type": "ListItem", "position": 3, "name": p['title']}]}]
        write(page_url(p), shell(f"{p['title']} ({p['date']}) – Colorized Photo | {c['short']}", f"Colorized photograph: {desc}",
                                 page_url(p), body, ld, f"{U}/{img(p)}", 1, 'coll'))

# ---------------------------------------------------------------- collection pages
for c in C:
    up = '../../'
    keys = list(dict.fromkeys(filt(p) for p in c['photos']))
    filters = '<li class="active" data-filter="*">All</li>' + ''.join(f'<li data-filter=".{k}">{FILTER_NAMES[k]}</li>' for k in keys)
    facts = ''.join(f'<li>{E(f)}</li>' for f in c['facts'])
    body = breadcrumb(c['title'], c['description'], [('Home', f'{up}index.html'), (c['short'], '')], c['photos'][min(3, len(c['photos']) - 1)], up) + f"""
<section class="services spad"><div class="container"><div class="row">
<div class="col-lg-5"><div class="services__title"><div class="section-title"><span>Key facts</span><h2>{len(c['photos'])} photographs</h2></div>
<p>Every photograph has its own page with the date, the place, the people identified, the original archive record and the minute of the documentary where its story is told.</p>
<a href="{S['youtube_subscribe']}" class="primary-btn" rel="noopener">Subscribe on YouTube</a></div></div>
<div class="col-lg-7 blog__details__text"><ul class="facts">{facts}</ul></div>
</div></div></section>
<div class="wire"></div>
<section class="latest spad"><div class="container"><div class="row"><div class="col-lg-12"><div class="section-title center-title"><span>Watch</span><h2>The documentaries</h2></div></div></div>
{video_slider(c['videos'], up)}</div></section>
<div class="wire"></div>{(f'''<section class="portfolio spad" id="film"><div class="container"><div class="row"><div class="col-lg-12"><div class="section-title center-title"><span>Restored film</span><h2>The 1945 film, in color</h2>
<p style="color:#adadad;max-width:760px;margin:12px auto 0">{len(c['clips'])} clips of the original black and white film, restored and colorized frame by frame. Each clip links to the original archive film and to the minute of the documentary where it appears.</p></div></div></div>
<div class="row">{''.join(clip_card(k, up) for k in c['clips'])}</div></div></section><div class="wire"></div>''' if c['clips'] else '')}
<section class="portfolio spad"><div class="container">
<div class="row"><div class="col-lg-12"><ul class="portfolio__filter">{filters}</ul></div></div>
<div class="row portfolio__gallery">{''.join(portfolio_item(p, up) for p in c['photos'])}</div>
</div></section>"""
    ld = [ORG, {"@type": "CollectionPage", "name": c['title'], "description": c['description'], "url": f"{U}/collections/{c['slug']}/index.html",
                "isPartOf": {"@type": "WebSite", "name": S['name'], "url": U + "/"},
                "mainEntity": {"@type": "ImageGallery", "name": c['title'], "numberOfItems": len(c['photos']),
                               "associatedMedia": [{"@type": "ImageObject", "contentUrl": f"{U}/{img(p)}", "name": p['title'], "url": f"{U}/{page_url(p)}"} for p in c['photos']]}},
          *[video_ld(v) for v in c['videos']], *[clip_ld(k) for k in c['clips']]]
    write(f"collections/{c['slug']}/index.html", shell(f"{c['title']} | {S['brand']}", c['description'][:160],
                                                       f"collections/{c['slug']}/index.html", body, ld, f"{U}/{img(c['photos'][0])}", 2, 'coll'))
    rows = '\n'.join(f"| [![{p['title']}](../../{thumb(p)})]({U}/{page_url(p)}) | **{p['title']}**<br>{p['date']} · {p['place']}<br>{p['caption'][:220]}{'…' if len(p['caption']) > 220 else ''}<br>[Photo page]({U}/{page_url(p)}) · [Full resolution](../../{img(p)})"
                     + (f" · [Original]({p['original']['url']})" if p['original']['url'] else '')
                     + ''.join(f" · [▶ Video{(' ' + ts(v['t'])) if v['t'] else ''}]({yt(v['id'], v['t'])})" for v in p['videos'][:1]) + ' |' for p in c['photos'])
    write(f"collections/{c['slug']}/README.md", f"""# {c['title']}

{c['description']}

**[▶ Subscribe to Before the Number on YouTube]({S['youtube_subscribe']})** · **[Browse this collection as a website]({U}/collections/{c['slug']}/index.html)**

## Key facts
""" + '\n'.join(f'- {f}' for f in c['facts']) + """

## Documentaries
""" + '\n'.join(f"- [{V[v]['title']}]({yt(v)})" for v in c['videos']) + f"""

{chr(10).join(['## Restored film in color (' + str(len(c['clips'])) + ' clips)', '', '| Clip | Details |', '|---|---|'] + [f"| [![{k['title']}](../../{k['poster']})](../../{k['file']}) | **{k['title']}**<br>{k['date']} · {k['place']}<br>Original: [{k['original']['film']}]({k['original']['url']}), public domain<br>[MP4](../../{k['file']})" + ''.join(f" · [▶ Documentary {ts(v['t'])}]({yt(v['id'], v['t'])})" for v in k['videos'][:1]) + ' |' for k in c['clips']] + ['', '']) if c['clips'] else ''}## Photographs ({len(c['photos'])})

| Photo | Details |
|---|---|
{rows}

Colorization is an interpretation and may not be historically exact. Credits and rights: [rights](../../RIGHTS.md).
""")

# ---------------------------------------------------------------- home page
FAQ = [("What is the Before the Number colorized photo archive?",
        f"It is an open online archive of {len(P)} historical photographs of the Holocaust and World War II, restored and colorized by the YouTube channel {S['brand']}. Every photograph has its date, place, people identified, original archive source and the story behind it."),
       ("Are these photographs real?",
        "Yes. Every image starts from a real historical photograph held by an archive such as the United States Holocaust Memorial Museum or Yad Vashem. Only the color was added. Because colorization is an interpretation, colors and some small details may not be exact; the original record is linked on each page."),
       ("What is the Höcker Album?",
        "A private photo album kept by SS officer Karl Höcker, adjutant to the commandant of Auschwitz, with 116 photographs taken between June 1944 and January 1945. It shows the SS staff of Auschwitz at leisure, including Josef Mengele, Rudolf Höss and Josef Kramer. It was donated to the United States Holocaust Memorial Museum in 2007."),
       ("Are there real photos of Josef Mengele at Auschwitz?",
        "Yes. The Höcker Album contains the first authenticated photographs of Josef Mengele at Auschwitz, taken at the Solahütte SS retreat in the summer of 1944. They are in the Höcker Album collection of this archive."),
       ("Can I use these colorized photos?",
        f"You may share them for education and remembrance with the credit \"{CREDIT_LINE}\" and the original source shown on each page. The original photographs belong to the archives credited; check their terms before any commercial use."),
       ("Where can I watch the documentaries?",
        f"On the YouTube channel {S['brand']}: {S['youtube']}. Each photo page links to the exact minute where its story is told."),
       ("Is there color film of the Holocaust?",
        f"Very little. A few U.S. Army cameramen shot Kodachrome color film in 1945. Almost all the film of the camps is black and white; this archive includes {len(CL)} clips of the 1945 U.S. Army film of Buchenwald and Ohrdruf, restored and colorized frame by frame, each linked to the original film in the U.S. National Archives."),
       ("What are the Before the Number books?",
        "A series of true stories of Auschwitz prisoners, each named after a prisoner number, available on Amazon in several languages.")]
SLIDES = [('BL-022', 'Buchenwald · April 1945', 'The liberation of Buchenwald, restored in color', 'collections/buchenwald-liberation/index.html#film', 'Watch the restored film'),
          ('HA-037', 'The Höcker Album · 1944', 'The SS photo album from Auschwitz, in color', 'collections/hoecker-album/index.html', 'See the 68 photographs'),
          ('AC-04', 'Auschwitz-Birkenau · May 1944', 'Auschwitz in color: 17 real photographs', 'collections/auschwitz-in-color/index.html', 'See the collection'),
          ('HA-010', f'{len(P)} colorized photographs', 'WW2 in color: the faces behind the numbers', S['youtube_subscribe'], 'Subscribe on YouTube')]
slides = ''.join(f"""<div class="hero__item set-bg" data-setbg="{img(PID[k])}"><div class="container"><div class="row"><div class="col-lg-7"><div class="hero__text">
<span>{E(sp)}</span>{'<h1>' if n == 0 else '<h2>'}{E(h)}{'</h1>' if n == 0 else '</h2>'}<a href="{u}" class="primary-btn">{E(b)}</a></div></div></div></div></div>""" for n, (k, sp, h, u, b) in enumerate(SLIDES))
WORK = ['HA-011', 'HA-041', 'AC-06', 'HA-130', 'AC-09', 'HA-089', 'HA-098']
SIZE = ['wide__item', 'small__item', 'small__item', 'large__item', 'small__item', 'small__item', 'wide__item']
work = ''.join(f"""<div class="work__item {sz}">{bg_img(PID[k], '')}{play(PID[k])}<div class="work__item__hover"><h4><a href="{page_url(PID[k])}">{E(PID[k]['title'][:60])}</a></h4><ul><li>{E(PID[k]['date'])}</li><li>{E(COLL[PID[k]['collection']]['short'])}</li></ul></div></div>""" for k, sz in zip(WORK, SIZE))
REL = [b for b in B if not b.get('status')]
def book_card(b):
    soon = b.get('status')
    cover = os.path.exists(os.path.join(R, 'assets', 'books', b['number'] + '.jpg')) and not soon
    pic = (f'<img src="assets/books/{b["number"]}.jpg" alt="Before the Number #{b["n"]}: {E(b["number"])}, {E(b["person"])}" loading="lazy">' if cover
           else f'<div class="book-noimg">{E(b["number"])}{"<small>Coming soon</small>" if soon else ""}</div>')
    href = S['youtube_subscribe'] if soon else S['amazon_series']['English (amazon.com)']
    return f"""<div class="col-lg-3 col-md-4 col-sm-6"><a class="book-item d-block" href="{href}" rel="noopener">{pic}
<h5>#{b['n']} · {E(b['number'])}{' · coming soon' if soon else ''}</h5><p>{E(b['person'])}: {E(b['about'])}</p></a></div>"""
books = ''.join(book_card(b) for b in B)
amz = ' · '.join(f'<a href="{v}" rel="noopener">{E(k)}</a>' for k, v in S['amazon_series'].items())
SERV = [('fa-camera-retro', 'Real photographs', 'Every image starts from an archival photograph: the Auschwitz Album, the Höcker Album, Soviet liberation photos and Allied aerial reconnaissance.'),
        ('fa-paint-brush', 'Colorized with care', 'Color is added with digital restoration tools and checked against the caption, the date and the place. It is an interpretation, never a replacement for the original.'),
        ('fa-film', 'The story behind each one', 'Each photo links to the exact minute of the Before the Number documentary where its story is told.'),
        ('fa-archive', 'Open and citable', 'Dates, places, people and original sources for every image, in pages, JSON and CSV, ready to cite.')]
serv = ''.join(f'<div class="col-lg-6 col-md-6 col-sm-6"><div class="services__item"><i class="fa {i}"></i><h4>{E(t)}</h4><p>{E(d)}</p></div></div>' for i, t, d in SERV)
counts = [('fa-camera', len(P), 'Colorized photos'), ('fa-film', len(CL), 'Restored film clips'), ('fa-youtube-play', len(V), 'Documentaries'), ('fa-book', len(REL), 'Books')]
counter = ''.join(f'<div class="col-lg-3 col-md-6 col-sm-6"><div class="counter__item{cls}"><div class="counter__item__text"><i class="fa {i}"></i><h2 class="counter_num">{n}</h2><p>{E(t)}</p></div></div></div>'
                  for (i, n, t), cls in zip(counts, ['', ' second__item', ' third__item', ' four__item']))
body = f"""<section class="hero"><div class="hero__slider owl-carousel">{slides}</div></section>
<section class="services spad"><div class="container"><div class="row">
<div class="col-lg-4"><div class="services__title"><div class="section-title"><span>The archive</span><h2>History in color</h2></div>
<p>{E(S['tagline'])}</p><a href="#collections" class="primary-btn">Browse the collections</a></div></div>
<div class="col-lg-8"><div class="row">{serv}</div></div>
</div></div></section>
<section class="work"><div class="work__gallery"><div class="grid-sizer"></div>{work}</div></section>
<section class="counter"><div class="container"><div class="counter__content"><div class="row">{counter}</div></div></div></section>
<section class="portfolio spad" id="collections"><div class="container">
<div class="row"><div class="col-lg-12"><div class="section-title center-title"><span>Collections</span><h2>Browse the archive</h2></div></div></div>
<div class="row">{''.join(f'''<div class="col-lg-6"><div class="portfolio__item"><div class="portfolio__item__video" style="height:330px"><a href="collections/{c['slug']}/index.html">{bg_img(c['photos'][0], '')}</a></div>
<div class="portfolio__item__text"><span class="file-tag">{len(c['photos'])} photos{(' · ' + str(len(c['clips'])) + ' film clips') if c['clips'] else ''}</span><h4><a href="collections/{c['slug']}/index.html">{E(c['title'])}</a></h4><p style="color:#adadad">{E(c['description'])}</p></div></div></div>''' for c in C)}</div>
</div></section>
<div class="wire"></div>
<section class="latest spad" id="documentaries"><div class="container"><div class="row"><div class="col-lg-12"><div class="section-title center-title"><span>On YouTube</span><h2>The documentaries</h2></div></div></div>
{video_slider(list(V), '')}</div></section>
<div class="wire"></div>
<section class="team spad" id="books" style="background:#0b001c"><div class="container">
<div class="row"><div class="col-lg-12"><div class="section-title team__title"><span>True stories of Auschwitz prisoners</span><h2>The Before the Number books</h2></div></div></div>
<div class="row justify-content-center">{books}</div>
<p class="text-center" style="color:#adadad">On Amazon: {amz}</p></div></section>
<section class="spad faq"><div class="container"><div class="row d-flex justify-content-center"><div class="col-lg-9">
<div class="section-title center-title"><span>Questions</span><h2>Frequently asked questions</h2></div>
{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)}
</div></div></div></section>"""
ld = [ORG, {"@type": "WebSite", "@id": U + "/#site", "name": S['name'], "url": U + "/", "description": S['tagline'], "publisher": {"@id": U + "/#org"}, "inLanguage": "en"},
      {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
      {"@type": "BookSeries", "name": "Before the Number", "author": {"@type": "Person", "name": S['author']}, "url": S['amazon_series']['English (amazon.com)'],
       "hasPart": [{"@type": "Book", "name": f"{b['number']} – {b['person']}", "position": b['n'], "about": b['about']} for b in REL]},
      *[video_ld(v) for v in V]]
write('index.html', shell(f"WW2 in Color: {len(P)} Real Holocaust Photos Colorized | {S['brand']}", S['tagline'], '', body, ld, None, 0, 'home'))

# ---------------------------------------------------------------- rights page
rights_md = f"""# Credits and rights

**Colorized versions:** created by {S['brand']} ({S['author']}) with digital restoration and colorization, 2026.
**Original photographs:** belong to the archives credited on each photo page:

- **Höcker Album** — United States Holocaust Memorial Museum (USHMM), courtesy of Anonymous Donor. The museum states copyright over these photographs; see each original record linked on the photo pages.
- **Auschwitz Album** (May 1944) — Yad Vashem. Public domain.
- **Liberation photographs** (1945) — Soviet army photographers. Public domain.
- **Aerial reconnaissance** (1944–1945) — Allied air forces, U.S. National Archives. Public domain.

## How to credit
> {CREDIT_LINE}. Original: [archive shown on the photo page].

You may share the colorized images for education, journalism and remembrance with this credit and a link to the photo page. Do not present them as unaltered originals. For commercial use, check the terms of the original archive first.

## Accuracy
Colorization is an interpretation. Colors and some small details may not be historically exact. For research, cite the original photograph.

## Website template
Design based on the Videograph template by Colorlib (colorlib.com), licensed under CC BY 3.0.

Corrections are welcome: open an issue on [GitHub]({S['repo_url']}/issues).
"""
write('RIGHTS.md', rights_md)
def md2html(md):
    out = []
    for blk in md.strip().split('\n\n'):
        blk = E(blk)
        blk = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', blk); blk = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', blk)
        if blk.startswith('# '): continue
        elif blk.startswith('## '): out.append(f'<h2>{blk[3:]}</h2>')
        elif blk.startswith('- '): out.append('<ul>' + ''.join(f'<li>{l[2:]}</li>' for l in blk.split('\n')) + '</ul>')
        elif blk.startswith('&gt; '): out.append(f'<blockquote>{blk[5:]}</blockquote>')
        else: out.append(f'<p>{blk.replace(chr(10), "<br>")}</p>')
    return '\n'.join(out)
write('rights.html', shell(f"Credits and rights | {S['name']}", "How to credit and reuse the colorized photographs of the Before the Number archive.", 'rights.html',
                           breadcrumb('Credits and rights', '', [('Home', 'index.html'), ('Credits', '')], PID.get('AC-16', P[0]), '') +
                           f'<section class="spad"><div class="container"><div class="row d-flex justify-content-center"><div class="col-lg-9 text-page">{md2html(rights_md)}</div></div></div></section>',
                           [ORG], None, 0, 'rights'))

# ---------------------------------------------------------------- README (GitHub)
def gallery_md(ps, cols=4):
    cells = [f"[![{p['title']}]({thumb(p)})]({U}/{page_url(p)})<br><sub>{p['title'][:70]}</sub>" for p in ps]
    rows = ['| ' + ' | '.join(cells[i:i + cols] + [''] * (cols - len(cells[i:i + cols]))) + ' |' for i in range(0, len(cells), cols)]
    return '| ' + ' | '.join([' '] * cols) + ' |\n|' + '---|' * cols + '\n' + '\n'.join(rows)
readme = f"""<p align="center"><img src="assets/og-image.jpg" alt="WW2 in Color: colorized Holocaust photographs by Before the Number" width="100%"></p>

# WW2 in Color: {len(P)} Real Holocaust and World War II Photographs, Colorized

**{S['tagline']}**

Created by **[{S['brand']}]({S['youtube']})** — the history channel about the people behind the prisoner numbers of Auschwitz.

[![Subscribe on YouTube](https://img.shields.io/badge/YouTube-Subscribe%20to%20Before%20the%20Number-red?style=for-the-badge&logo=youtube)]({S['youtube_subscribe']})
[![Books on Amazon](https://img.shields.io/badge/Amazon-Before%20the%20Number%20books-orange?style=for-the-badge&logo=amazon)]({S['amazon_series']['English (amazon.com)']})
[![Website](https://img.shields.io/badge/Browse-the%20archive%20website-black?style=for-the-badge)]({U}/)

| {len(P)} colorized photos | {len(C)} collections | {len(V)} documentaries | {len(REL)} books |
|:---:|:---:|:---:|:---:|

## Watch the documentaries

""" + '\n'.join(f"- ▶ **[{V[v]['title']}]({yt(v)})** — {V[v]['description']}" for v in V) + """

## Collections
""" + ''.join(f"""
### [{c['title']}](collections/{c['slug']}/README.md)

{c['description']}

""" + '\n'.join(f'- {f}' for f in c['facts']) + f"""

{gallery_md(c['photos'][:12])}

**[See all {len(c['photos'])} photos →](collections/{c['slug']}/README.md)** · [Website version]({U}/collections/{c['slug']}/index.html)
""" for c in C) + f"""
## The Before the Number books

True stories of Auschwitz prisoners, told in the first person, each named after a prisoner number:

""" + '\n'.join(f"{b['n']}. **{b['number']}** — {b['person']}: {b['about']}" + (' *(coming soon)*' if b.get('status') else '') for b in B) + f"""

Available on Amazon: """ + ' · '.join(f'[{k}]({v})' for k, v in S['amazon_series'].items()) + """

## Frequently asked questions

""" + '\n\n'.join(f"**{q}**  \n{a}" for q, a in FAQ) + f"""

## How the photographs are colorized

Each picture starts from a scan of a historical photograph held by an archive. Color is added with digital restoration tools and reviewed against the original caption, date and place. Colorization is an interpretation, not a measurement: for research, always cite the original photograph linked on each photo page.

## Use, credit and citation

Credit: **"{CREDIT_LINE}. Original: [archive]."** Full details in [RIGHTS.md](RIGHTS.md). To cite the archive, use [CITATION.cff](CITATION.cff).

Machine-readable catalog: [catalog/photos.json](catalog/photos.json) · [catalog/photos.csv](catalog/photos.csv) · [llms.txt](llms.txt)

## Repository structure

```
images/<collection>/<slug>.jpg     full-resolution colorized photographs
thumbs/<collection>/<slug>.webp    thumbnails for the website
catalog/*.json                     the archive data (edit these)
photos/, collections/, index.html  website generated for GitHub Pages
tools/build_site.py                rebuilds pages, READMEs, sitemap, llms.txt
tools/add_photos.py                imports a new folder of colorized photos
```

How to add new photos: [WORKFLOW.md](WORKFLOW.md).

---
**[▶ Subscribe to Before the Number]({S['youtube_subscribe']})** — every number was once a name.
"""
write('README.md', readme)

# ---------------------------------------------------------------- csv, sitemap, robots, llms
with open(os.path.join(R, 'catalog', 'photos.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['id', 'collection', 'title', 'date', 'place', 'people', 'caption', 'image', 'page', 'original_archive', 'original_id', 'original_url', 'video'])
    for p in P:
        w.writerow([p['id'], p['collection'], p['title'], p['date'], p['place'], '; '.join(p['people']), p['caption'], f"{U}/{img(p)}", f"{U}/{page_url(p)}",
                    p['original']['archive'], p['original']['id'], p['original']['url'], yt(p['videos'][0]['id'], p['videos'][0]['t']) if p['videos'] else ''])
urls = [('', None), ('rights.html', None)] + [(f"collections/{c['slug']}/index.html", None) for c in C] + [(page_url(p), p) for p in P]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">']
def vsm(k): return (f"<video:video><video:thumbnail_loc>{U}/{k['poster']}</video:thumbnail_loc><video:title>{E(k['title'] + ' (' + k['date'] + '), restored film in color')}</video:title>"
                    f"<video:description>{E((k['story'] or k['title'])[:1900])}</video:description><video:content_loc>{U}/{k['file']}</video:content_loc><video:duration>{int(round(k['duration']))}</video:duration></video:video>")
for u, p in urls:
    cc = next((c for c in C if u == f"collections/{c['slug']}/index.html"), None)
    sm.append(f'<url><loc>{U}/{u}</loc><lastmod>{TODAY}</lastmod>' + (f'<image:image><image:loc>{U}/{img(p)}</image:loc></image:image>' if p else '') + (''.join(vsm(k) for k in cc['clips']) if cc else '') + '</url>')
write('sitemap.xml', '\n'.join(sm + ['</urlset>']) + '\n')
write('robots.txt', f"User-agent: *\nAllow: /\n\nSitemap: {U}/sitemap.xml\n")
llms = f"""# {S['name']}

> {S['tagline']} {len(P)} historical photographs of Auschwitz and the Holocaust, restored and colorized by the YouTube channel {S['brand']} ({S['youtube']}). Each photograph has a date, place, people identified, the original archive source and the story behind it.

Credit format: "{CREDIT_LINE}. Original: [archive]."
Author: {S['author']} ({S['brand']}). Books: the Before the Number series on Amazon ({S['amazon_series']['English (amazon.com)']}).

## Collections
""" + '\n'.join(f"- [{c['title']}]({U}/collections/{c['slug']}/index.html): {c['description']}" for c in C) + """

## Documentaries (YouTube)
""" + '\n'.join(f"- [{V[v]['title']}]({yt(v)}): {V[v]['description']}" for v in V) + """

## Restored film in color
""" + '\n'.join(f"- [{k['title']} ({k['date']})]({U}/{k['file']}): {k['original']['film']}, restored and colorized frame by frame." for k in CL) + """

## Books
""" + '\n'.join(f"- Before the Number #{b['n']}, {b['number']}: {b['person']}, {b['about']}." + (' (coming soon)' if b.get('status') else '') for b in B) + f"""

## Data
- [Full text of every photo]({U}/llms-full.txt)
- [Catalog JSON]({S['repo_url']}/blob/main/catalog/photos.json)
- [Credits and rights]({U}/rights.html)
"""
write('llms.txt', llms)
full = [llms, '\n## Photographs\n']
for p in P:
    full.append(f"### {p['id']}: {p['title']}\n- Date: {p['date']}\n- Place: {p['place']}\n- People: {', '.join(p['people']) or 'not identified'}\n- Collection: {COLL[p['collection']]['title']}\n- Page: {U}/{page_url(p)}\n- Image: {U}/{img(p)}\n- Original: {p['original']['archive']} {p['original']['id']} {p['original']['url']}\n"
                + ''.join(f"- Video: {v['title']} {yt(v['id'], v['t'])}\n" for v in p['videos']) + f"\n{p['caption']}\n" + (f"\n{p['story']}\n" if p['story'] else '') + '\n')
write('llms-full.txt', ''.join(full))
print('built', len(P), 'photos,', len(C), 'collections')
