from mlx import Mlx
from .image import Image
from .color import Color
from ..maze_system import Maze
from ..maze_system import Cell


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
        self._maze: Maze | None = None
        self._grid: list[list[int]] = []
        self._cells: list[Cell] = []

        self._initialize_mlx()
        self._create_window()
        self._install_hooks()
        self._create_render_image()
        # TODO: self._parse()
        self._create_maze()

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

    def _create_maze(self) -> None:
        grid_w, grid_h = 20, 15
        self.maze = Maze(grid_w, grid_h, 42)
        self.grid = self.maze.create()
        self._cells = self.maze.convert_mask_to_cells(self.grid)
    
    def _clear(self, color: int) -> None:
        self._render_image.put_rect(0, 0, self.width, self.height, color)

    def _render_frame(self, state: dict[str, object]) -> int:
        m: Mlx = state["mlx"]
        mlx_ptr: object = state["mlx_ptr"]
        win_ptr: object = state["win_ptr"]

        self._clear(0x000000)
        self.draw_maze(self.maze)
        
        m.mlx_put_image_to_window(mlx_ptr, win_ptr, self._render_image.get_image(), 0, 0)
        return 0

    def draw_maze(self, maze: Maze) -> None:
        tile_w, tile_h = 64, 64
        wall_t = 3
        wall_color: int = 0xFF0000FF
        floor_color: int = 0xFF141418
        for y in range(maze.height):
            py0 = y * tile_h
            for x in range(maze.width):
                px0 = x * tile_w
                mask = self.grid[y][x]
                cell = self._cells[y * maze.width + x]

                self._render_image.put_rect(px0, py0, px0 + tile_w, py0 + tile_h, floor_color)

                N, E, S, W = 1, 2, 4, 8
                if cell.mask & N:
                    self._render_image.put_rect(px0, py0, px0 + tile_w, py0 + wall_t, wall_color)
                if cell.mask & S:
                    self._render_image.put_rect(
                        px0, py0 + tile_h - wall_t, px0 + tile_w, py0 + tile_h, wall_color
                    )
                if cell.mask & W:
                    self._render_image.put_rect(px0, py0, px0 + wall_t, py0 + tile_h, wall_color)
                if cell.mask & E:
                    self._render_image.put_rect(
                        px0 + tile_w - wall_t, py0, px0 + tile_w, py0 + tile_h, wall_color
                    )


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
