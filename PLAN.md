# Inventory Manager — Project Plan

## v0.1 (released Dec 20, 2026)
Validation in `Producto.__init__`, data integrity (duplicate prevention and atomic saving),
product deletion, queries (low stock and total value), integration test,
English CLI built with argparse, English README, CI, LICENSE and the v0.1.0 tag.

## Status
- [x] Git, .gitignore, pytest.ini, GitHub repository
- [x] Shared `normalizar_texto` (collapses whitespace), used for searching and filtering
- [x] Duplicate product names rejected when loading and saving
- [x] Validation in `Producto.__init__`
- [x] Atomic saving (temporary file + `os.replace`), with failure tests using monkeypatch
- [x] `eliminar_producto`
- [x] `productos_bajo_stock` and `valor_total_inventario`
- [x] Shared `validar_lista_productos` (refactoring)
- [x] Docstrings for gestion.py
- [x] Integration test: load, operate, save and reload
- [x] CLI design
- [x] Error messages translated to English
- [x] CLI with argparse and its tests
- [x] README (EN), GitHub Actions, LICENSE, v0.1.0 tag, public repository
- [x] Verified by cloning into a clean folder

## Decision log
| Date | Decision | Reason |
|---|---|---|
| Dec 16 | Validate in `__init__` and at the boundaries; properties deferred to v0.2 | Prevents invalid products from being created without rewriting the tests that mutate attributes |
| Dec 17 | Generic `normalizar_texto` in validaciones.py, collapsing internal whitespace | One definition of "the same text"; base module with no dependencies |
| Dec 17 | Duplicates raise ValueError instead of being silently removed | Never lose data without warning |
| Dec 17 | `from_dict` keeps its own validation | Only it can detect missing or extra keys |
| Dec 17 | Atomic saving; on failure the temporary file is removed and the error propagates | The CLI decides what to show |
| Dec 17 | `eliminar_producto` returns the removed product, raises ValueError if missing and removes by identity; confirmation belongs to the CLI | Separate logic from interface |
| Dec 17 | `productos_bajo_stock`: default threshold 3, inclusive (<=) | Business decision by the author |
| Dec 17 | `valor_total_inventario` sums without rounding; the CLI formats the result | float is already limited; Decimal is on the roadmap |
| Dec 18 | Stock movements log excluded from v0.1 | Needs a new model, data format and calculation; several days of work |
| Dec 18 | `validar_lista_productos` lives in producto.py | Imported by gestion and inventario_json without circular imports |
| Dec 18 | CLI with argparse subcommands: list, search, add, stock, delete, filter, low-stock, total-value | One command per function in gestion.py |
| Dec 18 | v0.1: CLI, error messages and README in English; internal code still in Spanish | Consistent user-facing language without risking the release |
| Dec 18 | Default file inventario.json; `--file` option | Tests always use tmp_path |
| Dec 18 | `delete` asks for confirmation; `--yes` skips it | Prevents human error; allows scripts and tests |
| Dec 18 | Missing file: `list` shows an empty inventory with a warning; `add` creates it. Corrupted JSON is always an error | Never overwrite recoverable data |
| Dec 18 | The CLI catches errors, shows a message and exits with code 1 | Readable for users, standard for scripts |
| Dec 19 | New code (main.py, its tests and docstrings) written in English | Avoid translating it again in v0.2 |
| Dec 19 | Shared `--file` option through a parent parser | Declared once for all eight commands |
| Dec 19 | One `run_<command>` function per command; `main` only dispatches | Readable and testable; errors handled in one place |
| Dec 19 | `load_products` helper; `add` loads without the missing-file warning | Avoid repeating the loading block; creating the file is normal for `add` |
| Dec 19 | The CLI formats products itself instead of using `__str__` | Output in English; display is the interface's job |
| Dec 19 | `search` and `stock` on a missing product raise an error (exit code 1) | Consistent with the rest of the error handling |
| Dec 19 | Cancelling `delete` returns exit code 0 | The user chose not to delete; it is not a failure |
| Dec 19 | `inventario.json` added to .gitignore | Local data must not be published |
| Dec 20 | Roadmap: SQLite (v0.2), FastAPI (v0.3), frontend (v0.4); JSON kept for import/export | Full backend project without discarding existing work |
| Dec 20 | MIT License | Standard permissive license for a portfolio project |
| Dec 20 | CI with GitHub Actions on Python 3.10–3.14 | Verifies the documented minimum Python version |
| Dec 20 | v0.1.0 released | Sprint goal met |
| Dec 22 | Internal code translated to English before adding SQLite | New code is written in English from the start; renaming is not mixed with behavior changes |
| Dec 22 | JSON keys stay in Spanish | They are part of the saved data: files created with v0.1 must still open. The format will be reviewed with `import`/`export` |

## Roadmap
### v0.2 — SQLite and a more robust model (1.5–2 weeks)
- SQLite storage (sqlite3 module), one query per operation
- Unique product names enforced with a UNIQUE constraint; atomic changes with transactions
- JSON kept for import/export: new `import` and `export` commands
- Migration of the existing JSON inventory
- [x] Translate internal code to English (names, modules, docstrings, tests)
- Properties with setters or dataclasses; Decimal or integer cents for prices
- Avoid double validation in `from_dict`
- Custom ProductNotFound exception; accent-insensitive matching with unicodedata
- Recycle bin to restore deleted products
- Error messages without "index 0" when validating a single product

### v0.3 — REST API with FastAPI (1.5–2 weeks)
- Endpoints for every inventory operation
- Request validation and consistent error responses
- Tests with FastAPI's test client

### v0.4 — Web frontend (1–2 weeks)
- Web page that uses the API (HTML, CSS and JavaScript)

### Later
- Per-product minimum stock; stock movements log and reorder point
- Merge stock when adding an existing product
- `--dry-run` option for commands that modify the inventory
- Unique temporary file names (tempfile); .bak backup copies

## Next projects
- Sales analysis (Pandas, SQL and data visualization)
- Network monitor (sockets, DNS, ICMP, history and alerts)