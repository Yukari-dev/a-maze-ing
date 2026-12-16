from mlx import Mlx
from .image import Image
from .color import Color


class Window:
    def __init__(self, width: int, height: int, title: str) -> None:
        self.width: int = width
        self.height: int = height
        self.title: str = title
        self.mlx: Mlx | None = None
        self.mlx_ptr: object = None
        self.win_ptr: object = None
        self._render_image: object = None
        self._state: dict[str, object] = {}

        self._initialize_mlx()
        self._create_window()
        self._install_hooks()
        self._create_render_image()

    def _initialize_mlx(self) -> None:
        self.mlx = Mlx()
        self.mlx_ptr = self.mlx.mlx_init()
        if not self.mlx_ptr:
            raise RuntimeError("Failed to initialize MLX")

    def _create_window(self) -> None:
        assert self.mlx is not None
        self.win_ptr = self.mlx.mlx_new_window(
            self.mlx_ptr, self.width, self.height, self.title
        )
        if not self.win_ptr:
            raise RuntimeError("Failed to create a MLX window")

    @staticmethod
    def _on_key(keycode: int, state: dict[str, object]) -> int:
        m: Mlx = state["mlx"]
        mlx_ptr = state["mlx_ptr"]
        if keycode == 65307:
            m.mlx_loop_exit(mlx_ptr)
        return 0

    @staticmethod
    def _on_close(state: dict[str, object]) -> int:
        m: Mlx = state["mlx"]
        mlx_ptr = state["mlx_ptr"]
        m.mlx_loop_exit(mlx_ptr)
        return 0

    def _get_state(self) -> dict[str, object]:
        state: dict[str, object] = {
            "mlx": self.mlx,
            "mlx_ptr": self.mlx_ptr,
            "win_ptr": self.win_ptr,
        }
        return state

    def _install_hooks(self) -> None:
        assert self.mlx is not None
        self._state = self._get_state()
        self.mlx.mlx_hook(self.win_ptr, 2, 1 << 0, self._on_key, self._state)
        self.mlx.mlx_hook(self.win_ptr, 33, 0, self._on_close, self._state)
        self.mlx.mlx_loop_hook(self.mlx_ptr, self._render_frame, self._state)

    def _create_render_image(self) -> None:
        self._render_image: object = Image(self.width, self.height, self.mlx, self.mlx_ptr)

    def _get_image_data(self, image: object) -> dict[str, object]:
        addr, bpp, size_line, _ = self.mlx.mlx_get_data_addr(image)
        return {
            "addr": addr,
            "bpp": bpp,
            "size_line": size_line,
        }
    
    def _clear(self, color: int) -> None:
        color: int = Color(color)
        row: bytes = bytes(color.to_list()) * self.width
        image_data: dict[str, object] = self._render_image.get_data()
        for y in range(self.height):
            start = y * image_data["size_line"]
            image_data["addr"][start:start + self.width * 4] = row

    def _render_frame(self, state: dict[str, object]) -> int:
        m: Mlx = state["mlx"]
        mlx_ptr: object = state["mlx_ptr"]
        win_ptr: object = state["win_ptr"]

        self._clear(0x000000)
        self._render_image.put_pixel(500, 500, 0xFFFFFF)
        
        m.mlx_put_image_to_window(mlx_ptr, win_ptr, self._render_image.get_image(), 0, 0)
        return 0

    def loop(self) -> None:
        if self.mlx and self.mlx_ptr:
            self.mlx.mlx_loop(self.mlx_ptr)

    def destroy(self) -> None:
        if not self.mlx:
            return
        if self.win_ptr:
            self.mlx.mlx_destroy_window(self.mlx_ptr, self.win_ptr)
            self.win_ptr = None
        if self.mlx_ptr:
            self.mlx.mlx_release(self.mlx_ptr)
            self.mlx_ptr = None
