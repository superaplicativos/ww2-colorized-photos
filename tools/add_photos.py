"""Import a folder of new colorized photos into a collection.

    python tools/add_photos.py <folder> <collection-slug> [--title "Collection title"]

Each image gets a full-resolution JPEG in images/, a WebP thumbnail in thumbs/ and a
catalog entry in catalog/photos.json with the file name as a provisional title.
Then fill in title, caption, date, place, people, original and videos in
catalog/photos.json and run:  python tools/build_site.py"""
import os, sys, re, json, unicodedata
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, coll = sys.argv[1], sys.argv[2]
def kebab(s, n=60):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:n].rstrip('-')
P = json.load(open(f'{R}/catalog/photos.json', encoding='utf-8'))
C = json.load(open(f'{R}/catalog/collections.json', encoding='utf-8'))
if coll not in [c['slug'] for c in C]:
    title = sys.argv[sys.argv.index('--title') + 1] if '--title' in sys.argv else coll.replace('-', ' ').title()
    C.append({'slug': coll, 'title': title, 'short': title, 'description': 'TODO: describe this collection.', 'facts': [], 'videos': []})
    json.dump(C, open(f'{R}/catalog/collections.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
prefix = ''.join(w[0] for w in coll.split('-')).upper()
n = sum(1 for p in P if p['collection'] == coll)
os.makedirs(f'{R}/images/{coll}', exist_ok=True); os.makedirs(f'{R}/thumbs/{coll}', exist_ok=True)
for f in sorted(os.listdir(src)):
    if not f.lower().endswith(('.jpg', '.jpeg', '.png', '.jfif', '.webp')): continue
    n += 1; name = os.path.splitext(f)[0]
    slug = f'{coll}-{n:03d}-' + kebab(name)
    im = Image.open(os.path.join(src, f)).convert('RGB')
    im.save(f'{R}/images/{coll}/{slug}.jpg', quality=92, optimize=True, progressive=True)
    t = im.copy(); t.thumbnail((720, 720)); t.save(f'{R}/thumbs/{coll}/{slug}.webp', quality=82, method=6)
    P.append({'id': f'{prefix}-{n:03d}', 'slug': slug, 'collection': coll, 'title': name.replace('-', ' ').replace('_', ' '),
              'caption': 'TODO', 'story': '', 'date': 'TODO', 'place': 'TODO', 'people': [], 'width': im.width, 'height': im.height,
              'original': {'archive': 'TODO', 'id': '', 'url': '', 'credit': 'TODO'}, 'videos': []})
    print('added', slug)
json.dump(P, open(f'{R}/catalog/photos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
