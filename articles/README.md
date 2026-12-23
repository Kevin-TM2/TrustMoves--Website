# Area guides

One guide per area, shown under Moving advice. A new one is added each week. When every area has one, the oldest is refreshed.

Each `articles/<slug>.json` holds:

- `area`: the name of its page in `site/areas`, such as `islington`
- `slug`, `title` (75 characters at most), `description` (90 to 165 characters)
- `date`: when it was first published. `checked`: when its facts were last checked. Both `YYYY-MM-DD`
- `body`: HTML with `p`, `h2` (each with an `id`), `h3`, `ul`, `ol`, `li`, `strong`, `a` and `blockquote` only
- `updates`: local works or changes, each with `text`, `until` (it disappears after this date) and `url`
- `sources`: a list of `[name, link]`, with at least one official source

Publish with `python3 tools/articles.py publish articles/<slug>.json`.
