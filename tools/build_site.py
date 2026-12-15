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

# ---------------------------------------------------------------- html shell
def shell(title, desc, path, body, ld, image=None, depth=0):
    up = '../' * depth
    image = image or f"{U}/assets/og-image.jpg"
    canon = f"{U}/{path}" if path else f"{U}/"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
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
<link rel="stylesheet" href="{up}assets/style.css">
<link rel="alternate" type="text/plain" title="llms.txt" href="{up}llms.txt">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False)}</script>
</head>
<body>
<header class="top"><a class="brand" href="{up}index.html">BEFORE THE NUMBER <span>· WW2 in Color</span></a>
<nav><a href="{up}collections/auschwitz-in-color/index.html">Auschwitz in Color</a><a href="{up}collections/hoecker-album/index.html">Höcker Album</a><a href="{up}rights.html">Credits &amp; rights</a>
<a class="sub" href="{S['youtube_subscribe']}" rel="noopener">▶ Subscribe on YouTube</a></nav></header>
<main>
{body}
</main>
<footer>
<div class="cta"><p><strong>Every number was once a name.</strong> New colorized photos and documentaries every week.</p>
<a class="btn" href="{S['youtube_subscribe']}" rel="noopener">▶ Subscribe to Before the Number</a>
<a class="btn ghost" href="{S['amazon_series']['English (amazon.com)']}" rel="noopener">📚 Read the books on Amazon</a></div>
<p class="small">© {datetime.date.today().year} {E(S['brand'])} · {E(S['author'])}. Colorizations by {E(S['brand'])}; original photographs belong to the archives credited on each page. Colorization is an interpretation made with AI assistance and may not be historically exact. <a href="{up}rights.html">Credits &amp; rights</a> · <a href="{S['repo_url']}">Source on GitHub</a></p>
</footer>
</body>
</html>
"""

def card(p, up=''):
    return (f'<a class="card" href="{up}{page_url(p)}"><img src="{up}{thumb(p)}" alt="{E(alt(p))}" loading="lazy" '
            f'width="{min(720, p["width"])}" height="{int(min(720, p["width"]) * p["height"] / p["width"])}"><span>{E(p["title"])}<em>{E(p["date"])}</em></span></a>')
def video_cards(ids, up=''):
    return '<div class="videos">' + ''.join(
        f'<a class="video" href="{yt(v)}" rel="noopener"><img src="{ytthumb(v)}" alt="{E(V[v]["title"])}" loading="lazy" width="480" height="360"><span>▶ {E(V[v]["title"])}</span></a>'
        for v in ids) + '</div>'

# ---------------------------------------------------------------- photo pages
for c in C:
    ph = c['photos']
    for i, p in enumerate(ph):
        prev, nxt = ph[i - 1], ph[(i + 1) % len(ph)]
        vids = ''.join(f'<li><a href="{yt(v["id"], v["t"])}" rel="noopener">▶ Watch the story{(" at " + ts(v["t"])) if v["t"] else ""}: {E(v["title"])}</a></li>' for v in p['videos'])
        o = p['original']
        orig = E(o['archive']) + (f' · {E(o["id"])}' if o['id'] else '') + (f' · <a href="{E(o["url"])}" rel="noopener">original record</a>' if o['url'] else '')
        people = ', '.join(E(x) for x in p['people']) or '—'
        desc = (p['caption'][:150] + '…') if len(p['caption']) > 155 else p['caption']
        body = f"""<nav class="crumbs"><a href="../index.html">Archive</a> › <a href="../collections/{c['slug']}/index.html">{E(c['short'])}</a> › {E(p['id'])}</nav>
<article class="photo">
<h1>{E(p['title'])} <small>(colorized)</small></h1>
<figure><a href="../{img(p)}"><img src="../{img(p)}" alt="{E(alt(p))}" width="{p['width']}" height="{p['height']}"></a>
<figcaption>{E(p['place'])} · {E(p['date'])} · {E(CREDIT_LINE)}</figcaption></figure>
<div class="cols"><div>
<h2>What the photograph shows</h2><p>{E(p['caption'])}</p>
{f"<h2>The story</h2><p>{E(p['story'])}</p>" if p['story'] else ''}
<ul class="watch">{vids}</ul>
</div><aside>
<dl><dt>Archive ID</dt><dd>{E(p['id'])}</dd><dt>Date</dt><dd>{E(p['date'])}</dd><dt>Place</dt><dd>{E(p['place'])}</dd>
<dt>People identified</dt><dd>{people}</dd><dt>Original photograph</dt><dd>{orig}</dd>
<dt>Colorization</dt><dd>AI-assisted colorization by {E(S['brand'])}, 2026</dd>
<dt>Full resolution</dt><dd><a href="../{img(p)}">{p['width']} × {p['height']} px JPEG</a></dd>
<dt>How to credit</dt><dd>"{E(CREDIT_LINE)}. Original: {E(o['credit'])}."</dd></dl>
</aside></div>
<p class="pn"><a href="{prev['slug']}.html">← {E(prev['title'][:60])}</a><a href="{nxt['slug']}.html">{E(nxt['title'][:60])} →</a></p>
</article>"""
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
                                 page_url(p), body, ld, f"{U}/{img(p)}", 1))

# ---------------------------------------------------------------- collection pages
for c in C:
    facts = ''.join(f'<li>{E(f)}</li>' for f in c['facts'])
    body = f"""<nav class="crumbs"><a href="../../index.html">Archive</a> › {E(c['short'])}</nav>
