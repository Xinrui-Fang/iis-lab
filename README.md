# IIS Lab Website

React + TypeScript + Vite rebuild of [Interactive Intelligent Systems Laboratory](https://iis-lab.org/) at The University of Tokyo.

## Development

```bash
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173).

## Build

```bash
npm run build
npm run preview
```

## Structure

- `src/pages/` — route pages (Home, Research, Publications, Members, DLS, What's up?, Contact, Join)
- `src/data/` — TypeScript loaders and types
- `src/data/markdown/` — site content (news, members, research, bilingual copy)
- `src/components/` — layout, header, footer, bilingual sections, news timeline
- `public/` — static assets (images, PDFs, favicons)
- `scripts/` — optional scrapers to sync content from [iis-lab.org](https://iis-lab.org/)

## Updating content

Almost all page copy lives under `src/data/markdown/`. Edit the markdown file for that page, put new images/PDFs under `public/`, then run `npm run build` (or `npm run dev`) to verify.

### Quick map

| What you want to change | Edit this |
| --- | --- |
| Home welcome / mission / topics / philosophy | `src/data/markdown/IIS_Lab.md` |
| News (homepage timeline) | `src/data/markdown/news.md` |
| Older news archive | `src/data/markdown/oldNews.md` |
| Research project list / detail pages | `src/data/markdown/research/<slug>.md` + `order.txt` |
| Publications | `src/data/markdown/publications.md` |
| Members list | `src/data/markdown/Members.md` |
| Koji Yatani profile | `src/data/markdown/koji-yatani.md` |
| DLS (Distinguished Lecture Series) | `src/data/markdown/dls.md` |
| What's up? photo gallery | `src/data/markdown/whatsup.md` |
| Join Us / Prospective | `src/data/markdown/join.md` |
| Reality Check page | `src/data/markdown/realitycheck.md` |
| Contact text / map links | `src/data/contact.ts` |
| Navbar labels / routes | `src/data/navigation.ts` |
| Header banner images | `src/data/headerBanners.ts` + files in `public/images/header/` |

### News

1. Open `src/data/markdown/news.md`.
2. Add a new month section at the **top** (newest first):

```md
## 2026/10

### Title of the news item

English body (optional).

日本語の本文（optional）。

> Paper citation goes in a blockquote.

[Optional link label](https://example.com)
```

3. Move older months into `src/data/markdown/oldNews.md` when the homepage list gets too long.

Optional scrape from the live site:

```bash
python3 scripts/parse-news.py
python3 scripts/parse-news.py --old   # old news archive
```

### Research projects

Each project is one markdown file. The grid order comes from `order.txt`.

**Add a new project**

1. Create `src/data/markdown/research/<slug>.md`:

```md
---
slug: my-project
titleEn: English title
titleJa: 日本語タイトル
thumb: /images/research/thumbs/my-project.jpg
---

![](/images/research/content/my-project/hero.jpg)

Project description in English.

日本語の説明。

Author list and venue. [(paper)](/wp-content/uploads/2026/03/my-paper.pdf)
```

2. Put the thumbnail in `public/images/research/thumbs/`.
3. Put body images in `public/images/research/content/<slug>/`.
4. Put local PDFs under `public/wp-content/uploads/...` (or `public/paper/`) and link them as `[(paper)](/wp-content/uploads/...)`.
5. Insert `<slug>` at the correct position in `src/data/markdown/research/order.txt` (top of the file = first on the Research page).

Notes:

- Leave `titleEn: ""` or `titleJa: ""` empty if there is only one language; empty titles are hidden in the UI.
- Use `[(paper)](url)` / `[(video)](url)` for resource links (same style as the original site).

Optional scrape:

```bash
python3 scripts/scrape-research.py                 # all projects
python3 scripts/scrape-research.py my-project      # one project
```

### Publications

1. Edit `src/data/markdown/publications.md`.
2. Keep the existing section headings (`## Journals`, `## International Conferences`, …) and year markers (`##### 2026年`).
3. Add new entries as list items near the top of the matching year:

```md
* Author list. 2026. Paper title. Venue. [(paper)](https://doi.org/...)
```

Local PDFs should live under `public/` and use a site-root path in the link.

Optional scrape:

```bash
python3 scripts/scrape-publications.py
```

### Members

1. Edit `src/data/markdown/Members.md`.
2. Update the bilingual intro in the frontmatter (`intro_ja` / `intro_en`).
3. Add or move people in the markdown tables under each section (`Professor`, `Doctoral students`, `Alumni`, …).

Table columns: `nameEn | nameJa | url | affiliation`.

For multi-line affiliations (same as iis-lab.org), put `<br>` between lines in the affiliation cell, e.g. `Dept A<br>Class of 2025`.

Leave `url` blank if there is no personal page. For Koji’s profile page content, edit `src/data/markdown/koji-yatani.md`.

Optional scrape:

```bash
python3 scripts/scrape-members.py
```

### What's up?

1. Edit `src/data/markdown/whatsup.md`.
2. Add a season heading (`## Season #11 (...)`) and image lines:

```md
![Caption text](/images/whatsup/s11-001-example.jpg)
```

3. Place image files in `public/images/whatsup/`.

### Join Us, DLS, Reality Check, Home

- **Join Us**: `src/data/markdown/join.md` — headings, paragraphs, lists; use `{#anchor-id}` on headings when the page needs in-page links.
- **DLS**: `src/data/markdown/dls.md` — intro frontmatter + bullet list of lectures.
- **Reality Check**: `src/data/markdown/realitycheck.md`.
- **Home copy**: `src/data/markdown/IIS_Lab.md` — bilingual frontmatter plus research-topic lists in the body.

### Contact, navigation, banners

These are TypeScript, not markdown:

- Contact copy and map links → `src/data/contact.ts` (map image: `public/images/contact-map.png`)
- Top navigation → `src/data/navigation.ts`
- Rotating header banners → add files under `public/images/header/`, then list them in `src/data/headerBanners.ts`

### After editing

```bash
npm run build
```

Do **not** push straight to `main` for routine content updates. Open a pull request instead (see below).

## CI/CD and review flow

Publishing is gated by review. Content and code changes go through a PR; only a merge into `main` by a maintainer triggers production deploy.

```text
edit content/code
      │
      ▼
feature branch ──► open Pull Request into main
      │
      ▼
CI (build) runs automatically on the PR
      │
      ▼
CODEOWNERS / admin reviews and approves
      │
      ▼
admin merges the PR into main
      │
      ▼
Deploy workflow builds and publishes to gh-pages
```

### Contributor steps (update content)

1. Create a branch from `main`, e.g. `update/news-2026-10`.
2. Edit the markdown/assets described above.
3. Run `npm run build` locally.
4. Push the branch and open a Pull Request into `main`.
5. Wait for the **CI / Build** check to pass.
6. Request review from a maintainer listed in [`.github/CODEOWNERS`](.github/CODEOWNERS).
7. After approval and merge, GitHub Actions deploys automatically. No extra publish step.

### Maintainer steps (merge → publish)

1. Review the PR diff (content accuracy, broken links, missing images/PDFs).
2. Confirm CI is green.
3. Merge the PR into `main` (admins/maintainers only, once branch protection is enabled).
4. Watch the **Deploy** workflow; the site updates when it finishes.

### Workflows

| Workflow | When it runs | What it does |
| --- | --- | --- |
| [CI](.github/workflows/ci.yml) | Every pull request targeting `main` | `npm ci` + production build |
| [Deploy](.github/workflows/deploy.yml) | Push to `main` (after merge) or manual `workflow_dispatch` | Build and publish `dist/` to `gh-pages` |

Deploy uses the GitHub Environment `github-pages`. Optionally add required reviewers on that environment in **Settings → Environments** for a second approval gate after merge.

### Required GitHub settings (admin, one-time)

Branch protection and Environments cannot be committed as code; a repo admin must set them in the GitHub UI:

1. **Settings → Branches → Add branch ruleset / protection rule** for `main`:
   - Require a pull request before merging
   - Require approvals (at least 1)
   - Require review from Code Owners
   - Require status checks to pass: select **Build** (from the CI workflow)
   - Do not allow bypassing the above for admins (recommended)
   - Optionally: restrict who can push / merge to `main` to admins only
2. **Settings → Environments → `github-pages`** (created on first Deploy run if missing):
   - Optional: add required reviewers so deploy waits for an admin click after merge
3. Update [`.github/CODEOWNERS`](.github/CODEOWNERS) with the real admin/maintainer GitHub usernames or org team (e.g. `@IIS-Lab/webpage-admins`).

Without branch protection, anyone with write access can still push `main` and trigger deploy. Protection is what enforces “review → admin merge → publish”.

## Deploy

### GitHub Pages

1. Merge a reviewed PR into `main` (or use **Actions → Deploy → Run workflow** only for emergency republish).
2. Wait for the [Deploy workflow](.github/workflows/deploy.yml) to finish (it publishes `dist/` to the `gh-pages` branch).
3. Open **Settings → Pages**:
   - **Build and deployment → Source**: **Deploy from a branch**
   - **Branch**: `gh-pages`, folder **`/ (root)`**
   - Save

If you previously chose **GitHub Actions** as the source and see `Failed to create deployment (404)`, switch to **Deploy from a branch → gh-pages**, or click **Save** once in Pages settings to enable Pages, then re-run the workflow.

- Live site: `https://xinrui-fang.github.io/iis-lab/`
- If the repository is named `<user>.github.io`, the build sets `VITE_BASE_PATH` to `/` automatically.

Build locally with the same base path as production (subpath example):

```bash
VITE_BASE_PATH=/iis-lab/ npm run build
```

`npm run build` also generates `dist/404.html` for client-side routing on GitHub Pages.

### Other static hosts

You can deploy `dist/` to Netlify, Vercel, etc. Configure SPA fallback to `index.html`.
