# Handover

Kept up to date at every milestone. Read this first, then `README.md` (how the site
works) and `RENDER.md` (how to put it online).

**Branch:** `claude/clever-hypatia-58341b`. **Status:** phase two complete. Nothing is deployed.
**Rules that always apply:** demonstration only. No real payments or orders, no personal details
sent or stored, no deployment or cost without the owner's explicit approval. No supplier name,
supplier price or supplier photograph on the site.

## Done in phase two

- **Studio materials rebuilt** (`studio/hide.py`, `studio/leather.py`): four leather surfaces (fine calf,
  tumbled, crocodile-pressed, cross-pressed), a wax finish with its own reflections, layered edge paint,
  finer twisted thread, brushed brass, modelled zip teeth, and a lighting set that metal can reflect.
- **Existing pictures re-shot** with the new materials; close-ups now also come at 1600 px.
- **Film player** (`src/lib/film.ts`): scrolling is paced by how far the picture travels (`studio/pace.py`), a
  sprung playhead follows it, and frames are carried to the exact camera position between shots. Easing runs on
  elapsed time, so 60 and 120 Hz screens move alike.
- **Memory on phones**: only the eight or so frames around the playhead are held decoded, none while the film is out of
  sight. Pages change with one flying picture (`src/lib/transition.ts`) instead of page-sized snapshots.
  `node tests/journey.cjs light` counts what is held.
- **Collection** (`src/components/Collection.tsx`): six boxes on the homepage, one for each kind of piece. Each opens a page
  of its own (`Shop.tsx`, `#wallets`, `#belts` and so on; `#everything` has all of them) with a colour filter. Groups, their
  lines and the picture on each box are in `categories` in `src/data/catalogue.ts`.
- **The film settles on the brand**, not on something for sale. Its words are `intro` in `src/data/about.ts`. They are preview copy.
- **Product pages** have pictures that dissolve between colours (`Photo.tsx`) and a close-look zoom.
- **Render files**: `render.yaml`, `.node-version`, `RENDER.md`, and `tests/serve.mjs`, which serves the build with Render's headers.
- **Thirteen new pieces** (`studio/goods_*.py`, `src/data/catalogue.ts`), so the shop has 21. Every piece has its own
  model, three pictures in each colour, sizes where they matter, and matching pieces.
- **About Us and Contact Us** (`src/data/about.ts`, `src/data/contact.ts`). The story is fictional and says so. The form
  checks its fields and confirms, but sends and stores nothing.
- **Move the light** (`src/components/Grain.tsx`, `studio/grain.py`): three leathers in close-up, each shot under four lights that follow the pointer or finger.
- **The film loads as one file** (`studio/pack.py`, `src/lib/film.ts`) in place of up to 64 requests.
- **Phone menu** (a drawer from the left, with the groups folding out under Shop) **and a grouped footer**.

## Checks

`npm test` covers the bag, the catalogue, the enquiry form and the presence of every picture. `tests/journey.cjs` and
`tests/pages.cjs` drive the built site in Chromium at nine screen sizes. See `README.md` for how to run them.

## Known limits

- The journeys run in Chromium. Every product page was also opened in WebKitGTK, which shares Safari's engine but is not
  Safari. Not checked on a real iPhone or with a screen reader.
- Render itself has not been used: `RENDER.md` and `render.yaml` are prepared, and the build was served locally with the same headers.
- The opening film still uses the first set of materials, at 1280 x 720 and 640 x 1138. `studio/film.py` is set up for a
  sharper, longer version (80 and 68 frames); after rendering it, change the sizes and frame counts in `src/data/media.ts`.
- Products, prices, dimensions, the founders and all contact details are samples.

## Next

1. Replace the samples in `src/data/` with real products, prices and photographs.
2. Try the preview on an iPhone and note anything that feels wrong.
3. Follow `RENDER.md` when ready to go live. Payments and real enquiries are separate, later decisions.
