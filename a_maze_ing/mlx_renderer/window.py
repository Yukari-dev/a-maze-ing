"""MiniLibX window that displays the maze and handles user input."""

import sys
import signal
from mlx import Mlx  # type: ignore
from typing import Any
from .image import Image
from .HUD import HUD
from ..mazegen import MazeGenerator
from ..output import OutputFile
from ..parser import Parser


class Window:
    """Interactive graphical view of a generated maze.

    Parses the configuration, generates the maze, writes the output
    file and renders the maze with MiniLibX.
    """

    def __init__(self) -> None:
        """Load the config, build the first maze and open the window.

        Raises:
            RuntimeError: If MLX or the window cannot be initialized.
        """
        self._parse()

        self._output: OutputFile = OutputFile(self._config["OUTPUT_FILE"])
        self._player_pos: tuple[int, int] = self._config["ENTRY"]
        self._hud = HUD("1. regen   2. path   3. colors   4. quit", 3)
        self._hud_padding_w = 12
        self._hud_padding_h = 64
        self._show_path: bool = False
        self._player_moved: bool = False

        self._generate_maze()
        self._generate_color_palettes()

        def handle_signal(signum: Any, frame: Any) -> Any:
            """Exit the MLX loop when a signal is received.

            Args:
                signum: Number of the received signal.
                frame: Interrupted stack frame.
            """
            self.mlx.mlx_loop_exit(self.mlx_ptr)

        self._cell_width: int = 32
        self._cell_height: int = 32
        self.width, self.height = self._get_window_size()
        self.title = "a-maze-ing"
        self.mlx = Mlx()
        self.mlx_ptr = self.mlx.mlx_init()
        if not self.mlx_ptr:
            raise RuntimeError("Failed to initialize MLX")
        signal.signal(signal.SIGINT, handle_signal)
        self.win_ptr = None
        self._state: dict[str, object] = dict({})
        self._is_dirty: bool = True

        self._render_image = Image(self.width, self.height, self.mlx,
                                   self.mlx_ptr)
        self._create_window()
        self._install_hooks()

    def _create_window(self) -> None:
        """Create the MLX window.

        Raises:
            RuntimeError: If the window cannot be created.
        """
        assert self.mlx is not None
        self.win_ptr = self.mlx.mlx_new_window(
            self.mlx_ptr, self.width, self.height, self.title
        )
        if not self.win_ptr:
            raise RuntimeError("Failed to create a MLX window")

    def _generate_color_palettes(self) -> None:
        """Define the color palettes and select the first one."""
        self._palettes: list[dict[str, int]] = [
            {
                "bg": 0x1f1c1f,
                "floor": 0x1c1940,
                "wall": 0x181661,
                "blocked": 0x151482,
                "entry": 0x1211a2,
                "exit": 0x0e0ec3,
                "path": 0x0b0be4,
            },
            {
                "bg": 0x1C1F1D,
                "floor": 0x194022,
                "wall": 0x16612B,
                "blocked": 0x148235,
                "entry": 0x11A240,
                "exit": 0x0EC34C,
                "path": 0x0BE459,
            },
            {
                "bg": 0x1F1D1C,
                "floor": 0x402219,
                "wall": 0x612B16,
                "blocked": 0x823514,
                "entry": 0xA24011,
                "exit": 0xC34C0E,
                "path": 0xE4590B,
            },
            {
                "bg": 0x1F1C1E,
                "floor": 0x401938,
                "wall": 0x611652,
                "blocked": 0x82146E,
                "entry": 0xA2118A,
                "exit": 0xC30EA6,
                "path": 0xE40BC2,
            },
            {
                "bg": 0x1C1C1C,
                "floor": 0x363636,
                "wall": 0x525252,
                "blocked": 0x707070,
                "entry": 0x929292,
                "exit": 0xB8B8B8,
                "path": 0xDFDFDF,
            },
        ]
        self._palette_idx: int = 0

    def cycle_palettes(self) -> None:
        """Switch to the next color palette and request a redraw."""
        self._palette_idx = (self._palette_idx + 1) % len(self._palettes)
        self._is_dirty = True

    def _generate_maze(self) -> None:
        """Generate a maze, solve it and write the output file."""
        self._create_maze()
        self._find_path()
        self._output_maze()
        self._player_pos = (0, 0)

    @staticmethod
    def _on_key(keycode: int, state: dict[str, object]) -> int:
        """Handle a key press.

        Keys: 1 regenerates, 2 toggles the path, 3 cycles colors,
        4 or Escape quits, and WASD moves the player.

        Args:
            keycode: X11 code of the pressed key.
            state: Shared hook state built by ``_get_state``.

        Returns:
            Always 0.
        """
        m = state["mlx"]
        assert isinstance(m, Mlx)
        mlx_ptr = state["mlx_ptr"]
        window = state["window"]
        assert isinstance(window, Window)
        if keycode == 65307:
            m.mlx_loop_exit(mlx_ptr)
        if keycode == 49:
            window._generate_maze()
        if keycode == 50:
            window._show_path = not window._show_path
            window._is_dirty = True
        if keycode == 51:
            window.cycle_palettes()
        if keycode == 52:
            window._on_close(state)
        if keycode == 119:
            window._player_movement((0, -1))
        if keycode == 115:
            window._player_movement((0, 1))
        if keycode == 100:
            window._player_movement((1, 0))
        if keycode == 97:
            window._player_movement((-1, 0))

        return 0

    @staticmethod
    def _on_close(state: dict[str, object]) -> int:
        """Exit the MLX loop when the window is closed.

        Args:
            state: Shared hook state built by ``_get_state``.

        Returns:
            Always 0.
        """
        m = state["mlx"]
        mlx_ptr = state["mlx_ptr"]
        assert isinstance(m, Mlx)
        m.mlx_loop_exit(mlx_ptr)
        return 0

    def _get_state(self) -> dict[str, object]:
        """Build the state passed to the MLX hooks.

        Returns:
            The MLX instance, its pointers and this window.
        """
        state: dict[str, object] = {
            "mlx": self.mlx,
            "mlx_ptr": self.mlx_ptr,
            "win_ptr": self.win_ptr,
            "window": self,
        }
        return state

    def _install_hooks(self) -> None:
        """Register the key, close and loop hooks."""
        assert self.mlx is not None
        self._state = self._get_state()
        self.mlx.mlx_hook(self.win_ptr, 2, 1 << 0, self._on_key, self._state)
        self.mlx.mlx_hook(self.win_ptr, 33, 0, self._on_close, self._state)
        try:
            self.mlx.mlx_loop_hook(
                self.mlx_ptr, self._render_frame, self._state
            )
        except KeyboardInterrupt:
            exit(1)

    def _get_image_data(self, image: object) -> dict[str, object]:
        """Read the memory layout of an MLX image.

        Args:
            image: MLX image pointer.

        Returns:
            The data address, bits per pixel and line size.
        """
        addr, bpp, size_line, _ = self.mlx.mlx_get_data_addr(image)
        return {
            "addr": addr,
            "bpp": bpp,
            "size_line": size_line,
        }

    def _create_maze(self) -> None:
        """Generate the grid according to the configuration.

        Exits the program if the entry or exit check fails.
        """
        self.maze = MazeGenerator(
            self._config["WIDTH"], self._config["HEIGHT"],
            self._config["SEED"], self._config["ENTRY"], self._config["EXIT"],
        )
        self.grid = self.maze.create_perfect_maze()
        if not self._config["PERFECT"]:
            self.maze.create_imperfect_maze(self.grid)
        if not self.maze.check_entry_and_exit(self._config["ENTRY"],
                                              self._config["EXIT"]):
            print(f"entry/exit are not within maze bounds in config file \
{sys.argv[1]}")
            exit(1)
        self._is_dirty = True

    def _find_path(self) -> None:
        """Compute the shortest path from entry to exit.

        Does nothing while the path is shown.
        """
        self._path = self.maze.path_find_dijkstra(self.grid,
                                                  self._config["ENTRY"],
                                                  self._config["EXIT"])

    def _output_maze(self) -> None:
        """Write the grid, entry, exit and path to the output file."""
        self._output.output_maze(self.grid, self._config["ENTRY"],
                                 self._config["EXIT"], self._path)

    def _get_window_size(self) -> tuple[Any, Any]:
        """Compute a window size that fits the maze and the HUD.

        Returns:
            The window width and height in pixels.
        """
        padd_x, padd_y = 128, 128
        min_height = 600
        width = max(
            self._config["WIDTH"] * self._cell_width + padd_x,
            self._hud.get_width() + (self._hud_padding_w * 2)
        )
        height = max(
            self._config["HEIGHT"] * self._cell_height + padd_y,
            min_height + padd_y
         )
        return (width, height)

    def _parse(self) -> None:
        """Load the configuration using ``Parser``."""
        self._config = Parser.parse()

    def _player_movement(self, delta: tuple[int, int]) -> None:
        """Move the player one cell if no wall or border blocks it.

        Args:
            delta: Movement as ``(dx, dy)``.
        """
        x, y = self._player_pos
        dx, dy = delta
        nx, ny = x + dx, y + dy
        if not (0 <= x < self.maze.width and 0 <= y < self.maze.height):
            return
        if not (0 <= nx < self.maze.width and 0 <= ny < self.maze.height):
            return
        if self.maze.check_wall(self.grid, self._player_pos, delta):
            return
        self._prev_player_pos = self._player_pos
        self._player_pos = (nx, ny)
        self._player_moved = True
        self._find_path()

    def _clear(self, color: int) -> None:
        """Fill the whole image with one color.

        Args:
            color: Fill color as ``0xRRGGBB``.
        """
        self._render_image.put_rect(0, 0, self.width, self.height, color)

    def _build_scene(self) -> None:
        """Redraw the background, maze, path, player and HUD."""
        self._clear(self._palettes[self._palette_idx]["bg"])
        self.draw_maze()
        self.draw_path()
        self.draw_player()
        self._hud.draw_scaled(
            self._render_image,
            dst_x=self._hud_padding_w,
            dst_y=self.height - self._hud_padding_h,
            color=self._palettes[self._palette_idx]["path"]
        )

    def _render_frame(self, state: dict[str, object]) -> int:
        """Update the window if the scene or player has changed.

        Args:
            state: Shared hook state built by ``_get_state``.

        Returns:
            Always 0.
        """
        m = state["mlx"]
        mlx_ptr = state["mlx_ptr"]
        win_ptr = state["win_ptr"]
        assert isinstance(m, Mlx)

        if self._is_dirty:
            self._build_scene()
            self._is_dirty = False
            self._player_moved = False
            m.mlx_put_image_to_window(
                mlx_ptr, win_ptr, self._render_image.get_image(), 0, 0
            )
            return 0

        if self._player_moved:
            if self._prev_player_pos is not None:
                px, py = self._prev_player_pos
                self.draw_cell(px, py)
            if self._show_path:
                self.draw_path()
            self.draw_player()
            self._player_moved = False
            m.mlx_put_image_to_window(
                mlx_ptr, win_ptr, self._render_image.get_image(), 0, 0
            )
        return 0

    def draw_cell(self, x: int, y: int) -> None:
        """Paint floor color over the center of a cell.

        Used to erase the player's previous marker.

        Args:
            x: Cell column.
            y: Cell row.
        """
        tile_w = self._cell_width
        tile_h = self._cell_height

        maze_w = self.maze.width * tile_w
        maze_h = self.maze.height * tile_h

        pad_y = 32
        offset_x = max(0, (self.width - maze_w) // 2)
        offset_y = max(0, (self.height - maze_h) // 2) - pad_y

        px = offset_x + x * tile_w
        py = offset_y + y * tile_h
        box_w = max(4, tile_w // 2)
        box_h = max(4, tile_h // 2)
        cx = px + (tile_w - box_w) // 2
        cy = py + (tile_h - box_h) // 2
        palette = self._palettes[self._palette_idx]
        color = palette["floor"]
        if (x, y) == self._config["ENTRY"]:
            color = palette["entry"]
        if (x, y) == self._config["EXIT"]:
            color = palette["exit"]
        self._render_image.put_rect(cx, cy, cx + box_w, cy + box_h, color)

    def draw_player(self) -> None:
        """Draw the player marker at its current cell."""
        tile_w = self._cell_width
        tile_h = self._cell_height

        maze_w = self.maze.width * tile_w
        maze_h = self.maze.height * tile_h

        pad_y = 32
        offset_x = max(0, (self.width - maze_w) // 2)
        offset_y = max(0, (self.height - maze_h) // 2) - pad_y

        x, y = self._player_pos
        px = offset_x + x * tile_w
        py = offset_y + y * tile_h
        box_w = max(4, tile_w // 2)
        box_h = max(4, tile_h // 2)
        cx = px + (tile_w - box_w) // 2
        cy = py + (tile_h - box_h) // 2
        self._render_image.put_rect(cx, cy, cx + box_w, cy + box_h, 0xFFFFFF)

    def draw_maze(self) -> None:
        """Draw cells, walls, entry, exit and blocked pattern cells."""
        tile_w = self._cell_width
        tile_h = self._cell_height
        entry_pos = self._config["ENTRY"]
        exit_pos = self._config["EXIT"]
        wall_t = max(2, tile_w // 8)
        palette: dict[str, int] = self._palettes[self._palette_idx]
        wall_color: int = palette["wall"]
        floor_color: int = palette["floor"]
        pattern_color: int = palette["blocked"]
        entry_color: int = palette["entry"]
        exit_color: int = palette["exit"]

        maze_w = self.maze.width * tile_w
        maze_h = self.maze.height * tile_h

        pad_y = 32
        offset_x = max(0, (self.width - maze_w) // 2)
        offset_y = max(0, (self.height - maze_h) // 2) - pad_y

        for y in range(self.maze.height):
            py0 = offset_y + y * tile_h
            for x in range(self.maze.width):
                px0 = offset_x + x * tile_w
                mask = self.grid[y][x]

                if (x, y) in self.maze.blocked:
                    self._render_image.put_rect(px0, py0, px0 + tile_w,
                                                py0 + tile_h, pattern_color)
                    continue

                self._render_image.put_rect(px0, py0, px0 + tile_w,
                                            py0 + tile_h, floor_color)

                if (x, y) == entry_pos and (x, y):
                    box_w = max(4, tile_w // 2)
                    box_h = max(4, tile_h // 2)
                    bx = px0 + (tile_w - box_w) // 2
                    by = py0 + (tile_h - box_h) // 2
                    self._render_image.put_rect(bx, by, bx + box_w,
                                                by + box_h, entry_color)
                if (x, y) == exit_pos:
                    box_w = max(4, tile_w // 2)
                    box_h = max(4, tile_h // 2)
                    bx = px0 + (tile_w - box_w) // 2
                    by = py0 + (tile_h - box_h) // 2
                    self._render_image.put_rect(bx, by, bx + box_w,
                                                by + box_h, exit_color)

                N, E, S, W = 1, 2, 4, 8
                if mask & N:
                    self._render_image.put_rect(px0, py0, px0 + tile_w,
                                                py0 + wall_t, wall_color)
                if mask & S:
                    self._render_image.put_rect(
                        px0, py0 + tile_h - wall_t, px0 + tile_w,
                        py0 + tile_h, wall_color
                    )
                if mask & W:
                    self._render_image.put_rect(px0, py0, px0 + wall_t,
                                                py0 + tile_h, wall_color)
                if mask & E:
                    self._render_image.put_rect(
                        px0 + tile_w - wall_t, py0, px0 + tile_w,
                        py0 + tile_h, wall_color
                    )

    def draw_path(self) -> None:
        """Draw the solution path as lines between cell centers.

        Does nothing if the path is hidden or empty.
        """
        if not self._path or not self.maze or not self._show_path:
            return
        tile_w = self._cell_width
        tile_h = self._cell_height
        maze_w, maze_h = self.maze.width * tile_w, self.maze.height * tile_h
        offset_x = max(0, (self.width - maze_w) // 2)
        offset_y = max(0, (self.height - maze_h) // 2) - 32
        box_w = max(1, tile_w // 32)
        box_h = max(1, tile_h // 32)
        palette: dict[str, int] = self._palettes[self._palette_idx]
        path_color: int = palette["path"]
        for idx, (x0, y0) in enumerate(self._path):
            if idx + 1 >= len(self._path):
                continue
            next_idx = (idx + 1)
            x1, y1 = self._path[next_idx]
            px0 = offset_x + x0 * tile_w
            py0 = offset_y + y0 * tile_h
            px1 = offset_x + x1 * tile_w
            py1 = offset_y + y1 * tile_h
            bx0 = px0 + (tile_w - box_w) // 2
            by0 = py0 + (tile_h - box_h) // 2
            bx1 = px1 + (tile_w - box_w) // 2
            by1 = py1 + (tile_h - box_h) // 2
            self._render_image.put_line(bx0, by0, bx1, by1, path_color)

    def loop(self) -> None:
        """Run the MLX event loop until it is exited."""
        if self.mlx and self.mlx_ptr:
            try:
                self.mlx.mlx_loop(self.mlx_ptr)
            except KeyboardInterrupt:
                pass

    def destroy(self) -> None:
        """Destroy the window and release MLX resources."""
        if not self.mlx:
            return
        if self.win_ptr:
            self.mlx.mlx_destroy_window(self.mlx_ptr, self.win_ptr)
            self.win_ptr = None
        if self.mlx_ptr:
            self.mlx.mlx_release(self.mlx_ptr)
            self.mlx_ptr = None
