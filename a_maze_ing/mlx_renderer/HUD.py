"""HUD text drawn with a 5x7 bitmap font."""

from .image import Image
import typing

FONT_5X7: dict[str, typing.Any] = {
    "0": (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    "1": (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "2": (0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    "3": (0b11110, 0b00001, 0b00001, 0b01110, 0b00001, 0b00001, 0b11110),
    "4": (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    ".": (0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00100),
    " ": (0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000),
    "a": (0b00000, 0b00000, 0b01110, 0b00001, 0b01111, 0b10001, 0b01111),
    "c": (0b00000, 0b00000, 0b01111, 0b10000, 0b10000, 0b10000, 0b01111),
    "e": (0b00000, 0b00000, 0b01110, 0b10001, 0b11111, 0b10000, 0b01110),
    "g": (0b00000, 0b00000, 0b01111, 0b10001, 0b01111, 0b00001, 0b01110),
    "h": (0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b10001, 0b10001),
    "i": (0b00100, 0b00000, 0b01100, 0b00100, 0b00100, 0b00100, 0b01110),
    "l": (0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "n": (0b00000, 0b00000, 0b10110, 0b11001, 0b10001, 0b10001, 0b10001),
    "o": (0b00000, 0b00000, 0b01110, 0b10001, 0b10001, 0b10001, 0b01110),
    "p": (0b00000, 0b00000, 0b11110, 0b10001, 0b11110, 0b10000, 0b10000),
    "q": (0b00000, 0b00000, 0b01111, 0b10001, 0b01111, 0b00001, 0b00001),
    "r": (0b00000, 0b00000, 0b10110, 0b11001, 0b10000, 0b10000, 0b10000),
    "s": (0b00000, 0b00000, 0b01111, 0b10000, 0b01110, 0b00001, 0b11110),
    "t": (0b01000, 0b01000, 0b11111, 0b01000, 0b01000, 0b01001, 0b00110),
    "u": (0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b10011, 0b01101),
}


class HUD:
    """A fixed line of text, prepared once."""
    _text: str
    _width: int
    _height: int
    _scale: int
    _bitmap: list[list[bool]]

    def __init__(self, text: str, scale: int = 2) -> None:
        """Build the bitmap of the text.

        Args:
            text: Text to show; unknown characters are blank.
            scale: Pixel size of each font dot.
        """
        self._text = text
        self._width = len(text) * (5 + 1)
        self._height = 7
        self._scale = scale
        self._bitmap = [
            [False for _ in range(self._width)] for _ in range(self._height)
        ]
        cursor_x = 0
        advance = (5 + 1)
        for ch in text.lower():
            glyph = FONT_5X7.get(ch, FONT_5X7[" "])
            for row_idx, row_bits in enumerate(glyph):
                for col_idx in range(5):
                    self._bitmap[row_idx][cursor_x + col_idx] =\
                        row_bits & (1 << (4 - col_idx))
            cursor_x += advance

    def draw_scaled(
        self,
        target_img: Image,
        dst_x: int,
        dst_y: int,
        color: int
    ) -> None:
        """Draw the text.

        Args:
            target_img: Image to draw into.
            dst_x: Left position.
            dst_y: Top position.
            color: Packed color.
        """
        for y in range(self._height):
            py = dst_y + y * self._scale
            for x in range(self._width):
                px = dst_x + x * self._scale
                if self._bitmap[y][x]:
                    target_img.put_rect(px, py, px + self._scale,
                                        py + self._scale, color)

    def get_width(self) -> int:
        """Get the drawn width.

        Returns:
            Width in pixels.
        """
        return self._width * self._scale
