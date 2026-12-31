# ZS Leather Accessories

A private preview of the ZS Leather Accessories online shop. It is a demo: the
products, prices, descriptions, measurements and pictures are samples, the
checkout takes no details and no payment, and no order can be placed.

## Run it

```bash
npm install
npm run dev        # work on it
npm run build      # one page plus a media folder, in dist/
npm run preview    # look at the build
```

`dist/` uses relative paths and hash addresses, so it runs from any folder or
static host.

## Change the catalogue

Everything the shop sells is in **`src/data/catalogue.ts`**. Names, prices (in
pence), colours, sizes, descriptions and measurements are read from there, and
every price, line total and subtotal on the site is calculated from it.

- Edit `pricePence` to change a price: `4900` is £49.
- Give a product `sizes` and a size must be chosen before it can be added.
- `NOTICE` is the "Preview collection" line. Remove it when the shop is real.

`src/data/media.ts` holds the picture paths and nothing else.

## Replace the pictures

Every picture is a computer-rendered sample made for this preview. **All of them
need replacing with photographs of the real pieces before launch.** Keep the
file names and the site needs no other change.

| Pictures | Where | Format |
| --- | --- | --- |
| Products | `public/media/stills/<product>/<colour>-<main, alt or detail>-<560 or 1100>.webp`, and `-detail-1600.webp` for the close look | Square. A transparent background lets the shadow fall on the page; a photograph on `#F6F3ED` also works. |
| Leather swatches | `public/media/leather/<leather>.webp` | 160 × 160 |
| Closing scene | `public/media/travel-wide.webp`, `travel-tall.webp` | 1800 × 1012 and 1000 × 1250 |
| Leather close-ups | `public/media/grain/<calf, pebble or croc>-<wide or tall>-<0 to 3>.webp` | "Move the light": the same view under four lamps, left to right |
| Homepage film | `public/media/film/<wide or tall>-<colour>.bin` | One file for each film, made by `studio/pack.py` from numbered frames, 1440 × 810 and 750 × 1334, transparent. Cognac has 132 frames, Espresso and Black have 67 |
| Film, two still frames | `public/media/film/<wide or tall>/<colour>-<edge or fold>.webp` | Shown when a visitor prefers reduced motion |
| Film, first and last frames | `public/media/film/<wide or tall>/<colour>-<open or close>.webp` | 2200 × 1238 and 1170 × 2080, transparent |

`npm test` fails and names the file if a picture the site needs is missing.

The logo in `src/components/Icons.tsx` was redrawn from a picture of the real
one. Use the original vector file when it is available.

## How it is put together

- `src/components/Stage.tsx` and `src/lib/film.ts`: the homepage film. It is a
  sequence of still frames drawn to match the scroll position, loaded roughly
  first and then filled in. People who ask for reduced motion get four still
  pictures with the same words and controls.
- `src/lib/bag.ts`: the bag rules, as plain functions. Saved on the device.
- `src/components/Checkout.tsx`: the demo checkout, on its own so that a real
  one can replace it.
- `src/styles/tokens.css`: colours, type and spacing.
- `src/data/about.ts`, `src/data/contact.ts`: every word on About and Contact, sample details included.
- `studio/`: the Blender scripts that model and photograph the samples. `products.py` holds the first eight pieces, the `goods_*.py` files the other thirteen.

## Test it

```bash
npm run lint
npm test                                  # bag rules, prices, missing pictures
npm run build && npm run preview -- --port 4173
node tests/journey.cjs                    # whole journeys in Chromium, needs Playwright
node tests/pages.cjs                      # About, Contact, the enquiry form and the phone menu
```

## Make the sample pictures again

Needs Python 3.13 with `bpy`, `numpy`, `scipy` and `pillow`. Slow without a
graphics card: allow a couple of hours.

```bash
cd studio
python hide.py                                      # leather grain textures
python shots.py out/stills 1100 16                  # product pictures
python film.py wide cognac out/film 1440 810 12 all # one cut of the film, every frame (half: every other one)
python grain.py calf cognac wide out/grain 1600 900 14   # the leather close-ups
python scenes.py travel_wide out/scene/wide.png 1800 1012 24
python export.py out ../public/media                # clean up and convert
python pace.py                                      # measure the camera path; sets how scrolling is paced
python pack.py FRAMES_DIR ../public/media           # join each film into one file, with its two still frames

# the opening film as an Instagram Reel (needs ffmpeg and opencv-python-headless, and the built site running for the words)
node reel_words.cjs http://127.0.0.1:4173/ WORDS_DIR
python film.py tall cognac FRAMES 750 1334 12 $(python reel.py card)   # the dropping card's own frames
python reel.py FRAMES WORDS_DIR reel.mp4
```

## Fonts

Marcellus and Commissioner, both under the SIL Open Font License 1.1, cut down
to the characters used and built into the page.
