import pygame

from . import config
from .ai import AIController
from .camera import Camera
from .galaxy import Galaxy
from .player import PlayerController
from .renderer import Renderer


class GameApp:
    def __init__(self):
        pygame.init()

        pygame.display.set_caption("Starfront")

        self.fullscreen = config.FULLSCREEN_DEFAULT

        self.screen = self._set_display_mode()

        self.clock = pygame.time.Clock()
        self.camera = Camera()
        self.camera.set_viewport(self.screen.get_size())
        self.camera.reset()

        self.galaxy = Galaxy()
        self.player = PlayerController(
            self.galaxy,
            self.camera,
        )

        self.ai = AIController(self.galaxy)
        self.renderer = Renderer(self.screen, self.camera)

        self.running = True
        self.paused = False
        self.speed_index = config.DEFAULT_SPEED_INDEX

    @property
    def speed(self) -> float:
        return config.SIM_SPEEDS[self.speed_index]

    def _set_display_mode(self) -> pygame.Surface:
        if self.fullscreen:
            return pygame.display.set_mode(
                (0, 0),
                pygame.FULLSCREEN,
            )

        return pygame.display.set_mode(
            (
                config.WIDTH,
                config.HEIGHT,
            ),
            pygame.RESIZABLE,
        )

    def _apply_display_mode(self) -> None:
        self.screen = self._set_display_mode()
        self.renderer.screen = self.screen
        self.camera.set_viewport(self.screen.get_size())

    def _handle_resize(
        self,
        size: tuple[int, int],
    ) -> None:
        width = max(config.MIN_WINDOW_WIDTH, size[0])
        height = max(config.MIN_WINDOW_HEIGHT, size[1])

        self.screen = pygame.display.set_mode(
            (width, height),
            pygame.RESIZABLE,
        )

        self.renderer.screen = self.screen
        self.camera.set_viewport(self.screen.get_size())

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(config.FPS) / 1000.0
            dt = min(dt, 0.1)

            self._handle_events()
            self.player.update(dt)

            if self._game_running():
                simulation_dt = dt * self.speed

                self.galaxy.update(simulation_dt)
                self.ai.update(simulation_dt)

            self.renderer.draw(
                self.galaxy,
                self.player,
                self.paused,
                self.speed,
            )

            pygame.display.flip()

        pygame.quit()

    def _game_running(self) -> bool:
        if self.paused:
            return False

        if self.galaxy.player_won():
            return False

        if self.galaxy.player_defeated():
            return False

        return True

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue

            if event.type == pygame.VIDEORESIZE:
                if not self.fullscreen:
                    self._handle_resize(
                        (event.w, event.h)
                    )
                continue

            if event.type == pygame.KEYDOWN:
                if self._handle_key(event.key):
                    continue

            if event.type == pygame.MOUSEWHEEL:
                self._handle_wheel(event)
                continue

            if event.type == pygame.MOUSEBUTTONDOWN:
                if self._handle_mouse_down(event):
                    continue

            if event.type == pygame.MOUSEMOTION:
                self.camera.update_drag(event.pos)
                continue

            if event.type == pygame.MOUSEBUTTONUP:
                if event.button in (1, 2):
                    self.camera.end_drag()
                    continue

            if self._game_running():
                self.player.handle_event(event)

    def _handle_wheel(
        self,
        event: pygame.event.Event,
    ) -> None:
        factor = (
            config.ZOOM_FACTOR
            if event.y > 0
            else 1.0 / config.ZOOM_FACTOR
        )

        self.camera.zoom_at(
            pygame.mouse.get_pos(),
            factor,
        )

    def _handle_mouse_down(
        self,
        event: pygame.event.Event,
    ) -> bool:
        if event.button == 2:
            self.camera.begin_drag(event.pos)
            return True

        if event.button == 1 and (
            self.galaxy.system_at(
                self.camera.screen_to_world(event.pos)
            )
            is None
        ):
            self.camera.begin_drag(event.pos)
            return True

        return False

    def _handle_key(self, key: int) -> bool:
        if key == pygame.K_ESCAPE:
            self.running = False
            return True

        if key == pygame.K_F11:
            self._toggle_fullscreen()
            return True

        if key == pygame.K_r:
            self._new_game()
            return True

        if key == pygame.K_SPACE:
            if (
                not self.galaxy.player_won()
                and not self.galaxy.player_defeated()
            ):
                self.paused = not self.paused

            return True

        if key in (
            pygame.K_EQUALS,
            pygame.K_PLUS,
            pygame.K_KP_PLUS,
        ):
            self._increase_speed()
            return True

        if key in (
            pygame.K_MINUS,
            pygame.K_KP_MINUS,
        ):
            self._decrease_speed()
            return True

        if key == pygame.K_1:
            self.player.send_percent = 25
            return True

        if key == pygame.K_2:
            self.player.send_percent = 50
            return True

        if key == pygame.K_3:
            self.player.send_percent = 75
            return True

        if key == pygame.K_4:
            self.player.send_percent = 100
            return True

        return False

    def _toggle_fullscreen(self) -> None:
        self.fullscreen = not self.fullscreen
        self._apply_display_mode()

    def _increase_speed(self) -> None:
        maximum = len(config.SIM_SPEEDS) - 1
        self.speed_index = min(maximum, self.speed_index + 1)

    def _decrease_speed(self) -> None:
        self.speed_index = max(0, self.speed_index - 1)

    def _new_game(self) -> None:
        self.galaxy = Galaxy()
        self.player.set_galaxy(self.galaxy)
        self.ai = AIController(self.galaxy)
        self.camera.reset()
        self.paused = False
        self.speed_index = config.DEFAULT_SPEED_INDEX
