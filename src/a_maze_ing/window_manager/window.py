from mlx import Mlx


class Window:
    def __init__(self, width: int, height: int, title: str) -> None:
        self.width: int = width
        self.height: int = height
        self.title: str = title
        self.mlx: Mlx | None = None
        self.mlx_ptr: object = None
        self.win_ptr: object = None
        self._hook_state: dict[str, object] = {}

        self._initialize_mlx()
        self._create_window()
        self._install_hooks()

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

    def _install_hooks(self) -> None:
        assert self.mlx is not None
        self._hook_state = {
            "mlx": self.mlx,
            "mlx_ptr": self.mlx_ptr,
            "win_ptr": self.win_ptr,
        }
        self.mlx.mlx_hook(self.win_ptr, 2, 1 << 0, self._on_key, self._hook_state)
        self.mlx.mlx_hook(self.win_ptr, 33, 0, self._on_close, self._hook_state)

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
