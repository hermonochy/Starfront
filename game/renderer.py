import pygame

from . import config
from .camera import Camera
from .galaxy import Galaxy
from .player import PlayerController


class Renderer:
    def __init__(
        self,
        screen: pygame.Surface,
        camera: Camera,
    ):
        self.screen = screen
        self.camera = camera

        self.font = pygame.font.Font(None, 22)
        self.small_font = pygame.font.Font(None, 18)
        self.tiny_font = pygame.font.Font(None, 16)
        self.huge_font = pygame.font.Font(None, 64)

    def draw(
        self,
        galaxy: Galaxy,
        player: PlayerController,
        paused: bool,
        speed: float,
    ) -> None:
        self.screen.fill(config.BACKGROUND)

        self._draw_background_stars()
        self._draw_hyperlanes(galaxy, player)
        self._draw_fleets(galaxy)
        self._draw_systems(galaxy, player)
        self._draw_top_bar(galaxy, player, paused, speed)
        self._draw_bottom_bar(galaxy, player)
        self._draw_game_state(galaxy)

    @property
    def width(self) -> int:
        return self.screen.get_width()

    @property
    def height(self) -> int:
        return self.screen.get_height()

    def _draw_background_stars(self) -> None:
        for index in range(160):
            x = (index * 7919) % config.WIDTH
            y = (index * 104729) % config.HEIGHT
            brightness = 35 + (index * 37) % 56

            point = self.camera.world_to_screen((x, y))

            if (
                point.x < -2
                or point.y < -2
                or point.x > self.width + 2
                or point.y > self.height + 2
            ):
                continue

            pygame.draw.circle(
                self.screen,
                (
                    brightness,
                    brightness,
                    brightness + 15,
                ),
                point,
                1,
            )

    def _draw_hyperlanes(
        self,
        galaxy: Galaxy,
        player: PlayerController,
    ) -> None:
        selected = player.selected_system_id
        valid_targets = player.valid_target_ids()

        lane_width = max(
            2,
            round(2 * self.camera.zoom),
        )

        for first_id, second_id in galaxy.edges:
            first = galaxy.systems[first_id]
            second = galaxy.systems[second_id]

            highlighted = (
                selected is not None
                and (
                    (
                        first_id == selected
                        and second_id in valid_targets
                    )
                    or (
                        second_id == selected
                        and first_id in valid_targets
                    )
                )
            )

            start = self.camera.world_to_screen(first.pos)
            end = self.camera.world_to_screen(second.pos)

            pygame.draw.line(
                self.screen,
                (
                    config.LANE_HIGHLIGHT
                    if highlighted
                    else config.LANE_COLOR
                ),
                start,
                end,
                lane_width + 2 if highlighted else lane_width,
            )

    def _draw_fleets(
        self,
        galaxy: Galaxy,
    ) -> None:
        for fleet in galaxy.fleets:
            source = galaxy.systems[fleet.source_id]
            target = galaxy.systems[fleet.target_id]

            world_position = source.pos.lerp(
                target.pos,
                min(1.0, fleet.progress),
            )

            position = self.camera.world_to_screen(
                world_position
            )

            color = galaxy.empires[fleet.owner_id].color
            radius = max(3, round(5 * self.camera.zoom))

            pygame.draw.circle(
                self.screen,
                color,
                position,
                radius,
            )

            direction = (
                self.camera.world_to_screen(target.pos)
                - self.camera.world_to_screen(source.pos)
            )

            if direction.length_squared() > 0:
                direction = direction.normalize()

                perpendicular = pygame.Vector2(
                    -direction.y,
                    direction.x,
                )

                scale = self.camera.zoom
                tip = position + direction * 9 * scale
                left = (
                    position
                    - direction * 5 * scale
                    + perpendicular * 5 * scale
                )
                right = (
                    position
                    - direction * 5 * scale
                    - perpendicular * 5 * scale
                )

                pygame.draw.polygon(
                    self.screen,
                    color,
                    [tip, left, right],
                )

            label = self.tiny_font.render(
                str(int(fleet.ships)),
                True,
                config.TEXT,
            )

            self.screen.blit(
                label,
                (position.x + 8, position.y - 8),
            )

    def _draw_systems(
        self,
        galaxy: Galaxy,
        player: PlayerController,
    ) -> None:
        valid_targets = player.valid_target_ids()

        for system in galaxy.systems:
            if system.owner_id is None:
                color = config.NEUTRAL_COLOR
                radius = config.STAR_RADIUS
            else:
                color = galaxy.empires[system.owner_id].color
                radius = config.OWNED_STAR_RADIUS

            zoom = self.camera.zoom
            radius = max(3, round(radius * zoom))
            position = self.camera.world_to_screen(system.pos)

            if (
                position.x < -40
                or position.y < -40
                or position.x > self.width + 40
                or position.y > self.height + 40
            ):
                continue

            if system.id in valid_targets:
                pygame.draw.circle(
                    self.screen,
                    config.VALID_TARGET_COLOR,
                    position,
                    radius + 8,
                    1,
                )

            if system.id == player.hovered_system_id:
                pygame.draw.circle(
                    self.screen,
                    (190, 200, 220),
                    position,
                    radius + 5,
                    1,
                )

            if system.id == player.selected_system_id:
                pygame.draw.circle(
                    self.screen,
                    config.SELECTION_COLOR,
                    position,
                    radius + 10,
                    3,
                )

            pygame.draw.circle(
                self.screen,
                config.STAR_CORE_COLOR,
                position,
                radius + 2,
            )

            pygame.draw.circle(
                self.screen,
                color,
                position,
                radius,
            )

            ship_text = self.small_font.render(
                str(int(system.ships)),
                True,
                config.TEXT,
            )

            self.screen.blit(
                ship_text,
                (
                    position.x + radius + 5,
                    position.y - 8,
                ),
            )

    def _draw_top_bar(
        self,
        galaxy: Galaxy,
        player: PlayerController,
        paused: bool,
        speed: float,
    ) -> None:
        pygame.draw.rect(
            self.screen,
            config.PANEL,
            (0, 0, self.width, config.TOP_BAR_HEIGHT),
        )

        state = "PAUSED" if paused else "RUNNING"

        title = self.font.render("STARFRONT", True, config.TEXT)
        self.screen.blit(title, (18, 12))

        status = self.small_font.render(
            (
                f"{state}   "
                f"Speed {speed:g}x   "
                f"Zoom {self.camera.zoom:.1f}x   "
                f"Send {player.send_percent}%"
            ),
            True,
            config.MUTED_TEXT,
        )

        self.screen.blit(status, (18, 39))

        player_systems = galaxy.empire_system_count(
            config.PLAYER_ID
        )

        player_ships = int(
            galaxy.empire_ship_count(config.PLAYER_ID)
        )

        stats = self.small_font.render(
            (
                f"Your systems: {player_systems}    "
                f"Your ships: {player_ships}"
            ),
            True,
            galaxy.empires[config.PLAYER_ID].color,
        )

        self.screen.blit(
            stats,
            stats.get_rect(midtop=(self.width // 2, 14)),
        )

        controls = self.tiny_font.render(
            (
                "Left click: select   "
                "Right click: send to any reachable system   "
                "Wheel: zoom   "
                "Drag: pan   "
                "1-4: fleet %   "
                "Space: pause   "
                "+/-: speed   "
                "R: new game   "
                "F11: fullscreen"
            ),
            True,
            config.MUTED_TEXT,
        )

        self.screen.blit(
            controls,
            controls.get_rect(midtop=(self.width // 2, 40)),
        )

    def _draw_bottom_bar(
        self,
        galaxy: Galaxy,
        player: PlayerController,
    ) -> None:
        y = self.height - config.BOTTOM_BAR_HEIGHT

        pygame.draw.rect(
            self.screen,
            config.PANEL,
            (0, y, self.width, config.BOTTOM_BAR_HEIGHT),
        )

        pygame.draw.line(
            self.screen,
            config.LANE_COLOR,
            (0, y),
            (self.width, y),
            2,
        )

        self._draw_selection_panel(galaxy, player, y)
        self._draw_empire_panel(galaxy, y)

        if player.message:
            message = self.small_font.render(
                player.message,
                True,
                config.SELECTION_COLOR,
            )

            self.screen.blit(
                message,
                message.get_rect(
                    midbottom=(
                        self.width // 2,
                        self.height - 8,
                    )
                ),
            )

    def _draw_selection_panel(
        self,
        galaxy: Galaxy,
        player: PlayerController,
        y: int,
    ) -> None:
        selected_id = player.selected_system_id

        if selected_id is None:
            lines = [
                "No system selected",
                "Left-click one of your blue systems.",
                "Right-click any reachable system to send a fleet.",
            ]
        else:
            system = galaxy.systems[selected_id]

            reachable = len(
                galaxy.reachable_system_ids(selected_id)
            )

            lines = [
                system.name,
                f"Ships: {int(system.ships)}",
                f"Production: {system.production:.2f}/s",
                f"Connections: {len(galaxy.neighbors[system.id])}",
                f"Reachable systems: {reachable}",
                f"Fleet order: {player.send_percent}%",
            ]

        for index, line in enumerate(lines):
            color = (
                config.TEXT
                if index == 0
                else config.MUTED_TEXT
            )

            font = (
                self.font
                if index == 0
                else self.small_font
            )

            surface = font.render(line, True, color)

            self.screen.blit(
                surface,
                (18, y + 10 + index * 20),
            )

    def _draw_empire_panel(
        self,
        galaxy: Galaxy,
        y: int,
    ) -> None:
        x = self.width - 320

        heading = self.font.render(
            "GALACTIC POWERS",
            True,
            config.TEXT,
        )

        self.screen.blit(heading, (x, y + 12))

        for index, empire in enumerate(galaxy.empires):
            systems = galaxy.empire_system_count(empire.id)

            ships = int(
                galaxy.empire_ship_count(empire.id)
            )

            color = (
                empire.color
                if empire.alive
                else config.MUTED_TEXT
            )

            marker = (
                "YOU" if empire.is_player else "AI"
            )

            text = (
                f"{empire.name} [{marker}]  "
                f"{systems} systems  "
                f"{ships} ships"
            )

            surface = self.tiny_font.render(text, True, color)

            self.screen.blit(
                surface,
                (x, y + 38 + index * 14),
            )

    def _draw_game_state(
        self,
        galaxy: Galaxy,
    ) -> None:
        if galaxy.player_won():
            self._draw_end_screen(
                "VICTORY",
                "You control the galaxy.",
                galaxy.empires[config.PLAYER_ID].color,
            )

        elif galaxy.enemy_won():
            winner = galaxy.winner()

            self._draw_end_screen(
                "DEFEAT",
                f"{winner.name} has conquered the galaxy.",
                (230, 90, 90),
            )

    def _draw_end_screen(
        self,
        heading: str,
        subtitle: str,
        color: tuple[int, int, int],
    ) -> None:
        overlay = pygame.Surface(
            (self.width, self.height),
            pygame.SRCALPHA,
        )

        overlay.fill((0, 0, 0, 175))
        self.screen.blit(overlay, (0, 0))

        title = self.huge_font.render(heading, True, color)

        self.screen.blit(
            title,
            title.get_rect(
                center=(
                    self.width // 2,
                    self.height // 2 - 35,
                )
            ),
        )

        description = self.font.render(subtitle, True, config.TEXT)

        self.screen.blit(
            description,
            description.get_rect(
                center=(
                    self.width // 2,
                    self.height // 2 + 20,
                )
            ),
        )

        restart = self.small_font.render(
            "Press R to start a new galaxy.",
            True,
            config.MUTED_TEXT,
        )

        self.screen.blit(
            restart,
            restart.get_rect(
                center=(
                    self.width // 2,
                    self.height // 2 + 55,
                )
            ),
        )
