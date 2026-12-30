# Handover

Kept up to date at every milestone. Read this first, then `README.md` (how the site
works) and `RENDER.md` (how to put it online).

**Branch:** `claude/clever-hypatia-58341b`. **Status:** phase two in progress. Nothing is deployed.
**Rules that always apply:** demonstration only. No real payments or orders, no personal details
sent or stored, no deployment or cost without the owner's explicit approval. No supplier name,
supplier price or supplier photograph on the site.

## Done in phase two

- **Studio materials rebuilt** (`studio/hide.py`, `studio/leather.py`): four leather surfaces (fine calf,
  tumbled, crocodile-pressed, cross-pressed), a wax finish with its own reflections, layered edge paint,
  finer twisted thread, brushed brass, modelled zip teeth, and a lighting set that metal can reflect.
- **Existing pictures re-shot** with the new materials; close-ups now also come at 1600 px.
- **Film player** (`src/lib/film.ts`): frames near the playhead are kept decoded; easing runs on elapsed
  time, so 60 and 120 Hz screens move alike.
- **Collection** (`src/components/Collection.tsx`): four groups, a colour filter, pictures that dissolve
  between colours (`Photo.tsx`), and a close-look zoom on product pages.
- **Move the light** (`src/components/Grain.tsx`, `studio/grain.py`): a leather close-up whose light follows the scroll or finger.
- **Render files**: `render.yaml`, `.node-version`, `RENDER.md`, and `tests/serve.mjs`, which serves the build with Render's headers.

## In progress

- About Us and Contact Us pages.
- Twelve new products (models, pictures, catalogue entries).
- The scroll film at higher resolution and frame count.

## Next

1. Finish the items above, extend the tests, run three review passes.
2. Update the private preview and the screenshots.
