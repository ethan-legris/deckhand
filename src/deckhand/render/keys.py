"""Key image rendering.

Placeholder-quality on purpose: glyphs are drawn with primitives so the project has no
asset dependency yet. Real icon files in `assets/icons/<name>.png` take precedence once
they exist (see docs/ROADMAP.md, step 2).
"""

from __future__ import annotations

import zlib
from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from deckhand.core.model import AppEntry, Layout, Slot, SlotKind

BACKGROUND = (30, 30, 34)
ACTION_BG = (44, 46, 54)
SELECTED = (240, 240, 245)
FOREGROUND = (235, 235, 240)

_PALETTE = [
    (88, 101, 242),  # blurple
    (27, 117, 187),
    (29, 185, 84),
    (233, 84, 32),
    (181, 70, 160),
    (231, 169, 22),
    (22, 160, 160),
    (200, 60, 70),
]
_FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "DejaVuSans-Bold.ttf",
)


@lru_cache(maxsize=16)
def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in _FONT_CANDIDATES:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def app_color(app_id: str) -> tuple[int, int, int]:
    """A stable colour per application, until real logos are provided."""
    return _PALETTE[zlib.crc32(app_id.encode()) % len(_PALETTE)]


class KeyRenderer:
    """Draws one square key image per slot."""

    def __init__(self, size: int, assets_dir: Path | None = None) -> None:
        self.size = size
        self.assets_dir = assets_dir

    # -- public API ------------------------------------------------------------------

    def render_layout(self, layout: Layout, apps: Mapping[str, AppEntry]) -> list[Image.Image]:
        return [self.render_slot(slot, apps.get(slot.app_id or "")) for slot in layout.slots]

    def render_slot(self, slot: Slot, app: AppEntry | None = None) -> Image.Image:
        image = Image.new("RGB", (self.size, self.size), BACKGROUND)
        draw = ImageDraw.Draw(image)
        match slot.kind:
            case SlotKind.EMPTY:
                return image
            case SlotKind.APP:
                self._draw_app(draw, app, slot.app_id or "?")
                if not slot.running:
                    self._draw_launch_hint(draw)
            case SlotKind.ACTION:
                self._draw_action(image, draw, slot, app)
            case SlotKind.SCROLL_PREV | SlotKind.SCROLL_NEXT:
                self._draw_chevron(draw, forward=slot.kind is SlotKind.SCROLL_NEXT)

        if not slot.running or not slot.enabled:
            image = Image.blend(image, Image.new("RGB", image.size, BACKGROUND), 0.6)
        if slot.selected:
            ImageDraw.Draw(image).rounded_rectangle(
                (1, 1, self.size - 2, self.size - 2),
                radius=self.size // 8,
                outline=SELECTED,
                width=max(2, self.size // 24),
            )
        return image

    # -- drawing ---------------------------------------------------------------------

    def _draw_app(self, draw: ImageDraw.ImageDraw, app: AppEntry | None, app_id: str) -> None:
        s = self.size
        draw.ellipse((s * 0.18, s * 0.18, s * 0.82, s * 0.82), fill=app_color(app_id))
        initial = (app.name if app else app_id)[:1].upper()
        self._centered_text(draw, initial, (s / 2, s / 2), int(s * 0.36))

    def _draw_launch_hint(self, draw: ImageDraw.ImageDraw) -> None:
        s = self.size
        x, y, r = s * 0.8, s * 0.8, s * 0.12
        draw.ellipse((x - r, y - r, x + r, y + r), fill=FOREGROUND)
        triangle = [(x - r * 0.35, y - r * 0.55), (x - r * 0.35, y + r * 0.55), (x + r * 0.6, y)]
        draw.polygon(triangle, fill=BACKGROUND)

    def _draw_action(
        self, image: Image.Image, draw: ImageDraw.ImageDraw, slot: Slot, app: AppEntry | None
    ) -> None:
        s = self.size
        draw.rounded_rectangle((2, 2, s - 3, s - 3), radius=s // 8, fill=ACTION_BG)
        action = slot.action
        if action is None:
            return
        if app is not None:  # app badge, top-left: ties the feature to its application
            r = s * 0.1
            box = (s * 0.08, s * 0.08, s * 0.08 + 2 * r, s * 0.08 + 2 * r)
            draw.ellipse(box, fill=app_color(app.app_id))
        if not self._draw_glyph(draw, action.icon or action.id):
            self._wrapped_label(draw, action.label)
            return
        self._centered_text(draw, action.label, (s / 2, s * 0.88), int(s * 0.13))

    def _draw_glyph(self, draw: ImageDraw.ImageDraw, name: str) -> bool:
        s = self.size
        cx, cy, u = s / 2, s * 0.45, s * 0.2
        fg = FOREGROUND
        match name:
            case "play_pause":
                triangle = [(cx - u * 1.2, cy - u), (cx - u * 1.2, cy + u), (cx - u * 0.1, cy)]
                draw.polygon(triangle, fill=fg)
                draw.rectangle((cx + u * 0.3, cy - u, cx + u * 0.6, cy + u), fill=fg)
                draw.rectangle((cx + u * 0.9, cy - u, cx + u * 1.2, cy + u), fill=fg)
            case "previous":
                draw.rectangle((cx - u * 1.1, cy - u, cx - u * 0.8, cy + u), fill=fg)
                triangle = [(cx + u * 1.1, cy - u), (cx + u * 1.1, cy + u), (cx - u * 0.6, cy)]
                draw.polygon(triangle, fill=fg)
            case "next":
                draw.rectangle((cx + u * 0.8, cy - u, cx + u * 1.1, cy + u), fill=fg)
                triangle = [(cx - u * 1.1, cy - u), (cx - u * 1.1, cy + u), (cx + u * 0.6, cy)]
                draw.polygon(triangle, fill=fg)
            case _:
                return False
        return True

    def _draw_chevron(self, draw: ImageDraw.ImageDraw, forward: bool) -> None:
        s = self.size
        cx, cy, u = s / 2, s / 2, s * 0.18
        sign = 1 if forward else -1
        tip, back = cx + sign * u * 0.6, cx - sign * u * 0.6
        draw.line(
            [(back, cy - u), (tip, cy), (back, cy + u)],
            fill=FOREGROUND,
            width=max(3, s // 16),
            joint="curve",
        )

    def _wrapped_label(self, draw: ImageDraw.ImageDraw, label: str) -> None:
        words = label.split() or [label]
        lines = [w[:9] for w in words][:3]
        font_size = int(self.size * 0.16)
        total = len(lines) * font_size * 1.2
        y = self.size / 2 - total / 2 + font_size * 0.6
        for line in lines:
            self._centered_text(draw, line, (self.size / 2, y), font_size)
            y += font_size * 1.2

    @staticmethod
    def _centered_text(
        draw: ImageDraw.ImageDraw, text: str, center: tuple[float, float], size: int
    ) -> None:
        draw.text(center, text, fill=FOREGROUND, font=_font(size), anchor="mm")
