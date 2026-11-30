"""Renders slide content into a .pptx. Uses templates/icertis.pptx when present."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "icertis.pptx"


def render_deck(slides: list[dict], out_path: Path) -> Path:
    from pptx import Presentation

    prs = Presentation(str(TEMPLATE)) if TEMPLATE.exists() else Presentation()
    title_layout, body_layout = prs.slide_layouts[0], prs.slide_layouts[1]
    for i, s in enumerate(slides):
        slide = prs.slides.add_slide(title_layout if i == 0 else body_layout)
        slide.shapes.title.text = s.get("title", "")
        bullets = s.get("bullets", [])
        body = [p for p in slide.placeholders if p.placeholder_format.idx == 1]
        if body:
            tf = body[0].text_frame
            tf.text = bullets[0] if bullets else ""
            for b in bullets[1:]:
                tf.add_paragraph().text = b
    prs.save(str(out_path))
    return out_path
