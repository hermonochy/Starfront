import pygame

from . import config


class Camera:
    def __init__(self):
        self.viewport = pygame.Vector2(
            config.WIDTH,
            config.HEIGHT,
        )
        self.offset = pygame.Vector2(0, 0)
        self.zoom = 1.0
        self.dragging = False
        self.drag_start_screen = pygame.Vector2(0, 0)
        self.drag_start_offset = pygame.Vector2(0, 0)
        self.drag_moved = False

    def screen_to_world(
        self,
        position: tuple[float, float],
    ) -> pygame.Vector2:
        return (
            pygame.Vector2(position) - self.offset
        ) / self.zoom

    def world_to_screen(
        self,
        position: tuple[float, float],
    ) -> pygame.Vector2:
        return (
            pygame.Vector2(position) * self.zoom
            + self.offset
        )

    def set_viewport(
        self,
        size: tuple[int, int],
    ) -> None:
        self.viewport = pygame.Vector2(size)
        self._clamp_offset()

    def zoom_at(
        self,
        position: tuple[float, float],
        factor: float,
    ) -> None:
        world_before = self.screen_to_world(position)

        self.zoom = min(
            config.MAX_ZOOM,
            max(
                config.MIN_ZOOM,
                self.zoom * factor,
            ),
        )

        self.offset = (
            pygame.Vector2(position)
            - world_before * self.zoom
        )

        self._clamp_offset()

    def begin_drag(
        self,
        position: tuple[float, float],
    ) -> None:
        self.dragging = True
        self.drag_moved = False
        self.drag_start_screen = pygame.Vector2(position)
        self.drag_start_offset = pygame.Vector2(self.offset)

    def update_drag(
        self,
        position: tuple[float, float],
    ) -> None:
        if not self.dragging:
            return

        delta = pygame.Vector2(position) - self.drag_start_screen

        if delta.length_squared() > 9:
            self.drag_moved = True

        self.offset = self.drag_start_offset + delta
        self._clamp_offset()

    def end_drag(self) -> None:
        self.dragging = False

    def reset(self) -> None:
        world = pygame.Vector2(
            config.WIDTH,
            config.HEIGHT,
        )

        fit = min(
            self.viewport.x / world.x,
            self.viewport.y / world.y,
        )

        self.zoom = min(
            config.MAX_ZOOM,
            max(config.MIN_ZOOM, fit),
        )

        self.offset = (
            self.viewport - world * self.zoom
        ) / 2

        self.dragging = False
        self.drag_moved = False

    def was_drag(self) -> bool:
        return self.drag_moved

    def _clamp_offset(self) -> None:
        scaled = (
            pygame.Vector2(
                config.WIDTH,
                config.HEIGHT,
            )
            * self.zoom
        )

        for axis in (0, 1):
            if scaled[axis] <= self.viewport[axis]:
                self.offset[axis] = (
                    self.viewport[axis] - scaled[axis]
                ) / 2
            else:
                self.offset[axis] = min(
                    0.0,
                    max(
                        self.viewport[axis] - scaled[axis],
                        self.offset[axis],
                    ),
                )
