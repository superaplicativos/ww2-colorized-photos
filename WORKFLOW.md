# Workflow: adding photos and using the archive for new documentaries

## Add a new batch of colorized photos
1. Put the colorized images in a folder (any name, JPG/PNG/WebP).
2. Import them into a collection (a new slug creates a new collection):
   ```
   python tools/add_photos.py "D:/path/to/folder" sobibor-in-color --title "Sobibor in Color"
   ```
3. Open `catalog/photos.json` and replace every `TODO`: title, caption, date, place, people,
   original archive (+ record URL) and, once the documentary is online, `videos`
   (`{"id": "<youtube id>", "title": "...", "t": <second where the photo appears>}`).
4. Describe the collection in `catalog/collections.json` (description, key facts, video ids)
   and add the video to `catalog/videos.json`.
5. Rebuild everything and publish:
   ```
   python tools/build_site.py
   git add -A && git commit -m "Add Sobibor in Color" && git push
   ```
   The website, READMEs, sitemap and llms.txt update automatically.

## Use the archive to produce a documentary
- Full-resolution images: `images/<collection>/`.
- `catalog/photos.csv` opens in Excel: titles, dates, places and sources, ready for the script and the on-screen labels.
- Credits for the pinned comment: the `original` field of each photo.

## SEO checklist for every new video
- Link the collection page in the video description: `https://superaplicativos.github.io/ww2-colorized-photos/collections/<slug>/index.html`.
- Add the video id to the photos it shows (with the timestamp) so every photo page links to the exact minute.
