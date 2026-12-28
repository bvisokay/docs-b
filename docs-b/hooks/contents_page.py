"""Generate a contents page at build time, so docs folders don't need an index.md.

A folder that has its own top-level index.md or README.md keeps it.
"""
from mkdocs.plugins import event_priority
from mkdocs.structure.files import File

_nav = None
_generated = False


def on_files(files, config, **kwargs):
    global _generated
    has_index = any(files.get_file_from_path(name) for name in ("index.md", "README.md"))
    _generated = not has_index and not config.nav
    if _generated:
        files.append(File.generated(config, "index.md", content="---\ntitle: Table of Contents\n---\n"))
    return files


def on_nav(nav, **kwargs):
    global _nav
    _nav = nav


@event_priority(200)  # must run before mkdocs-exporter (100), which adds the cover
def on_page_markdown(markdown, page, config, **kwargs):
    if _generated and page.file.src_uri == "index.md":
        return "# Contents\n\n" + "\n".join(_lines(_nav.items, config)) + "\n"
    return markdown


def _lines(items, config, depth=0):
    indent = "    " * depth
    for item in items:
        if item.is_section:
            yield f"{indent}- **{item.title}**"
            yield from _lines(item.children, config, depth + 1)
        elif item.is_page and item.file.src_uri != "index.md":
            yield f"{indent}- {_title(item, config)}"


def _title(page, config):
    """The note's front matter title, or its file name (same as the PDF bookmarks)."""
    page.read_source(config)  # other pages aren't loaded yet when this one is built
    name = page.file.name.replace("-", " ").replace("_", " ")
    return page.meta.get("title") or (name.capitalize() if name.lower() == name else name)
