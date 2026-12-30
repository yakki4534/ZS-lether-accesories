# Putting this site on Render

This is a static site: one page and a folder of pictures. It needs no server, no
database and no secret keys. `render.yaml` in this repository already holds every
setting, so Render can set itself up from it.

**Nothing has been deployed.** Following these steps makes the preview reachable by
anyone who has its address. It stays a demonstration: the checkout takes nothing and
the contact form sends nothing. Search engines are asked not to list it.

## Before you start

- A GitHub account that can open this repository.
- A Render account (render.com). Sign up with **Continue with GitHub**.
- The finished work is on the branch `claude/clever-hypatia-58341b`. You can deploy
  that branch directly, or merge it into `main` on GitHub first and deploy `main`.

## On a phone, from start to finish

1. Open **dashboard.render.com** in the browser and sign in with GitHub.
2. Tap **New**, then **Static Site**. (On a narrow screen New may be inside the menu.)
3. Under **Git Provider**, tap **Connect** or **Configure account** for GitHub. GitHub
   opens: choose **Only select repositories**, pick this repository, and save.
4. Back on Render, tap the repository, then **Connect**.
5. Fill in the form exactly like this:

   | Field | Value |
   | --- | --- |
   | Name | `zs-leather-accessories` (this becomes part of the address) |
   | Branch | `claude/clever-hypatia-58341b`, or `main` if you have merged |
   | Root Directory | leave empty |
   | Build Command | `npm ci --include=dev && npm run build` |
   | Publish Directory | `dist` |
   | Environment variables | none needed |

6. Tap **Deploy Static Site**. The log should end with a line saying the site is live.
7. Tap the address at the top of the page, which ends in `.onrender.com`. That is the site.
8. To keep it on an iPhone's home screen: open it in Safari, tap **Share**, then
   **Add to Home Screen**.

Creating the site by hand like this does not read the response headers from
`render.yaml`. To have those as well, use the Blueprint route below instead.

## The Blueprint route (recommended, same result plus the headers)

1. In Render, tap **New**, then **Blueprint**.
2. Connect the same repository and choose the branch. Render finds `render.yaml`.
3. Check that it lists one static site and **no charge**, then approve it.

## What the settings do

| Setting | Where it lives | Why |
| --- | --- | --- |
| Node version | `.node-version` (22.24.0) | The version the build was checked with. |
| `npm ci --include=dev` | `render.yaml` | Installs exactly what `package-lock.json` lists, including the build tools. |
| `./dist` | `render.yaml` | Where `npm run build` puts the finished site. |
| Rewrite `/*` to `/index.html` | `render.yaml` | Page addresses use `#`, so refreshing always works. This only catches mistyped paths. |
| `X-Robots-Tag: noindex` | `render.yaml`, and a line in `index.html` | Keeps the preview out of search results. Remove both at launch. |
| Content security policy | `render.yaml` | The browser itself blocks the page from contacting any other site. It may only load its own files. |
| One-day picture cache | `render.yaml` | Return visits are quick. A replaced picture can take up to a day to appear for someone who has already visited. |

## Checking the build before you deploy

```bash
npm ci --include=dev
npm run lint && npm test
npm run build
node tests/serve.mjs          # serves dist/ with the headers and rewrite from render.yaml
```

Then open http://127.0.0.1:4173.

## If something goes wrong

- **Build fails at `npm ci`:** the lock file and `package.json` disagree. Run
  `npm install` on a computer and commit `package-lock.json`.
- **"Publish directory does not exist":** the publish directory must be `dist`, with
  Root Directory left empty.
- **The page is blank:** check that the branch you chose contains `src/` and `render.yaml`.
- **Changes do not appear:** Render builds the branch named in its settings. Look under
  **Events** for the latest build.
- **Undo:** in **Events**, choose an earlier deploy and tap **Rollback**.
- **Take the site down:** **Settings**, then **Suspend** or **Delete Static Site**.

## Before it becomes a real shop

Replace the sample products, prices, pictures, About text and contact details; add a
real checkout and a real enquiry form (both will need the security policy above
relaxed for the services they use); add delivery, returns and privacy pages; and
remove the two search-engine rules.

Render's screens change from time to time. The labels above were written from its
documentation, not from a deployment of this site.