<section class="intro"><h1>{E(c['title'])}</h1><p class="lead">{E(c['description'])}</p>
<h2>Key facts</h2><ul class="facts">{facts}</ul>
<h2>Watch the documentaries</h2>{video_cards(c['videos'], '../../')}</section>
<h2>All {len(c['photos'])} photographs</h2>
<div class="grid">{''.join(card(p, '../../') for p in c['photos'])}</div>"""
    ld = [ORG, {"@type": "CollectionPage", "name": c['title'], "description": c['description'], "url": f"{U}/collections/{c['slug']}/index.html",
                "isPartOf": {"@type": "WebSite", "name": S['name'], "url": U + "/"},
                "mainEntity": {"@type": "ImageGallery", "name": c['title'], "numberOfItems": len(c['photos']),
                               "associatedMedia": [{"@type": "ImageObject", "contentUrl": f"{U}/{img(p)}", "name": p['title'], "url": f"{U}/{page_url(p)}"} for p in c['photos']]}},
          *[video_ld(v) for v in c['videos']]]
    write(f"collections/{c['slug']}/index.html", shell(f"{c['title']} | {S['brand']}", c['description'][:160],
                                                       f"collections/{c['slug']}/index.html", body, ld, f"{U}/{img(c['photos'][0])}", 2))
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

## Photographs ({len(c['photos'])})

| Photo | Details |
|---|---|
{rows}

Colorization is an interpretation made with AI assistance and may not be historically exact. Credits and rights: [rights](../../RIGHTS.md).
""")

# ---------------------------------------------------------------- home page
FAQ = [("What is the Before the Number colorized photo archive?",
        f"It is an open online archive of {len(P)} historical photographs of the Holocaust and World War II, colorized with AI assistance by the YouTube channel {S['brand']}. Every photograph has its date, place, people identified, original archive source and the story behind it."),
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
       ("What are the Before the Number books?",
        "A series of true stories of Auschwitz prisoners, each named after a prisoner number, available on Amazon in several languages.")]
