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
        bytes_per_pixel = data["bpp"] // 8
        offset = self._get_offset(x, y, data["size_line"], bytes_per_pixel)
        
        c = Color(color)
        data["addr"][offset] = c.r()
        data["addr"][offset + 1] = c.r()
        data["addr"][offset + 2] = c.r()
        data["addr"][offset + 3] = c.r()
