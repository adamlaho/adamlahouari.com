# Adam Lahouari — Research Portfolio

Next.js 15 (App Router) research portfolio.

## Stack

- Next.js 15 / React 18 / TypeScript
- Tailwind CSS v4 (tokens in `styles/globals.css`)
- Fonts bundled with the site through Fontsource (Archivo, Source Serif 4, JetBrains Mono)
- Figures drawn on canvas or SVG with no charting or 3D library
- next-themes for light and dark, cmdk for the site search

## Local development

```bash
npm install
npm run dev
```

Visit `http://localhost:3000`. Copy `.env.example` to `.env.local` if you want
the contact form to actually send email, or to add API keys for the live
Scholar/GitHub data (both work without keys — see below).

## Content lives in `lib/`

All site content is centralised so there is exactly one place to edit:

| File                   | Holds                                                        |
| ---------------------- | ------------------------------------------------------------ |
| `lib/site.ts`          | Name, email, ORCID, Scholar id, GitHub/LinkedIn — every external link |
| `lib/publications.ts`  | Publication records with DOIs, arXiv ids and BibTeX          |
| `lib/citations.ts`     | Builds ACS / APA / Chicago / RIS from each record            |
| `lib/research.ts`      | The research topics and the papers shown on each        |
| `lib/news.ts`          | News items on the home page                                  |
| `lib/polymorphs.ts`    | The 65 DFT cells (Table S3) and the accuracy tables          |
| `lib/talks.ts`         | Talks and conference presentations                           |
| `lib/software.ts`      | Software projects (static description; stats fetched live)   |
| `lib/scholar.ts`       | Live Google Scholar metrics                                  |
| `lib/github.ts`        | Live repository stats                                        |

Adding a publication means adding one entry to `lib/publications.ts`; it then
appears on the home page, `/publications`, the CV, the site search, the sitemap
and the downloadable `.bib` automatically. Give it a `slug` and a `summary` and
it also gets its own page, with citation tags for Google Scholar and a link
preview image.

## Live Google Scholar metrics

The metrics strip on the home page and the per-paper citation counts on
`/publications` are fetched at runtime and cached by Next's data cache for 12
hours, so the numbers track the profile without a redeploy. There is no
official Scholar API, so `lib/scholar.ts` resolves through a fallback chain
and never throws:

1. **SerpApi** — reliable, needs `SERPAPI_API_KEY` (free tier: 100/month).
2. **Google Scholar** — direct HTML parse of the public profile. Works from
   most IPs; cloud hosts are sometimes served a CAPTCHA instead.
3. **OpenAlex** — free, no key. Its counts are lower than Scholar's because it
   indexes fewer sources, so it is a fallback rather than the primary.
4. **Snapshot** — hand-checked numbers in `lib/scholar.ts`, so the page never
   renders blank.

Check which source is currently answering:

```bash
curl -s http://localhost:3000/api/scholar | jq '{source, citations, hIndex, i10Index}'
```

If you deploy to Vercel and the endpoint reports `"source": "openalex"`, the
direct scrape is being blocked from that region — set `SERPAPI_API_KEY` to get
the real Scholar numbers back.

The Scholar profile id lives in `lib/site.ts` as `PROFILE.scholarId`.

## Live GitHub stats

Star counts and last-commit dates on `/software` and the project pages come
from the GitHub REST API, cached for 6 hours. Unauthenticated requests are
limited to 60/hour per IP; set `GITHUB_TOKEN` (no scopes needed) to raise it.
If the API is unreachable the badges are omitted rather than showing a stale
number.

## Deploying to Vercel

1. Push this repository to GitHub.
2. In Vercel, "Add New Project" → import the repo. The Next.js preset is
   auto-detected; no config needed.
3. Add environment variables (Project Settings → Environment Variables) —
   all of them are optional, see `.env.example`:
   - `RESEND_API_KEY`, `CONTACT_TO_EMAIL`, `CONTACT_FROM_EMAIL`
   - `SERPAPI_API_KEY` (recommended, for reliable Scholar numbers)
   - `GITHUB_TOKEN` (optional, raises the GitHub rate limit)
4. Deploy.
5. Point `adamlahouari.com` at Vercel: Project Settings → Domains. The
   `next.config.ts` already redirects `www` to the apex domain.

## Contact form

`app/api/contact/route.ts` checks the message and sends it through
[Resend](https://resend.com). It needs `RESEND_API_KEY` and `CONTACT_TO_EMAIL`.
Without them it answers with an error, and the form offers to open the message
in the visitor's own mail app, so nothing is lost silently.

Leave `TURNSTILE_SECRET_KEY` unset: the form has no Turnstile widget, only a
hidden field that catches simple bots.

## Figures

| Figure | File | What it shows |
| --- | --- | --- |
| Polymorph map | `components/polymorph-atlas.tsx` | Published PBE-D4 cells and energies |
| Model comparison | `components/benchmark-figure.tsx` | Table 3 of MolCryst-MLIPs |
| Thermodynamic integration | `components/ti-figure.tsx` | Harmonic case, exact |
| Silver nanocrystal | `components/nanocrystal-figure.tsx` | Ideal fcc geometry, computed live |
| AMLP stages | `components/pipeline-figure.tsx` | The six steps of the pipeline |

## New papers

`/new-papers` is updated every morning without a redeploy. `.github/workflows/papers.yml` runs
`scripts/papers.py`, which searches arXiv and Crossref, keeps the papers that match the `TOPICS` in
that file, writes a short post and saves everything on the `papers` branch. The page reads it from
there. To change what is found, edit `TOPICS`, `BOOST` and the searches below them, and push.

With an `ANTHROPIC_API_KEY` in the repository secrets (Settings, Secrets and variables, Actions),
Claude writes the post from the abstracts. Without it, or if that fails, a fixed pattern is used.

## Papers explained

`lib/explained.ts` lists the posts; the text of each is a page in `app/explained/<slug>/`, and its video and cover are in
`public/explained/`. How the videos are made is in `video/README.md`.

## Simulator

`/simulate` embeds MolCryst Lab, a Hugging Face Space whose code is in
`simulator/`. Publishing it (once, and after each change to that folder):

```bash
cd simulator
pip install h5py ase numpy huggingface_hub
python prepare_structures.py          # writes structures/*.xyz; look at them in OVITO
hf auth login                         # needs a token with write access
hf repos create adamlaho/molcryst-lab --type space --space-sdk gradio --flavor zero-a10g --exist-ok
hf upload adamlaho/molcryst-lab . . --type space --exclude "*.pyc"
```

The ZeroGPU flavor matters: free accounts cannot create a Gradio Space on the
default CPU hardware. The page checks
every five minutes whether the Space is up, and shows local instructions if not.

## Known gaps

- `/cv` uses the browser print dialog; there is no pre-rendered PDF.
- The contact form has no rate limiting.
