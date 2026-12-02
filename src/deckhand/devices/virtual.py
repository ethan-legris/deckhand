"""An in-memory deck: lets the whole stack run, be tested and be screenshotted without hardware."""

from __future__ import annotations

from PIL import Image

from deckhand.devices.base import DeviceSpec, KeyCallback


class VirtualDeck:
    def __init__(self, spec: DeviceSpec) -> None:
        self._spec = spec
        self._images: dict[int, Image.Image] = {}
        self._callbacks: list[KeyCallback] = []
        self.brightness = 100

    @property
    def spec(self) -> DeviceSpec:
        return self._spec

    def set_key_image(self, index: int, image: Image.Image) -> None:
        if not 0 <= index < self._spec.grid.size:
            raise IndexError(f"key {index} does not exist on {self._spec.model}")
        expected = (self._spec.key_size, self._spec.key_size)
        if image.size != expected:
            raise ValueError(f"expected a {expected} image, got {image.size}")
        self._images[index] = image.copy()

    def set_brightness(self, percent: int) -> None:
        self.brightness = max(0, min(100, percent))

    def clear(self) -> None:
        self._images.clear()

    def on_key(self, callback: KeyCallback) -> None:
        self._callbacks.append(callback)

    def close(self) -> None:
        self._callbacks.clear()

    def press(self, index: int) -> None:
        """Simulate a press followed by a release."""
        for pressed in (True, False):
            for callback in self._callbacks:
                callback(index, pressed)

    def snapshot(self, gap: int = 10, margin: int = 16, scale: int = 1) -> Image.Image:
        """Render the current key images as one picture, like looking at the device."""
        grid, size = self._spec.grid, self._spec.key_size
        width = margin * 2 + grid.cols * size + (grid.cols - 1) * gap
        height = margin * 2 + grid.rows * size + (grid.rows - 1) * gap
        canvas = Image.new("RGB", (width, height), (24, 24, 27))
        for index, image in self._images.items():
            col, row = grid.position(index)
            canvas.paste(image, (margin + col * (size + gap), margin + row * (size + gap)))
        if scale != 1:
            canvas = canvas.resize((width * scale, height * scale), Image.Resampling.NEAREST)
        return canvas
