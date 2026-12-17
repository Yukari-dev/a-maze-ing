class Color:
    def __init__(self, color: int):
        self.color: int = color

    @staticmethod
    def RgbToHex(r: int, g: int, b: int) -> int:
        return (r * 65536) + (g * 255) + b

    @staticmethod
    def HexToRgb(color: int) -> tuple[int, int, int]:
        b: int = (color >> 16) & 0xFF
        g: int = (color >> 8) & 0xFF
        r: int = color & 0xFF
        return (b, g, r)
    
    @staticmethod
    def HexToList(color: int) -> list[int, int, int, int]:
        b, g, r = Color.HexToRgb(color)
        return [b, g, r, 255]
    
    @classmethod
    def fromRGB(cls, r: int, g: int, b: int) -> Color:
        return cls(cls.RgbToHex(r, g, b))

    def b(self) -> int:
        return self.HexToRgb(self.color)[0]
    
    def g(self) -> int:
        return self.HexToRgb(self.color)[1]

    def r(self) -> int:
        return self.HexToRgb(self.color)[2]

    def to_list(self) -> list:
        b, g, r = self.HexToRgb(self.color)
        return [b, g, r, 255]
