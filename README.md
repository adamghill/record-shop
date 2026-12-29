# record-shop

One small Django app, a record shop with reviews, written twice:

- `stock/`: plain Django.
- `remix/`: the same app with other libraries, for people who would rather write it that way.

Both have the same URLs and the same database migration, and pass the same tests
(`tests/test_records.py`).

| | stock | remix | library |
|---|---|---|---|
| Settings | `config/settings.py` | `django.toml` | [dj-toml-settings](https://github.com/adamghill/dj-toml-settings) |
| Database | SQLite pragmas by hand | `dj_lite.backend` | [dj-lite](https://github.com/adamghill/dj-lite) |
| Models | `records/models.py` | type annotations | [dj-typed-models](https://github.com/adamghill/dj-typed-models) (experimental) |
| Views | `records/views.py` | `@render_html`, `@render_json` | [django-fbv](https://django-fbv.adamghill.com) |
| Templates | `{% if %}`, `{% for %}` | `dj-if`, `dj-for` | [dj-angles](https://dj-angles.adamghill.com) |
| More by this artist | model method called in the view | called in the template with `<dj-call>` | dj-angles |
| Review form without a page reload | `static/js/reviews.js` | `<ajax-form>` | dj-angles |
| CSS | two files | one combined file | [dj-cinch](https://github.com/adamghill/dj-cinch) |
| Review email | sent during the request | sent after the response | [dj-raincheck](https://github.com/adamghill/dj-raincheck) |

Each library works without the others, so take only the ones you like.

dj-raincheck doesn't store its work, so an email is lost if the process stops first. Use a task
queue for anything that has to happen.

## Run it

```bash
just sync
just serve remix   # or: just serve stock
just test          # the same tests against both
just check         # lint and test
```

CSS is combined only when `DEBUG` is off, so `just serve` shows two files in both versions.

## With dj-bebop

`just test-bebop stock` and `just test-bebop remix` run the same tests with
[dj-bebop](https://github.com/adamghill/dj-bebop) installed. They need dj-bebop, dj-mint,
dj-fresco and dj-encore checked out next to this repo, and Rust.

## License

[MIT](LICENSE)
