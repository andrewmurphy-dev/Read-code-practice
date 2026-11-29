# Read-code-practice

A daily log for training one skill: **reading code critically**.

In the AI era, I don't need to type more code — I need to review, judge, and direct it better. This repo is where I practice that, 30 minutes a day.

---

## The practice

- **30 minutes a day.** No more, no less.
- **One file or one function at a time.** No skimming whole repos.
- **Write it down.** Memory fades; notes compound.

---

## What I read (in rotation)

- Open-source libraries I use (`openai`, `fastapi`, `pydantic`, `httpx`, `sqlalchemy`).
- AI-generated code from my own projects — re-read a day later with fresh eyes.
- Pull requests from GitHub projects I admire.
- Snippets from blog posts (Eugene Yan, Simon Willison, Hamel Husain).

---

## The method (3 questions per session)

For every read, answer in `reads/<date>-<name>/notes.md`:

1. **What does this code do?** One paragraph, plain language.
2. **What design choice did the author make that I wouldn't have?** Name it. Try to explain why they chose it.
3. **What's one thing I learned?** Pattern, idiom, API, trick, or taste.

Then append one line to `log.md`:

```
2026-11-29 — openai._client.OpenAI — learned how they lazy-load the HTTP transport
```

---

## Folder layout

```
Read-code-practice/
├── README.md       ← this file
├── log.md          ← append-only daily one-liners
└── reads/          ← one folder per read
    └── YYYY-MM-DD-topic/
        └── notes.md
```

---

## Rules I'm holding myself to

- No tutorials. Real code only.
- No LangChain / abstraction-heavy repos first — start with small, well-written libraries.
- If I can't explain it in my own words, I didn't read it.
- Commit after every session, even if the notes are short.
