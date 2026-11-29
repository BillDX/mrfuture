# MrFuture.com

Source for [mrfuture.com](https://mrfuture.com): Bill McIntyre's personal blog on AI/ML engineering, learning, and experiments.

Built with [Hugo](https://gohugo.io) and published to GitHub Pages. The look comes from the Toynbee Convector design system.

**New here? Read [docs/HOW-TO.md](docs/HOW-TO.md)**: how to write and edit posts (on github.com or on your Mac) and how to run the site, with screenshots.

## Run it on your Mac

```bash
brew install hugo          # any recent version; the site is built in CI with 0.167.0
hugo server -D             # then open http://localhost:1313
```

`-D` also shows drafts. Pages marked `review: true` show a yellow "Proof copy" banner.

## Write something

Each kind of post is a folder under `content/`, and each has a template (an "archetype") with the right fields:

```bash
hugo new content notes/my-note.md
hugo new content links/some-article.md
hugo new content entries/what-i-learned.md
hugo new content talks/my-talk.md
hugo new content projects/my-project.md
hugo new content til/a-small-thing.md
hugo new content community/a-meetup.md
```

Name files with the date first (`2026-10-25-my-note.md`); the template takes the title and the address (`slug`) from the rest of the name. New files start as `draft: true`. Remove that line when it's ready.

| Folder | Shown as | Address |
|---|---|---|
| `entries` | Feature | `/2026/10/slug/` |
| `notes` | Transmission | `/2026/10/slug/` |
| `links` | Recommended reading | `/2026/10/slug/` |
| `talks` | Broadcast | `/talks/slug/` |
| `projects` | Invention | `/projects/slug/` |
| `til` | Service bulletin | `/til/slug/` |
| `community` | Community | `/community/slug/` |

Useful front matter: `summary` (one line for lists, feeds and link previews), `tags`, `slug`, and for talks `event`, `location`, `role`, `slides`, `repo`, `video`. Projects take `status`, `repo`, `download`, `featured`, `icon`.

## Publishing

Pushing to `main` builds and deploys the site with GitHub Actions (`.github/workflows/deploy.yml`).

**The build refuses to publish while any page has `review: true`.** That flag marks text drafted for Bill that he hasn't approved yet. Read the page, rewrite what needs it, then delete the line.

Drafts stay on your Mac until they're ready: this repo is public, so anything pushed, even to a branch, can be seen and stays in the history.

## Design

- `design/toynbee-convector.tokens.json` is a copy of the design system's tokens. After updating it, run `python3 scripts/tokens_to_css.py` to regenerate `assets/css/tokens.css`. Don't edit `tokens.css` by hand.
- Site styles are in `assets/css/main.css`; templates are in `layouts/`.
- Spot-art icons in `static/icons/` are the design system's full set of 24 (rocket, broadcast, tesla-coil, telescope, comet, vacuum-tube, globe and more). To refresh them after a design-system change, copy the new SVGs over the old ones. A post can pick any of them with `icon: name` in its settings.
- Footer quotes rotate per page from `assets/data/quotes.csv` (rows with `footer` = `yes`).
- Link previews: every page gets a 1200×630 card (its `og:image`), drawn by Hugo at build time from the page's title, kicker, date and icon (`layouts/_partials/preview-card.html`). Home, About, Back issues and Topics share a masthead card. Nothing to do per post. The card's inputs live in `assets/cards/` and come from `scripts/card_assets.py`: TrueType copies of the site fonts, the artwork (`base.svg` rendered to `base.png`) and PNGs of the icons. Run `/usr/bin/python3 scripts/card_assets.py` after changing the fonts, icons, tokens or `base.svg` (needs fontTools, brotli and Google Chrome).
- Themes: each colour theme in the tokens file becomes a `[data-theme="…"]` block. Only "Pulp" exists today.

## Security

- No server code, database, logins, comments, cookies or third-party scripts.
- Visitor stats come from [GoatCounter](https://www.goatcounter.com), a cookie-free counter. Its script is self-hosted (`assets/js/count.js`, ISC license, with an integrity hash), and production pages send each page view (path, title, referring site, screen width, query string) to `https://mrfuture.goatcounter.com/count`. That is the only outside address the security policy allows. The site code is `goatcounter` in `hugo.toml`; remove it to turn stats off. To refresh the script, download `https://gc.zgo.at/count.js` over `assets/js/count.js`.
- To leave your own visits out of the stats, open `https://mrfuture.com/#toggle-goatcounter` once in each browser you use (it sets a flag in that browser's local storage; open it again to undo).
- Fonts are self-hosted. The only request to anyone else is the GoatCounter page view.
- A strict Content-Security-Policy is set in each page (GitHub Pages can't send headers), and the stylesheet carries a Subresource Integrity hash.
- Markdown can't contain raw HTML (`unsafe = false`).
- The deploy workflow pins every action to a commit SHA, checks Hugo against a pinned SHA-256, uses no secrets, and has only the permissions Pages needs. Dependabot proposes action updates.
- Never commit secrets. `.gitignore` blocks the common files.

## Licenses

- Fonts: Big Shoulders Display, Old Standard TT and Courier Prime, under the SIL Open Font License (`static/fonts/LICENSE-*.txt`).
- Writing and images: © Bill McIntyre, all rights reserved, until a license is chosen.
