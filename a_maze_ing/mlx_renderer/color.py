"""Color conversion helpers."""


class Color:
    """A color stored as a single integer."""
    def __init__(self, color: int):
        """Store the color.

        Args:
            color: Packed color.
        """
        self.color: int = color

    @staticmethod
    def RgbToHex(r: int, g: int, b: int) -> int:
        """Pack three channels into an integer.

        Args:
            r: Red.
            g: Green.
            b: Blue.

        Returns:
            The packed color.
        """
        return (r * 65536) + (g * 255) + b

    @staticmethod
    def HexToRgb(color: int) -> tuple[int, int, int]:
        """Split a color into its bytes.

        Args:
            color: Packed color.

        Returns:
            The high, middle and low bytes.
        """
        b: int = (color >> 16) & 0xFF
        g: int = (color >> 8) & 0xFF
        r: int = color & 0xFF
        return (b, g, r)

    @staticmethod
    def HexToList(color: int) -> list[int]:
        """Convert a color to pixel bytes.

        Args:
            color: Packed color.

        Returns:
            The three color bytes followed by alpha 255.
        """
        b, g, r = Color.HexToRgb(color)
        return [b, g, r, 255]

    @classmethod
    def fromRGB(cls, r: int, g: int, b: int) -> "Color":
        """Build a color from channels.

        Args:
            r: Red.
            g: Green.
            b: Blue.

        Returns:
            The new color.
        """
        return cls(cls.RgbToHex(r, g, b))

    def b(self) -> int:
        """Get the high byte of the color.

        Returns:
            Value from 0 to 255.
        """
        return self.HexToRgb(self.color)[0]

    def g(self) -> int:
        """Get the middle byte of the color.

        Returns:
            Value from 0 to 255.
        """
        return self.HexToRgb(self.color)[1]

    def r(self) -> int:
        """Get the low byte of the color.

        Returns:
            Value from 0 to 255.
        """
        return self.HexToRgb(self.color)[2]

    def to_list(self) -> list[int]:
        """Convert this color to pixel bytes.

        Returns:
            The three color bytes followed by alpha 255.
        """
        b, g, r = self.HexToRgb(self.color)
        return [b, g, r, 255]
