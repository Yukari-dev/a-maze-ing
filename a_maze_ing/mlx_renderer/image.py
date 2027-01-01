"""Drawing primitives on an MLX image."""

from mlx import Mlx  # type: ignore
from .color import Color


class Image:
    """An MLX image that can be drawn into."""
    def __init__(self, width: int, height: int,
                 mlx: Mlx, mlx_ptr: object) -> None:
        """Create the image.

        Args:
            width: Width in pixels.
            height: Height in pixels.
            mlx: MLX instance.
            mlx_ptr: MLX connection pointer.
        """
        self.width: int = width
        self.height: int = height
        self.mlx: Mlx = mlx
        self.mlx_ptr: object = mlx_ptr
        self.image: object = None

        self._create()

    def _create(self) -> None:
        """Allocate the MLX image."""
        self.image = self.mlx.mlx_new_image(
            self.mlx_ptr, self.width, self.height)

    def get_image(self) -> object:
        """Get the MLX image.

        Returns:
            Image pointer.
        """
        return self.image

    def get_data(self) -> dict[str, int | memoryview]:
        """Read the memory layout of the image.

        Returns:
            Buffer, bits per pixel, line size and endianness.
        """
        assert self.image is not None
        addr, bpp, size_line, endian = self.mlx.mlx_get_data_addr(self.image)
        return {
            "addr": addr,
            "bpp": bpp,
            "size_line": size_line,
            "endian": endian
        }

    def _get_offset(self, x: int, y: int, size_line: int,
                    bytes_per_pixel: int) -> int:
        """Find a pixel in the buffer.

        Args:
            x: Column.
            y: Row.
            size_line: Bytes per line.
            bytes_per_pixel: Bytes per pixel.

        Returns:
            Byte offset of the pixel.
        """
        return y * size_line + x * bytes_per_pixel

    def put_pixel(self, x: int, y: int, color: int) -> None:
        """Set one pixel. No bounds check is done.

        Args:
            x: Column.
            y: Row.
            color: Packed color.
        """
        data: dict[str, int | memoryview[int]] = self.get_data()
        bpp = int(data["bpp"]) // 8
        offset = self._get_offset(x, y, int(data["size_line"]), bpp)

        c = Color(color)
        assert isinstance(data["addr"], memoryview)
        data["addr"][offset] = c.b()
        data["addr"][offset + 1] = c.g()
        data["addr"][offset + 2] = c.r()
        data["addr"][offset + 3] = 255

    def put_span(self, x: int, y: int, span_size: int, color: int) -> None:
        """Draw a horizontal run, clipped to the image.

        Args:
            x: Start column.
            y: Row.
            span_size: Length in pixels.
            color: Packed color.
        """
        if y < 0 or y >= self.height or span_size <= 0:
            return
        if x < 0:
            span_size += x
            x = 0
        if x + span_size > self.width:
            span_size = self.width - x
        if span_size <= 0:
            return

        data = self.get_data()
        bpp = int(data["bpp"]) // 8
        span = bytes(Color.HexToList(color)) * span_size

        offset = self._get_offset(x, y, int(data["size_line"]), bpp)
        assert isinstance(data["addr"], memoryview)
        data["addr"][offset: offset + len(span)] = span

    def put_rect(self, x0: int, y0: int, x1: int, y1: int, color: int) -> None:
        """Fill a rectangle. ``x1`` and ``y1`` are excluded.

        Args:
            x0: Left.
            y0: Top.
            x1: Right.
            y1: Bottom.
            color: Packed color.
        """
        if x0 >= x1 or y0 >= y1:
            return
        span_w = x1 - x0
        for y in range(y0, y1):
            self.put_span(x0, y, span_w, color)

    def put_line(self, x0: int, y0: int, x1: int, y1: int, color: int) -> None:
        """Draw a line with Bresenham's algorithm.

        Args:
            x0: Start column.
            y0: Start row.
            x1: End column.
            y1: End row.
            color: Packed color.
        """
        data = self.get_data()
        bpp = int(data["bpp"]) // 8
        px = bytes(Color.HexToList(color))

        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)

        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy

        while True:
            if 0 <= x0 < self.width and 0 <= y0 < self.height:
                off = y0 * int(data["size_line"]) + x0 * bpp
                assert isinstance(data["addr"], memoryview)
                data["addr"][off: off + bpp] = px
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy
