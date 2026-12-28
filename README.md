# docs-b

- `docs` is a very popular directory name, so this is `docs-b`
- There is a nested `docs-b` directory so the project can easily ship as a wheel
- The `library` directory is for finished PDFs (they are left out of git and the wheel)
- The `plans` directory is for plan files that request documentation be made
- `send_to_reader.py` sends the finished PDFs to a better reader

## Two cases for documentation

1. Legit docs for your app

2. Docs for yourself, not in source control (install into `.vscode/` instead). **This is `docs-b`**
    - plan files for an agent to read and create documentation in markdown files
    - mkdocs setup to combine markdown documentation into PDF documents
    - ability to email the resulting PDF to a reader for easier consumption

## Run in this project

Run everything from the project root (the outer `docs-b` folder).

1. One-time setup:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r docs-b/requirements.txt
playwright install --with-deps chromium
```

`playwright` installs the browser used to make the PDF. `--with-deps` also installs the system packages it needs, so it may ask for sudo.

2. Build a PDF from any folder of markdown files. There is no config to edit, just set these variables:

| Variable | What it does |
|---|---|
| `DOCS_DIR` | Folder of markdown files to build, as an absolute path (required) |
| `SITE_NAME` | Title on the cover (default: `docs`) |
| `PDF_OUTPUT` | Where to save the PDF, as an absolute path |

```sh
DOCS_DIR=/path/to/your/docs SITE_NAME="My Docs" \
PDF_OUTPUT="$PWD/docs-b/library/my-docs.pdf" \
    mkdocs build -f docs-b/docs-b.yml -d "$(mktemp -d)"
```

Every markdown file in the folder is included, with a cover, a contents page and PDF bookmarks. The HTML goes to a temp folder, so you only keep the PDF.

3. To email the PDF, copy `.env.example` to `.env`, fill in your values, then:

```sh
python3 docs-b/send_to_reader.py docs-b/library/my-docs.pdf         # to your reader
python3 docs-b/send_to_reader.py docs-b/library/my-docs.pdf --self  # to yourself
```

## Run on a per-repo basis by installing as a wheel

Build the wheel from the project root. It ends up in `dist/`:

```sh
python -m pip install build
python -m build --wheel
```

Then install it into the other project's `.vscode` directory with `--target`:

```sh
python -m pip install dist/bv_docs-1.0.0-py3-none-any.whl \
    --target /opt/whatever-project/.vscode
```

That also installs all of the dependencies into `.vscode`. If you don't want them there, add the `--no-deps` flag:

```sh
python -m pip install dist/bv_docs-1.0.0-py3-none-any.whl \
    --target /opt/whatever-project/.vscode \
    --no-deps
```

### After installing with `--no-deps`

These steps assume you installed into `.vscode` (`--target whatever-project/.vscode`). Run them from the project root, ideally in a virtual environment.

1. Install the dependencies and the browser used to make the PDF (one time):

```sh
pip install -r .vscode/docs-b/requirements.txt
playwright install --with-deps chromium
```

2. To email PDFs, create a `.env` in the project root or in `.vscode/`:

```sh
SENDER_EMAIL=you@yahoo.com
SENDER_APP_PASSWORD=your-app-password
READER_EMAIL=your-reader@kindle.com
```

Use an app password, not your normal account password. The script sends through Yahoo; for another provider, change `SMTP_HOST` in `send_to_reader.py`.

3. Add `.env` to the project's `.gitignore`, since it holds an email password.

4. Build a PDF from any folder of markdown files, then send it:

```sh
DOCS_DIR="$PWD/docs" SITE_NAME="My Docs" PDF_OUTPUT="$PWD/my-docs.pdf" \
    mkdocs build -f .vscode/docs-b/docs-b.yml -d "$(mktemp -d)"

python3 .vscode/docs-b/send_to_reader.py my-docs.pdf         # to your reader
python3 .vscode/docs-b/send_to_reader.py my-docs.pdf --self  # to yourself
```

## Troubleshooting

### The page doesn't render or the PDF build times out

Material for MkDocs loads the Roboto font from Google Fonts. If your machine can't reach it, rendering hangs. `docs-b.yml` already turns off the theme's web fonts to avoid this:

```yaml
theme:
  name: material
  font: false
```

## MANIFEST.in versus pyproject.toml

- `MANIFEST.in` controls what goes into an `sdist` (`.tar.gz`)
- `exclude-package-data` controls what `include-package-data` sweeps into a wheel build

_Note: `include-package-data` is true by default when using `pyproject.toml`._
