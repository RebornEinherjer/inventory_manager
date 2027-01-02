# Inventory Manager — Project Plan

## v0.1 (released Dec 20, 2026)
Validation in `Producto.__init__`, data integrity (duplicate prevention and atomic saving),
product deletion, queries (low stock and total value), integration test,
English CLI built with argparse, English README, CI, LICENSE and the v0.1.0 tag.

## v0.2.0 (released Dec 25, 2026)
SQLite storage with constraints and transactions, one query per operation, prices in cents,
JSON import and export, recycle bin (delete, trash, restore) and all code in English.

## v0.3.0 (released Dec 28, 2026)
REST API with FastAPI: list, get, add, change stock and delete products, with consistent errors
(404, 409, 422), maximum price and stock, ProductNotFound and DuplicateProduct, and Python 3.11+.

## v0.4.0 (released Jan 2, 2027)
Web page in plain HTML, CSS and JavaScript that uses the API: search, add, edit, change stock,
delete with confirmation and "Undo", and a card layout for small screens. New endpoints to edit and restore a product.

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
| Dec 23 | Prices stored as integer cents, converted with `round` | SQLite has no exact decimal type; integers can be summed exactly. `int` would truncate 19.99 to 1998 |
| Dec 23 | `name_key` column with UNIQUE, next to `name` | SQLite cannot call `normalize_text`; the original name is kept for display |
| Dec 23 | Separate `id` as primary key | The name can change; future tables need a stable reference |
| Dec 23 | Database functions receive the connection | Tests use `:memory:`; only the CLI opens a real file |
| Dec 23 | Recycle bin confirmed for v0.2; accent-insensitive names moved to Later | Accents are an uncommon case and do not block anything |
| Dec 24 | Every command except `add` and `import` fails if the file does not exist (replaces the Dec 18 decision) | A mistyped path must not create an empty database or look like lost data |
| Dec 24 | Low stock, total value and category filters run in SQL | Only the needed rows are read; Python does not build the whole inventory |
| Dec 24 | `category_key` column instead of `LOWER(category)` | `LOWER` ignores accented letters and repeated spaces |
| Dec 24 | In-memory functions from v0.1 (inventory.py) removed | Nothing used them after moving to SQL; they remain in the history and in the v0.1.0 tag |
| Dec 24 | `insert_product` validates the product again | Attributes can be changed after creating it; SQLite would accept a stock of 2.5 |
| Dec 24 | `export` asks before overwriting a file; `--yes` skips it | Never lose data without warning; same behavior as `delete` |
| Dec 24 | `import` keeps the valid products and reports every skipped one, with exit code 1 if any was skipped | One bad item should not block the rest, and nothing is dropped silently |
| Dec 24 | The CLI is kept after the web frontend, without new features beyond import/export and the recycle bin | Useful for backups and scripts; new work goes to the API |
| Dec 25 | Deleting sets `deleted_at` instead of removing the row | Mistakes can be undone; the row keeps its `id` and data |
| Dec 25 | Partial unique index on `name_key` for active products, instead of UNIQUE on the column | A deleted name can be used again, and the database still rejects active duplicates |
| Dec 25 | `restore` recovers the most recently deleted product with that name | Several deleted products can share a name; the last one is the likeliest mistake |
| Dec 25 | If the name is taken, `restore` fails and `--as` restores it under a new name | Nothing is overwritten and the user always has a way out |
| Dec 25 | Stricter model, ProductNotFound and single validation in `from_dict` moved to v0.2.1 | Internal improvements that users do not notice; releasing first |
| Dec 26 | v0.2.1 dropped: ProductNotFound moves to v0.3, properties and single validation in `from_dict` to Later (replaces the Dec 25 decision) | The API only needs ProductNotFound; the rest does not block it |
| Dec 26 | v0.3.0 covers listing, getting, adding, changing stock and deleting; category filter, low stock, total value and recycle bin endpoints are deferred | Smaller first release while learning FastAPI; the database functions already exist, so adding them later is quick |
| Dec 26 | Price and stock get a maximum, checked when adding a product and again on the result of a stock change | SQLite integers are limited to 64 bits: larger values crash `add`, and an overflow in `stock` breaks `list` for the whole inventory |
| Dec 26 | `ProductNotFound` inherits from `Exception`, not `ValueError` | A forgotten `except` fails loudly; as a `ValueError` it would be handled as invalid data without anyone noticing |
| Dec 26 | Target dates for v0.3.0 and v0.4 are indicative; if late, cut features or move the date, never tests or review | Quality comes before the date |
| Dec 26 | The API opens one database connection per request and closes it at the end, instead of sharing one | `sqlite3` connections cannot be used from another thread, and a shared one would mix transactions; opening it costs about 0.1 ms |
| Dec 27 | Python 3.10 dropped; the minimum is now 3.11 (replaces the Dec 20 decision) | It no longer receives security fixes and current FastAPI versions require 3.11 |
| Dec 27 | The API uses English field names | It is a new interface; the Spanish keys only exist to open v0.1 files |
| Dec 28 | Maximum price and stock are checked in Python only, not in the table | They are chosen limits that may change; a table constraint would need a migration to change them |
| Dec 28 | The API receives the change in stock (`quantity`), not the final value | Two sales at the same time are both applied; a sale without enough stock is rejected |
| Dec 28 | Deleting through the API returns the deleted product with a 200, instead of an empty 204 | The web page can show what was deleted and offer to undo it |
| Dec 28 | Product names in API paths accept slashes (`{name:path}`) | A product such as `A/B cable` could be added but not read, changed or deleted |
| Dec 28 | Users, permissions and deployment go in their own version, v0.5, after the web page | The goal is an app that could really be used; security should not be rushed, and nothing goes online without it |
| Dec 28 | v0.4 uses plain HTML, CSS and JavaScript, in `web/index.html`, `web/styles.css` and `web/app.js` | One page does not need a framework, and the basics come first |
| Dec 28 | FastAPI serves the web page too | One command starts everything; from another address, the browser would block the requests (CORS) |
| Dec 28 | Deleting in the page has no confirmation and offers "Undo"; it needs an endpoint to restore a product. If v0.4 runs late, a confirmation replaces it | Faster to use and still reversible; adding the product again would leave the old one in the recycle bin |
| Dec 28 | Visual style inspired by Vercel, light only: black, white and grays, thin borders, no shadows, Geist font, black main button; color only for low stock and errors | Sober look, and color always means that something needs attention |
| Dec 28 | Colors, font sizes and spacing are defined once, when the table is built, and reused in the whole page | Consistent from the start; changing one value updates every use |
| Dec 28 | The page is in English and shows prices without a currency symbol, with thousands separators | Same language as the project, which does not define a currency |
| Dec 28 | pytest covers the API and that the page loads; the interface is checked with a manual list | Automated JavaScript tests can wait |
| Dec 28 | Dark theme only, with a white main button; the rest of the style stays the same (replaces the light theme decided the same day) | The author prefers it and it causes less glare; colors are CSS variables, so a light version can be added later |
| Dec 28 | One page with a single table for the whole inventory, without pagination or one table per category | Low stock is seen at a glance; pagination would also need changes in the API and the search |
| Dec 28 | The search matches the name and the category, and shows a message when nothing matches | Typing "gaming" already works as a category filter; an empty table would look like an error |
| Dec 30 | Products with no stock are shown in red and low stock in amber | Out of stock is more urgent than running low |
| Dec 30 | v0.5 is split: first the deployment on a local Linux virtual machine, then users and the public deployment in v0.6 (replaces the scope set on Dec 28) | The deployment can be practiced for free and without risk; the app is not published on the internet until it has sign in |
| Dec 30 | The sales analysis will be a separate project that can read the data of this one | Each project can be understood and used on its own, and together they show two systems working with each other |
| Dec 30 | The search filters the list already loaded in the page, without asking the API (exception to the Dec 24 decision on SQL filters) | The page already has every product, so the result is immediate while typing |
| Dec 31 | Stock is changed with − and + in each row, or by typing the new number; the page sends the difference to the API | Buttons alone would need 1,230 clicks to go from 1,250 to 20 |
| Dec 31 | An empty or invalid stock is not saved and the previous number comes back | An empty box counts as 0 and would erase the stock without warning |
| Dec 31 | Deleting asks for confirmation and also offers "Undo" (replaces the Dec 28 decision of no confirmation) | New users know what will happen before it does, and a mistake can still be undone |
| Dec 31 | A product is restored with `POST /products/{name}/restore` | Same style as `/stock`; it reuses `restore_product` and recovers the last one deleted with that name |
| Dec 31 | Editing a product (name, price and category) is added to v0.4 | Changing a price is essential in an inventory; before, the product had to be deleted and added again |
| Dec 31 | `PATCH /products/{name}` edits a product but not its stock | The stock already has its own endpoint, so editing a price cannot overwrite a stock change |
| Dec 31 | The "Undo" notice has no time limit: it stays until it is used, closed or replaced by another deletion | Once it is gone, the page has no other way to recover a product |
| Dec 31 | A recycle bin in the page is the first improvement after v0.4 | It is the complete solution: any deleted product can be recovered, not only the last one |
| Jan 2 | On screens up to 600px wide, each product is shown as a card instead of a table row | Everything is visible without moving the table sideways, which would hide the price and the buttons |
| Jan 2 | The row buttons and the stock box have an accessible name with the product | A screen reader would only say "Edit, Delete, Edit, Delete" |

