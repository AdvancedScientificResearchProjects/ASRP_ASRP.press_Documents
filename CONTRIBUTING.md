[← asrp.press](README.md) · English | [Русский](CONTRIBUTING.ru.md)

# Contributing

## Add a press piece
1. Make a folder `press-mentions/<slug>/` (lowercase, hyphens; the slug is a permanent id).
2. Add `meta.yaml` with at least `id` (= the slug), `type: media_mention`, `title`, `title_ru`, `date`, `outlet`,
   `language`, `original_source_url` (or `null`), `status` (`live`, `not-found` or `unverified`) and a `status_note`
   saying how the status was established. Take outlet and date from the piece as printed; never guess.
3. Add `README.md` (title, date and outlet, link, status, one-line summary, link to `meta.yaml`) and, if ASRP may keep
   the text, `article.ru.md` with the original. Machine translations go in `article.en/es/de.md` and are labelled so.
4. Regenerate and check:
   ```
   python3 tools/build_press.py
   python3 tools/build_knowledge_views.py
   npm ci && node scripts/build-index.mjs
   python3 -m unittest discover -s tests
   ```
5. A knowledge record for the new piece is made under the ASRP knowledge standard (writer and verifier are different
   agents); until then the piece shows "no knowledge record" and the checker may warn (K18).

## Change a status
Edit the piece's `meta.yaml` (`status`, `status_note`, `original_source_url`), then regenerate. The registry, counts and
pictures follow from it.

## Rules
Commit messages follow Conventional Commits. Do not hand-edit generated files ([AGENTS.md](AGENTS.md) lists them).
Pages come in English and Russian twins with the same content.
