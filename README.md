# BriefReady

**Build briefs you can trust.**

**Live demo:** https://YOUR-USERNAME.github.io/YOUR-REPO/  *(replace after enabling GitHub Pages)*

![BriefReady reviewing a bakery website request](docs/screenshot.png)

BriefReady is a trust layer between a client request and a project brief. Paste a messy request from chat or email and it shows what the client actually said, what is vague, and what is missing, then turns every open decision into a question you can send back.

## How it works

| Status | Meaning |
| --- | --- |
| **Confirmed** | A concrete phrase in the client's own words supports the item, shown beside it. |
| **Unclear** | Said, but imprecise (for example "quickly"). |
| **Missing** | Not said at all. |

Unresolved fields are never auto-filled. They read "To be confirmed" until you edit them.

- Runs entirely in the browser: no backend, no API key, no build step.
- Understands English plus common Hinglish and Hindi phrases (for example "website chahiye", "20 January tak", "Photos hum denge", "बजट").
- Deterministic: the same input always gives the same result.
- Outputs a copyable **Brief**, a copyable list of **Questions for the client** (ranked Blocker / Important / Nice to have), and a ready-to-send **client email** built from those questions.

## Limitations

BriefReady is rule-based on purpose, so it never invents a fact. The trade-off:

- It recognises common phrasings in English, Hinglish and Hindi, not every possible sentence. Anything it cannot read is marked **Missing** and turned into a question; it is never guessed.
- Ambiguous words such as "about" or "contact" only count as pages when they appear in a page list or next to "us" / "page".
- Hedged or relative dates ("maybe by next week", "around 3 March") are marked **Unclear**, not Confirmed.
- Questions are generated in English only.

## Roadmap

- Questions and client email in Hindi / Hinglish.
- An optional LLM assist that proposes extra phrases to review, while the rules still decide what counts as Confirmed.
- Export the brief as PDF or Markdown.

## Run locally

It is a single static file.

```bash
# open directly
open index.html

# or serve it
python3 -m http.server 8000   # then visit http://localhost:8000
```

## Deploy

A GitHub Actions workflow (`.github/workflows/pages.yml`) publishes the site to GitHub Pages on every push to `main`. Enable it under **Settings → Pages → Source: GitHub Actions**.

## Project structure

```
index.html                    the whole app (HTML, CSS, JS)
docs/screenshot.png           screenshot used in this README
.github/workflows/pages.yml   GitHub Pages deployment
LICENSE                       MIT
```

## Contributing

Issues and pull requests are welcome. Extraction rules live in the `R` object in the script block of `index.html`; vague-word lists are in `VG` (English / Hinglish) and `VGH` (Devanagari).

## License

[MIT](LICENSE) © Team Procrastinators