## Roadmap
### v0.2 — SQLite and a more robust model (1.5–2 weeks)
- [x] SQLite storage (sqlite3 module), one query per operation
- [x] Unique product names enforced with a UNIQUE constraint; atomic changes with transactions
- [x] CLI running on SQLite
- [x] JSON kept for import/export: new `import` and `export` commands
- [x] Migration of the existing JSON inventory with `import`
- [x] Translate internal code to English (names, modules, docstrings, tests)
- [x] Integer cents for prices
- [x] Recycle bin to restore deleted products
- [x] Error messages without "index 0" when validating a single product

### v0.3 — REST API with FastAPI (target: Dec 29)
Request validation, consistent error responses and tests with FastAPI's test client in every endpoint.
- [x] Custom ProductNotFound exception
- [x] List all products
- [x] Get one product, with a 404 if it does not exist
- [x] Add a product, with a maximum price and stock
- [x] Change the stock, with a maximum for the result
- [x] Delete a product
- [x] README and v0.3.0 release

### v0.4 — Web frontend (target: Jan 3)
Small, polished web page that uses the API.
- [x] Price in the `POST /products` response matches the saved one
- [x] Empty page served by FastAPI
- [x] Product table with real data, and the base design (colors, font, sizes and spacing)
- [x] Search by name or category, with a message when nothing matches, filtering the list already loaded in the page (exception to the Dec 24 decision on SQL filters)
- [x] Add a product, showing the API errors (both 422 formats)
- [x] Change the stock
- [x] Delete with confirmation and "Undo"
  - [x] Endpoint to restore a product
  - [x] Delete button in each row
  - [x] Confirmation dialog
  - [x] "Undo" notice
