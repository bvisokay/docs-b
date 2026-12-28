"""Add bookmarks (folder > note) to the combined PDF after mkdocs-exporter saves it."""
import logging
import os

from mkdocs.plugins import event_priority
from pypdf import PdfReader, PdfWriter

log = logging.getLogger("mkdocs.hooks.pdf_bookmarks")

_nav = None


@event_priority(-200)
def on_nav(nav, **kwargs):
    global _nav
    _nav = nav


@event_priority(-200)  # must run after mkdocs-exporter (-95 combines the PDF)
def on_post_build(config, **kwargs):
    pdf = config.plugins["exporter"].config["formats"]["pdf"]
    if not pdf["enabled"] or not pdf["aggregator"]["enabled"]:
        return

    path = os.path.join(config.site_dir, pdf["aggregator"]["output"])

    # First PDF page of each note, in the order the exporter combined them.
    starts, total = {}, 0
    for page in _in_order(_nav):
        info = getattr(page, "formats", {}).get("pdf")
        if info:
            starts[page.file.src_uri] = total
            total += info["pages"] - info["skipped_pages"]

    writer = PdfWriter(clone_from=PdfReader(path))
    if len(writer.pages) != total:
        log.warning("PDF has %d pages, expected %d: bookmarks skipped", len(writer.pages), total)
        return

    _add(writer, _nav.items, starts)
    writer.write(path)
    log.info("Added bookmarks for %d notes to '%s'", len(starts), path)


def _in_order(items):
    for item in items:
        if item.is_page:
            yield item
        elif item.is_section:
            yield from _in_order(item.children)


def _add(writer, items, starts, parent=None):
    for item in items:
        if item.is_page and item.file.src_uri in starts:
            writer.add_outline_item(title=item.title or item.file.name, page_number=starts[item.file.src_uri], parent=parent)
        elif item.is_section:
            first = next((starts[p.file.src_uri] for p in _in_order(item.children) if p.file.src_uri in starts), None)
            if first is not None:
                section = writer.add_outline_item(title=item.title, page_number=first, parent=parent)
                _add(writer, item.children, starts, section)
