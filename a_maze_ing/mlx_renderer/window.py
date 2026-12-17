from mlx import Mlx
from .image import Image
from .color import Color
from ..maze_system import Maze
from ..maze_system import Cell
from ..parser import *


class Window:
    def __init__(self) -> None:
        self._parse()
        self._create_maze()

        self.width, self.height = self._get_window_size()
        self.title: str = "a-maze-ing"
        self.mlx: Mlx | None = None
        self.mlx_ptr: object = None
        self.win_ptr: object = None
        self._render_image: object = None
        self._state: dict[str, object] = {}
        self._is_dirty: bool = True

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

    def _create_maze(self) -> None:
        grid_w = self._config["WIDTH"]
        grid_h = self._config["HEIGHT"]
        self.maze = Maze(grid_w, grid_h, self._config["SEED"])
        self.grid = self.maze.create_perfect_maze()
        if not self._config["PERFECT"]:
            self.maze.create_imperfect_maze(self.grid)
        self._cells = self.maze.convert_mask_to_cells(self.grid)
        if not self.maze.check_entry_and_exit(self._config["ENTRY"], self._config["EXIT"]):
            print(f"ENTRY/EXIT ARE NOT CORRECTLY PLACED IN {sys.argv[1]}")
            exit(1)
        self._is_dirty = True


    def _get_window_size(self):
        padd_x, padd_y = 32, 32
        return (self._config["WIDTH"] * self._config["CELL_WIDTH"] + padd_x, self._config["HEIGHT"] * self._config["CELL_HEIGHT"] + padd_y)

    def _parse(self):
        self._config: Config = Parser.parse()

    def _clear(self, color: int) -> None:
        self._render_image.put_rect(0, 0, self.width, self.height, color)

    def _build_scene(self):
        self._clear(0x000000)
        self.draw_maze()

    def _render_frame(self, state: dict[str, object]) -> int:
        m: Mlx = state["mlx"]
        mlx_ptr: object = state["mlx_ptr"]
        win_ptr: object = state["win_ptr"]
    
        if self._is_dirty:
            self._build_scene()
            self._is_dirty = False

        m.mlx_put_image_to_window(mlx_ptr, win_ptr, self._render_image.get_image(), 0, 0)
        return 0

    def draw_maze(self) -> None:
        tile_w, tile_h = self._config["CELL_WIDTH"], self._config["CELL_HEIGHT"]
        entry_pos = self._config["ENTRY"]
        exit_pos = self._config["EXIT"]
        wall_t = max(2, tile_w // 14)
        wall_color: int = 0xFF0000FF
        floor_color: int = 0xFF141418
        pattern_color: int = 0xABAED1F
        entry_color: int = 0xFFFFFF
        exit_color: int = 0x00FF00

        maze_w = self.maze.width * tile_w
        maze_h = self.maze.height * tile_h

        offset_x = max(0, (self.width - maze_w) // 2)
        offset_y = max(0, (self.height - maze_h) // 2)

        for y in range(self.maze.height):
            py0 = offset_y + y * tile_h
            for x in range(self.maze.width):
                px0 = offset_x + x * tile_w
                cell = self._cells[y * self.maze.width + x]

                if (x, y) in self.maze.blocked:
                    self._render_image.put_rect(px0, py0, px0 + tile_w, py0 + tile_h, pattern_color)
                    continue

                self._render_image.put_rect(px0, py0, px0 + tile_w, py0 + tile_h, floor_color)

                if (x, y) == entry_pos and (x, y):
                    box_w = max(4, tile_w // 2)
                    box_h = max(4, tile_h // 2)
                    bx = px0 + (tile_w - box_w) // 2 
                    by = py0 + (tile_h - box_h) // 2
                    self._render_image.put_rect(bx, by, bx + box_w, by + box_h, entry_color)
                if (x, y) == exit_pos:
                    box_w = max(4, tile_w // 2)
                    box_h = max(4, tile_h // 2)
                    bx = px0 + (tile_w - box_w) // 2 
                    by = py0 + (tile_h - box_h) // 2
                    self._render_image.put_rect(bx, by, bx + box_w, by + box_h, exit_color)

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

                # box_w = max(4, tile_w // 2)
                # box_h = max(4, tile_h // 2)
                # bx = px0 + (tile_w - box_w) // 2 
                # by = py0 + (tile_h - box_h) // 2
                # self._render_image.put_rect(bx, by, bx + box_w, by + box_h, 0x00F4FF)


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
