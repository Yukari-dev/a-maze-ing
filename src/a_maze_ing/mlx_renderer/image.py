from mlx import Mlx
from .color import Color

class Image:
    def __init__(self, width: int, height: int, mlx: Mlx, mlx_ptr: object) -> None:
        self.width: int = width
        self.height: int = height
        self.mlx: Mlx = mlx
        self.mlx_ptr: object = mlx_ptr
        self.image: object = None

        self._create()

    def _create(self):
        self.image = self.mlx.mlx_new_image(self.mlx_ptr, self.width, self.height)

    def get_image(self) -> int:
        return self.image

    def get_data(self) -> dict[str, object]:
        assert self.image is not None
        addr, bpp, size_line, endian = self.mlx.mlx_get_data_addr(self.image)
        return {
            "addr": addr,
            "bpp": bpp,
            "size_line": size_line,
            "endian": endian
        }

    def _get_offset(self, x: int, y: int, size_line: int, bytes_per_pixel: int) -> int:
        return y * size_line + x * bytes_per_pixel

    def put_pixel(self, x: int, y: int, color: int) -> None:
        data: dict[str, object] = self.get_data()
        bpp = data["bpp"] // 8
        offset = self._get_offset(x, y, data["size_line"], bpp)
        
        c = Color(color)
        data["addr"][offset] = c.b()
        data["addr"][offset + 1] = c.g()
        data["addr"][offset + 2] = c.r()
        data["addr"][offset + 3] = 255

    def put_span(self, x: int, y: int, span_size: int, color: int) -> int:
        data: dict[str, object] = self.get_data()
        bpp = data["bpp"] // 8
        span = bytes(Color.HexToList(color)) * span_size
        
        offset = self._get_offset(x, y, data["size_line"], bpp)
        data["addr"][offset: offset + span_size * bpp] = span

    def put_rect(self, x0: int, y0: int, x1: int, y1: int, color: int) -> None:
        if x0 >= x1 or y0 >= y1:
            return
        span_w = x1 - x0
        for y in range(y0, y1):
            self.put_span(x0, y, span_w, color)