- [x] Edit a product
  - [x] Function and endpoint
  - [x] Dialog in the page
- [x] Mobile layout and final details
- [x] README and v0.4.0 release

### v0.4.1 — Recycle bin in the page
- Endpoint to list the deleted products, and a dialog to see them and restore any of them

### v0.5 — Deployment on a local Linux machine (January)
Run the app as a real service inside a virtual machine, without access from the internet.
- Linux virtual machine with SSH keys, users and permissions
- App running as a service that starts by itself and recovers from failures (systemd)
- Nginx in front of the API
- Firewall with only the needed ports open
- Persistent storage and automatic backups, including a restore test
- Deployment guide in the README

### v0.6 — Users and public deployment (after February)
- Sign up, sign in and passwords stored safely
- One inventory per user: every product has an owner, and names are unique per user
- Schema migration for the new column
- Demo user, so that anyone can try it without signing up
- Two sales of the last unit at the same time: return 422 instead of 500 (stock is already safe thanks to the table constraint)
- Public server with a domain and HTTPS

### v0.7 — Stock movements log (after v0.6)
Needed by the sales analysis: today only the current stock is saved, not how it got there.
- New table with the date, product, quantity, reason (sale, purchase, damage or correction) and unit price of every change
- Endpoint to read the movements

### Later
- API endpoints for the category filter, low stock and total value
- Category drop-down filter in the web page
- Properties with setters or dataclasses
- Avoid double validation in `from_dict`
- Accent-insensitive matching with unicodedata
- Schema migrations for databases that already contain data
- Per-product minimum stock and reorder point
- Merge stock when adding an existing product
- `--dry-run` option for commands that modify the inventory
- Unique temporary file names (tempfile); .bak backup copies

## Next projects
- Sales analysis (Pandas, SQL and data visualization), in its own repository
  - Works alone with any CSV file; developed first with a public dataset
  - Then reads the movements of Inventory Manager and suggests when to restock each product
- Network monitor (sockets, DNS, ICMP, history and alerts)