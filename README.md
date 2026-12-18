# BriefReady

**Build briefs you can trust.**

**Live demo:** https://wonderful-ganache-03ba6c.netlify.app/

![BriefReady reviewing a bakery website request](screenshot.png)

BriefReady sits between a client request and a project brief. Paste a messy request from chat or email and it shows what the client actually said, what is vague, and what is missing. Every open decision becomes a question you can send back, in English, Hinglish or Hindi.

| Status | Meaning |
| --- | --- |
| **Confirmed** | A concrete phrase in the client's own words supports the item, shown beside it. |
| **Unclear** | Said, but imprecise (for example "quickly"). |
| **Missing** | Not said at all. |

Unresolved fields are never auto-filled. They read "To be confirmed" until the client's own words, or you, fill them in.

## Features

- **Analyse a request:** detects the project type (website, app, design, content) and checks 9 key decisions, with the client's exact words highlighted at their position in the text.
- **Resolve by typing:** type an answer into any card; the readiness meter and the brief update.
- **Questions for the client**, ranked Blocker / Important / Nice to have, with measurable rewrites ("You said “quickly”: what exact date do you need it by?").
- **Hindi and Hinglish output:** questions and the client email are generated in English, Hinglish or Hindi. The language is detected from the request, or you can choose it from the dropdown.
- **Answer-back loop:** paste the client's reply and BriefReady resolves the open cards it can answer, using only the client's own words. Anything it cannot match stays open.
- **Export:** *Download .md* saves the brief as Markdown. *Print / Save as PDF* opens a clean one-page document; choose "Save as PDF" in the print dialog. The print view is always ready, so Ctrl+P (Cmd+P on a Mac) prints the brief too. Some hosts block downloads or printing from inside a page; if so, the app says so and you can use **Copy brief** or Ctrl+P instead.
- **Copy buttons** for the brief, the questions, and a ready-to-send client email.
- **Safe to refresh:** your request, typed answers and reply are kept in your browser (nothing is sent anywhere). *Clear* starts over.
- Light and dark theme, phone-friendly layout, keyboard-accessible highlights.

## Quick start

There is nothing to install or build. It is one static file. Download the project, open its folder, then either:

```bash
# Option 1: open the file directly
open index.html            # macOS; on Windows double-click it, on Linux use xdg-open

# Option 2: serve it locally
npm start                  # or: python3 -m http.server 8000
# then visit http://localhost:8000
```

## How to use it

1. Paste a client request (or click a sample, such as *Detailed bakery site* or *Hinglish*) and press **Analyse request**. Ctrl+Enter works too.
2. Review the evidence. Green is Confirmed, amber is Unclear, red is Missing. Type the client's answer into a card to resolve it.
3. Press **Copy as email** (or **Copy questions**) and send it. When the client replies, paste the reply under **Answer-back** and press **Match reply**.
4. Export the finished brief with **Download .md** or **Print / Save as PDF**.

## Tests

```bash
npm test            # unit checks, needs only Node 16+, no installs
npm run test:e2e    # optional browser journeys, see below
```

`npm test` loads the app's own code from `index.html` and runs 328 checks on 20 requests covering all four project types, mixed date formats and messy messages, English, Hinglish, Hindi and nonsense input:

- every quote equals the original text at its stored position
- a Missing item never carries a quote, and a Confirmed item always has one
- the same input always gives the same result
- answer-back only uses the client's own words and never touches resolved items
- Hindi and Hinglish questions and language detection
- regression cases found by testing ("Tell me about your process" is not a page, hedged dates are Unclear)

`npm run test:e2e` drives a real browser through the main journeys: empty input, resolving a card, re-analysing, language switching, answer-back, Markdown download, print view, refresh, Clear, bad input, keyboard use and phone width. It needs Python and Playwright once:

```bash
pip install playwright
python3 -m playwright install chromium
```

## Deploy

The app is one static file, so any static host works. The live demo runs on Netlify (publish directory is the repo root, no build command).

## Privacy

Everything runs in your browser. There is no backend, no account and no API key, and the text is never sent anywhere. Your work is saved only in your own browser's local storage.

## Limitations

BriefReady is rule-based on purpose, so it never invents a fact. The trade-off:

- It recognises common phrasings in English, Hinglish and Hindi, not every possible sentence. Anything it cannot read is marked **Missing** and turned into a question; it is never guessed.
- Ambiguous words such as "about" or "contact" only count as pages in a page list or next to "us" / "page". Hedged or relative dates ("maybe by next week") are **Unclear**.
- Hindi and Hinglish questions and emails come from fixed, reviewed templates, not live translation, so they cover the standard questions only.
- Answer-back uses the same rules on the reply as on the request, so unusual phrasing in a reply stays open for you to type in.
- Requests and replies are limited to 20,000 characters each.
- Saved work lives in one browser on one device. It is not synced.

## Project structure

```
index.html                    the whole app (HTML, CSS, JS)
tests/check.js                unit checks (npm test)
tests/e2e.py                  optional browser journeys (npm run test:e2e)
docs/screenshot.png           screenshot used in this README
package.json                  npm shortcuts only; no dependencies
LICENSE                       MIT
```

## Contributing

Issues and pull requests are welcome. Extraction rules live in the `R` object in the script block of `index.html`; vague-word lists are in `VG` (English / Hinglish) and `VGH` (Devanagari); Hindi and Hinglish question text is in `QT`. Run `npm test` before opening a pull request.

## License

[MIT](LICENSE) © Team Procrastinators