books_html = ''.join(f"<li><strong>#{b['n']} · {E(b['number'])}</strong> — {E(b['person'])}: {E(b['about'])}</li>" for b in B)
amz = ' · '.join(f'<a href="{v}" rel="noopener">{E(k)}</a>' for k, v in S['amazon_series'].items())
colls = ''.join(f"""<a class="coll" href="collections/{c['slug']}/index.html"><img src="{thumb(c['photos'][0])}" alt="{E(c['title'])}" loading="lazy"><span><strong>{E(c['title'])}</strong>{E(c['description'][:190])}… <em>{len(c['photos'])} photos →</em></span></a>""" for c in C)
body = f"""<section class="hero"><h1>WW2 in Color: {len(P)} Real Holocaust Photographs, Colorized</h1>
<p class="lead">{E(S['tagline'])} Created by <strong>{E(S['brand'])}</strong>, the history channel about the people behind the prisoner numbers.</p>
<p><a class="btn" href="{S['youtube_subscribe']}" rel="noopener">▶ Subscribe on YouTube</a> <a class="btn ghost" href="#collections">Browse the archive</a></p>
<p class="stats"><span><b>{len(P)}</b> colorized photos</span><span><b>{len(C)}</b> collections</span><span><b>{len(V)}</b> documentaries</span><span><b>{len(B)}</b> books</span></p></section>
<h2 id="collections">Collections</h2><div class="colls">{colls}</div>
<h2>Documentaries</h2>{video_cards(list(V))}
<h2>From the archive</h2><div class="grid">{''.join(card(p) for p in P[::-1][:24])}</div>
<section class="books"><h2>The Before the Number books</h2><p>True stories of Auschwitz prisoners, told in the first person, each named after a prisoner number:</p><ul>{books_html}</ul><p>On Amazon: {amz}</p></section>
<section class="method"><h2>How the photographs are colorized</h2><p>Each picture starts from a scan of a historical photograph held by an archive. Color is added with AI-assisted tools and reviewed by hand against the original caption, the date and the place. Colorization is an interpretation: uniforms, skin tones and skies are plausible reconstructions, not measurements. For research, always cite the original photograph, which is linked on every page.</p></section>
<section class="faq"><h2>Frequently asked questions</h2>{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)}</section>"""
ld = [ORG, {"@type": "WebSite", "@id": U + "/#site", "name": S['name'], "url": U + "/", "description": S['tagline'], "publisher": {"@id": U + "/#org"}, "inLanguage": "en"},
      {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
      {"@type": "BookSeries", "name": "Before the Number", "author": {"@type": "Person", "name": S['author']}, "url": S['amazon_series']['English (amazon.com)'],
       "hasPart": [{"@type": "Book", "name": f"{b['number']} – {b['person']}", "position": b['n'], "about": b['about']} for b in B]},
      *[video_ld(v) for v in V]]
write('index.html', shell(f"WW2 in Color: {len(P)} Real Holocaust Photos Colorized | {S['brand']}", S['tagline'], '', body, ld))

# ---------------------------------------------------------------- rights page
rights_md = f"""# Credits and rights

**Colorized versions:** created by {S['brand']} ({S['author']}) with AI-assisted colorization, 2026.
**Original photographs:** belong to the archives credited on each photo page:

- **Höcker Album** — United States Holocaust Memorial Museum (USHMM), courtesy of Anonymous Donor. The museum states copyright over these photographs; see each original record linked on the photo pages.
- **Auschwitz Album** (May 1944) — Yad Vashem. Public domain.
- **Liberation photographs** (1945) — Soviet army photographers. Public domain.
- **Aerial reconnaissance** (1944–1945) — Allied air forces, U.S. National Archives. Public domain.

## How to credit
> {CREDIT_LINE}. Original: [archive shown on the photo page].

You may share the colorized images for education, journalism and remembrance with this credit and a link to the photo page. Do not present them as unaltered originals. For commercial use, check the terms of the original archive first.

## Accuracy
Colorization is an interpretation made with AI assistance. Colors and some small details may not be historically exact. For research, cite the original photograph.

Corrections are welcome: open an issue on [GitHub]({S['repo_url']}/issues).
"""
write('RIGHTS.md', rights_md)
def md2html(md):
    out = []
    for blk in md.strip().split('\n\n'):
        blk = E(blk)
        blk = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', blk); blk = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', blk)
        if blk.startswith('# '): out.append(f'<h1>{blk[2:]}</h1>')
        elif blk.startswith('## '): out.append(f'<h2>{blk[3:]}</h2>')
        elif blk.startswith('- '): out.append('<ul>' + ''.join(f'<li>{l[2:]}</li>' for l in blk.split('\n')) + '</ul>')
        elif blk.startswith('&gt; '): out.append(f'<blockquote>{blk[5:]}</blockquote>')
        else: out.append(f'<p>{blk.replace(chr(10), "<br>")}</p>')
    return '\n'.join(out)
write('rights.html', shell(f"Credits and rights | {S['name']}", "How to credit and reuse the colorized photographs of the Before the Number archive.", 'rights.html',
                           f'<article class="text">{md2html(rights_md)}</article>', [ORG]))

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

| {len(P)} colorized photos | {len(C)} collections | {len(V)} documentaries | {len(B)} books |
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

""" + '\n'.join(f"{b['n']}. **{b['number']}** — {b['person']}: {b['about']}" for b in B) + f"""

Available on Amazon: """ + ' · '.join(f'[{k}]({v})' for k, v in S['amazon_series'].items()) + """

## Frequently asked questions

""" + '\n\n'.join(f"**{q}**  \n{a}" for q, a in FAQ) + f"""

## How the photographs are colorized

Each picture starts from a scan of a historical photograph held by an archive. Color is added with AI-assisted tools and reviewed against the original caption, date and place. Colorization is an interpretation, not a measurement: for research, always cite the original photograph linked on each photo page.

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
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
for u, p in urls:
    sm.append(f'<url><loc>{U}/{u}</loc><lastmod>{TODAY}</lastmod>' + (f'<image:image><image:loc>{U}/{img(p)}</image:loc></image:image>' if p else '') + '</url>')
write('sitemap.xml', '\n'.join(sm + ['</urlset>']) + '\n')
write('robots.txt', f"User-agent: *\nAllow: /\n\nSitemap: {U}/sitemap.xml\n")
llms = f"""# {S['name']}

> {S['tagline']} {len(P)} historical photographs of Auschwitz and the Holocaust, colorized with AI assistance by the YouTube channel {S['brand']} ({S['youtube']}). Each photograph has a date, place, people identified, the original archive source and the story behind it.

Credit format: "{CREDIT_LINE}. Original: [archive]."
Author: {S['author']} ({S['brand']}). Books: the Before the Number series on Amazon ({S['amazon_series']['English (amazon.com)']}).

## Collections
""" + '\n'.join(f"- [{c['title']}]({U}/collections/{c['slug']}/index.html): {c['description']}" for c in C) + """

## Documentaries (YouTube)
""" + '\n'.join(f"- [{V[v]['title']}]({yt(v)}): {V[v]['description']}" for v in V) + """

## Books
""" + '\n'.join(f"- Before the Number #{b['n']}, {b['number']}: {b['person']}, {b['about']}." for b in B) + f"""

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
