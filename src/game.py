# ============================================================================
# game.py - Ana Oyun Sınıfı (UZAY TEMASI)
# ============================================================================

import pygame
import sys
import math
import random

from src.constants import *
from src.game_objects import PlayerPaddle, AIPaddle, Ball, ScoreBoard, PowerUp, Asteroid, BlackHole, Wormhole
from src.effects import ParticleSystem
from src.sound_manager import SoundManager


class Star:
    """Arkaplan yıldızı (kırpışma efektli)."""
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        self.size = random.choice([1, 1, 1, 2, 2, 3])
        self.base_brightness = random.randint(100, 255)
        self.twinkle_speed = random.uniform(0.01, 0.06)
        self.twinkle_offset = random.uniform(0, math.pi * 2)
        self.color_type = random.choice(["white", "white", "white", "blue", "yellow", "red"])

    def draw(self, surface, frame):
        brightness = self.base_brightness * (0.5 + 0.5 * math.sin(frame * self.twinkle_speed + self.twinkle_offset))
        b = int(clamp_val(brightness, 30, 255))

        if self.color_type == "white":
            color = (b, b, int(b * 0.95))
        elif self.color_type == "blue":
            color = (int(b * 0.6), int(b * 0.75), b)
        elif self.color_type == "yellow":
            color = (b, int(b * 0.9), int(b * 0.5))
        else:  # red
            color = (b, int(b * 0.55), int(b * 0.5))

        if self.size <= 1:
            surface.set_at((self.x, self.y), color)
        else:
            pygame.draw.circle(surface, color, (self.x, self.y), self.size)
            # Parlak yıldızlara çapraz ışın
            if self.size >= 3 and brightness > 200:
                length = self.size + 3
                for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
                    end_x = self.x + dx * length
                    end_y = self.y + dy * length
                    pygame.draw.line(surface, (*color[:3],), (self.x, self.y), (end_x, end_y), 1)


class ShootingStar:
    """Kayan yıldız efekti."""
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT // 3)
        self.speed = random.uniform(8, 16)
        self.angle = random.uniform(0.3, 0.8)
        self.life = random.randint(20, 50)
        self.max_life = self.life
        self.trail = []

    def update(self):
        self.x += self.speed * math.cos(self.angle)
        self.y += self.speed * math.sin(self.angle)
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > 15:
            self.trail.pop(0)
        self.life -= 1

    def draw(self, surface):
        for i, pos in enumerate(self.trail):
            progress = i / max(len(self.trail), 1)
            alpha = int(200 * progress * (self.life / self.max_life))
            size = max(1, int(3 * progress))
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 230, alpha), (size, size), size)
            surface.blit(s, (pos[0] - size, pos[1] - size))

    @property
    def is_alive(self):
        return self.life > 0


class Constellation:
    """Takımyıldızı - birkaç yıldız arasında çizgi."""
    def __init__(self):
        cx = random.randint(100, SCREEN_WIDTH - 100)
        cy = random.randint(80, SCREEN_HEIGHT - 80)
        self.stars = []
        count = random.randint(3, 6)
        for _ in range(count):
            sx = cx + random.randint(-120, 120)
            sy = cy + random.randint(-90, 90)
            sx = max(5, min(SCREEN_WIDTH - 5, sx))
            sy = max(5, min(SCREEN_HEIGHT - 5, sy))
            self.stars.append((sx, sy))

        # Birbirine yakın yıldızları bağla
        self.lines = []
        for i in range(len(self.stars)):
            for j in range(i + 1, len(self.stars)):
                dx = self.stars[i][0] - self.stars[j][0]
                dy = self.stars[i][1] - self.stars[j][1]
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < 150:
                    self.lines.append((i, j))

    def draw(self, surface, frame):
        # Çizgiler
        alpha = int(25 + 10 * math.sin(frame * 0.01))
        for i, j in self.lines:
            line_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            pygame.draw.line(line_surf, (100, 120, 200, alpha),
                           self.stars[i], self.stars[j], 1)
            surface.blit(line_surf, (0, 0))

        # Yıldız noktaları
        for sx, sy in self.stars:
            pygame.draw.circle(surface, (180, 190, 240), (sx, sy), 2)


def clamp_val(v, mn, mx):
    return max(mn, min(mx, v))


class Button:
    """Tıklanabilir buton."""
    def __init__(self, text, cx, cy, font, color_n, color_h, color_s=None, tag=None):
        self.text = text
        self.font = font
        self.color_normal = color_n
        self.color_hover = color_h
        self.color_selected = color_s or color_h
        self.tag = tag
        self.selected = False
        self.hovered = False
        r = font.render(text, True, color_n)
        self.rect = r.get_rect(center=(cx, cy))

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, surface, prefix=""):
        color = self.color_selected if self.selected else (self.color_hover if self.hovered else self.color_normal)
        rendered = self.font.render(prefix + self.text, True, color)
        rect = rendered.get_rect(center=self.rect.center)

        if self.hovered or self.selected:
            # Uzay tarzı altı çizgi (glow efektli)
            ly = rect.bottom + 4
            lw = rect.width
            glow_surf = pygame.Surface((lw + 10, 6), pygame.SRCALPHA)
            pygame.draw.line(glow_surf, (*color[:3], 100), (5, 3), (lw + 5, 3), 3)
            pygame.draw.line(glow_surf, (*color[:3], 200), (5, 3), (lw + 5, 3), 1)
            surface.blit(glow_surf, (rect.centerx - lw // 2 - 5, ly - 3))

        surface.blit(rendered, rect)


class Game:
    """Ana oyun sınıfı - Uzay Teması."""

    STATE_MENU = "menu"
    STATE_MODE = "mode"
    STATE_MAP = "map"
    STATE_DIFFICULTY = "difficulty"
    STATE_PLAYING = "playing"
    STATE_PAUSED = "paused"
    STATE_GAME_OVER = "game_over"

    def __init__(self):
        pygame.init()
        self.__screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.__clock = pygame.time.Clock()

        self.__font_title = pygame.font.Font(None, MENU_FONT_SIZE_TITLE)
        self.__font_subtitle = pygame.font.Font(None, 50)
        self.__font_option = pygame.font.Font(None, MENU_FONT_SIZE_OPTION)
        self.__font_small = pygame.font.Font(None, MENU_FONT_SIZE_SMALL)
        self.__font_tiny = pygame.font.Font(None, 20)

        self.__state = Game.STATE_MENU
        self.__running = True
        self.__two_player = False
        self.__selected_difficulty = None
        self.__selected_map = None

        self.__player = None
        self.__player2 = None
        self.__ai = None
        self.__balls = []
        self.__scoreboard = None
        self.__powerups = []
        self.__powerup_timer = 0
        self.__active_powerup_text = ""
        self.__powerup_text_timer = 0

        self.__particles = ParticleSystem()
        self.__sound = SoundManager()

        self.__frame_count = 0
        self.__score_flash = 0
        self.__screen_shake = 0
        self.__rally_count = 0
        self.__obstacles = []
        self.__blackholes = []
        self.__wormholes = []

        self.__mouse_pos = (0, 0)
        self.__mouse_clicked = False

        # --- Uzay arkaplanı ---
        self.__stars = [Star() for _ in range(STAR_COUNT)]
        self.__constellations = [Constellation() for _ in range(CONSTELLATION_COUNT)]
        self.__shooting_stars = []

        # Nebula yüzeyi (statik, bir kez oluştur)
        self.__nebula_surface = self._create_nebula()

        # Butonlar
        self.__menu_buttons = []
        self.__mode_buttons = []
        self.__map_buttons = []
        self.__diff_buttons = []
        self.__pause_buttons = []
        self.__gameover_buttons = []
        self._create_menu_buttons()

        self.__stats = {"total_hits": 0, "max_rally": 0, "games_played": 0}

    def _create_nebula(self):
        """Çok hafif nebula arkaplan yüzeyi."""
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

        # Çok hafif nebula bulutları (neredeyse görünmez)
        nebula_spots = [
            (200, 500, 200, NEBULA_BLUE),
            (900, 200, 250, NEBULA_PURPLE),
        ]
        for nx, ny, nr, nc in nebula_spots:
            for r in range(nr, 0, -8):
                alpha = int(3 * (r / nr))
                pygame.draw.circle(s, (*nc, alpha), (nx, ny), r)

        return s

    def _create_menu_buttons(self):
        cx = SCREEN_WIDTH // 2
        self.__menu_buttons = [
            Button("Oyunu Baslat", cx, 360, self.__font_option, MENU_UNSELECTED, MENU_SELECTED, NEON_GREEN, "play"),
            Button("Cikis", cx, 440, self.__font_option, MENU_UNSELECTED, NEON_RED, NEON_RED, "quit"),
        ]
        self.__menu_buttons[0].selected = True

        self.__mode_buttons = [
            Button("1 Oyuncu (Bilgisayara Karsi)", cx, 300, self.__font_option, MENU_UNSELECTED, SHIELD_CYAN, SHIELD_CYAN, "1p"),
            Button("2 Oyuncu (Arkadasa Karsi)", cx, 380, self.__font_option, MENU_UNSELECTED, SHIELD_MAGENTA, SHIELD_MAGENTA, "2p"),
            Button("< Geri", cx, 480, self.__font_small, MENU_UNSELECTED, NEON_RED, NEON_RED, "back"),
        ]

        diff_colors = [NEON_GREEN, NEON_YELLOW, NEON_RED]
        self.__diff_buttons = []
        for i, diff in enumerate(DIFFICULTIES):
            self.__diff_buttons.append(
                Button(diff["name"], cx, 270 + i * 90, self.__font_option,
                       MENU_UNSELECTED, diff_colors[i], diff_colors[i], f"diff_{i}")
            )
        self.__diff_buttons.append(
            Button("< Geri", cx, 270 + 3 * 90, self.__font_small, MENU_UNSELECTED, NEON_RED, NEON_RED, "back")
        )

        map_colors = [NEON_CYAN, NEON_ORANGE, NEON_MAGENTA]
        self.__map_buttons = []
        for i, m in enumerate(MAPS):
            self.__map_buttons.append(
                Button(m["name"], cx, 270 + i * 90, self.__font_option,
                       MENU_UNSELECTED, map_colors[i], map_colors[i], f"map_{i}")
            )
        self.__map_buttons.append(
            Button("< Geri", cx, 270 + 3 * 90, self.__font_small, MENU_UNSELECTED, NEON_RED, NEON_RED, "back")
        )

    def _create_pause_buttons(self):
        cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        self.__pause_buttons = [
            Button("Devam Et", cx, cy + 20, self.__font_option, MENU_UNSELECTED, NEON_GREEN, NEON_GREEN, "resume"),
            Button("Ana Menu", cx, cy + 80, self.__font_option, MENU_UNSELECTED, NEON_RED, NEON_RED, "menu"),
        ]

    def _create_gameover_buttons(self):
        cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        self.__gameover_buttons = [
            Button("Tekrar Oyna", cx, cy + 90, self.__font_option, MENU_UNSELECTED, NEON_GREEN, NEON_GREEN, "replay"),
            Button("Ana Menu", cx, cy + 160, self.__font_option, MENU_UNSELECTED, NEON_RED, NEON_RED, "menu"),
        ]

    def run(self):
        while self.__running:
            self.__frame_count += 1
            self.__mouse_clicked = False
            self._handle_events()
            self._update()
            self._draw()
            self.__clock.tick(FPS)
        pygame.quit()
        sys.exit()

    # ================================================================
    # OLAY YÖNETİMİ
    # ================================================================
    def _handle_events(self):
        self.__mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.__running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.__mouse_clicked = True
                self._handle_mouse_click()
            elif event.type == pygame.KEYDOWN:
                self._handle_key(event.key)

    def _handle_mouse_click(self):
        btn_map = {
            Game.STATE_MENU: self.__menu_buttons,
            Game.STATE_MODE: self.__mode_buttons,
            Game.STATE_MAP: self.__map_buttons,
            Game.STATE_DIFFICULTY: self.__diff_buttons,
            Game.STATE_PAUSED: self.__pause_buttons,
            Game.STATE_GAME_OVER: self.__gameover_buttons,
        }
        buttons = btn_map.get(self.__state, [])
        for btn in buttons:
            if btn.rect.collidepoint(self.__mouse_pos):
                self.__sound.play("menu_select")
                self._execute_button(btn)
                break

    def _execute_button(self, btn):
        tag = btn.tag
        if tag == "play":
            self.__state = Game.STATE_MODE
        elif tag == "quit":
            self.__running = False
        elif tag == "1p":
            self.__two_player = False
            self.__state = Game.STATE_MAP
        elif tag == "2p":
            self.__two_player = True
            self.__state = Game.STATE_MAP
        elif tag == "back":
            if self.__state == Game.STATE_MODE:
                self.__state = Game.STATE_MENU
            elif self.__state == Game.STATE_MAP:
                self.__state = Game.STATE_MODE
            elif self.__state == Game.STATE_DIFFICULTY:
                self.__state = Game.STATE_MAP
        elif tag and tag.startswith("map_"):
            idx = int(tag.split("_")[1])
            self.__selected_map = MAPS[idx]
            if self.__two_player:
                self._start_game(None)
            else:
                self.__state = Game.STATE_DIFFICULTY
        elif tag and tag.startswith("diff_"):
            idx = int(tag.split("_")[1])
            self._start_game(DIFFICULTIES[idx])
        elif tag == "resume":
            self.__state = Game.STATE_PLAYING
        elif tag == "menu":
            self.__state = Game.STATE_MENU
            self.__particles.clear()
        elif tag == "replay":
            if self.__two_player:
                self._start_game(None)
            else:
                self.__state = Game.STATE_DIFFICULTY

    def _handle_key(self, key):
        if self.__state == Game.STATE_MENU:
            if key == pygame.K_RETURN:
                sel = next((b for b in self.__menu_buttons if b.selected), None)
                if sel:
                    self.__sound.play("menu_select")
                    self._execute_button(sel)
            elif key in (pygame.K_UP, pygame.K_DOWN):
                self._cycle_buttons(self.__menu_buttons, 1 if key == pygame.K_DOWN else -1)
        elif self.__state == Game.STATE_MODE:
            if key == pygame.K_ESCAPE:
                self.__state = Game.STATE_MENU
            elif key == pygame.K_RETURN:
                sel = next((b for b in self.__mode_buttons if b.selected), None)
                if sel:
                    self.__sound.play("menu_select")
                    self._execute_button(sel)
            elif key in (pygame.K_UP, pygame.K_DOWN):
                self._cycle_buttons(self.__mode_buttons, 1 if key == pygame.K_DOWN else -1)
        elif self.__state == Game.STATE_MAP:
            if key == pygame.K_ESCAPE:
                self.__state = Game.STATE_MODE
            elif key == pygame.K_RETURN:
                sel = next((b for b in self.__map_buttons if b.selected), None)
                if sel:
                    self.__sound.play("menu_select")
                    self._execute_button(sel)
            elif key in (pygame.K_UP, pygame.K_DOWN):
                self._cycle_buttons(self.__map_buttons, 1 if key == pygame.K_DOWN else -1)
        elif self.__state == Game.STATE_DIFFICULTY:
            if key == pygame.K_ESCAPE:
                self.__state = Game.STATE_MAP
            elif key == pygame.K_RETURN:
                sel = next((b for b in self.__diff_buttons if b.selected), None)
                if sel:
                    self.__sound.play("menu_select")
                    self._execute_button(sel)
            elif key in (pygame.K_UP, pygame.K_DOWN):
                self._cycle_buttons(self.__diff_buttons, 1 if key == pygame.K_DOWN else -1)
        elif self.__state == Game.STATE_PLAYING:
            if key == pygame.K_ESCAPE:
                self._create_pause_buttons()
                self.__state = Game.STATE_PAUSED
            elif key == pygame.K_m:
                self.__sound.toggle_mute()
        elif self.__state == Game.STATE_PAUSED:
            if key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.__state = Game.STATE_PLAYING
        elif self.__state == Game.STATE_GAME_OVER:
            if key == pygame.K_RETURN:
                if self.__two_player:
                    self._start_game(None)
                else:
                    self.__state = Game.STATE_DIFFICULTY
            elif key == pygame.K_ESCAPE:
                self.__state = Game.STATE_MENU

    def _cycle_buttons(self, buttons, direction):
        self.__sound.play("menu_select")
        current = next((i for i, b in enumerate(buttons) if b.selected), 0)
        buttons[current].selected = False
        buttons[(current + direction) % len(buttons)].selected = True

    # ================================================================
    # GÜNCELLEME
    # ================================================================
    def _start_game(self, difficulty):
        self.__player = PlayerPaddle(PADDLE_MARGIN, SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2,
                                     PADDLE_COLOR_LEFT, pygame.K_w, pygame.K_s)
        if self.__two_player:
            self.__ai = None
            self.__player2 = PlayerPaddle(SCREEN_WIDTH - PADDLE_MARGIN - PADDLE_WIDTH,
                                          SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2,
                                          PADDLE_COLOR_RIGHT, pygame.K_UP, pygame.K_DOWN)
        else:
            self.__player2 = None
            self.__ai = AIPaddle(SCREEN_WIDTH - PADDLE_MARGIN - PADDLE_WIDTH,
                                  SCREEN_HEIGHT // 2 - PADDLE_HEIGHT // 2,
                                  PADDLE_COLOR_RIGHT, difficulty)
            self.__selected_difficulty = difficulty

        self.__balls = [Ball()]
        self.__scoreboard = ScoreBoard()
        self.__particles.clear()
        self.__powerups = []
        self.__powerup_timer = 0
        self.__rally_count = 0
        
        self.__obstacles = []
        self.__blackholes = []
        self.__wormholes = []
        map_id = self.__selected_map["id"] if self.__selected_map else "classic"
        
        if map_id == "asteroid":
            for _ in range(6):
                oy = random.randint(150, SCREEN_HEIGHT - 150)
                ox = SCREEN_WIDTH // 2 + random.choice([-180, -120, 120, 180]) + random.randint(-20, 20)
                sy = random.choice([-3, -2, 2, 3])
                self.__obstacles.append(Asteroid(ox, oy, random.randint(30, 50), random.randint(50, 90), speed_y=sy))
        elif map_id == "quantum":
            self.__blackholes.append(BlackHole(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, 40))
            w1 = Wormhole(SCREEN_WIDTH // 2, 100, 30, WORMHOLE_COLOR_1)
            w2 = Wormhole(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, 30, WORMHOLE_COLOR_2)
            w1.target = w2
            w2.target = w1
            self.__wormholes.extend([w1, w2])
        self.__stats["games_played"] += 1
        self.__state = Game.STATE_PLAYING

    def _update(self):
        # Kayan yıldız spawn
        if random.random() < SHOOTING_STAR_CHANCE:
            self.__shooting_stars.append(ShootingStar())

        for ss in self.__shooting_stars[:]:
            ss.update()
            if not ss.is_alive:
                self.__shooting_stars.remove(ss)

        # Buton hover
        btn_map = {
            Game.STATE_MENU: self.__menu_buttons,
            Game.STATE_MODE: self.__mode_buttons,
            Game.STATE_DIFFICULTY: self.__diff_buttons,
            Game.STATE_PAUSED: self.__pause_buttons,
            Game.STATE_GAME_OVER: self.__gameover_buttons,
        }
        buttons = btn_map.get(self.__state, [])
        for btn in buttons:
            btn.update(self.__mouse_pos)
            if btn.hovered:
                for b in buttons:
                    b.selected = False
                btn.selected = True

        if self.__state == Game.STATE_PLAYING:
            self._update_game()

        self.__particles.update()
        if self.__screen_shake > 0:
            self.__screen_shake -= 1
        if self.__powerup_text_timer > 0:
            self.__powerup_text_timer -= 1

    def _update_game(self):
        self.__player.update()
        rp = self.__player2 if self.__two_player else self.__ai
        if self.__two_player and self.__player2:
            self.__player2.update()
        elif self.__ai:
            self.__ai.update(balls=self.__balls)
        for ball in self.__balls:
            ball.update()
            
        for obs in self.__obstacles:
            obs.update()
        for bh in self.__blackholes:
            bh.update()
        for wh in self.__wormholes:
            wh.update()
            
        self.__scoreboard.update()

        self.__powerup_timer += 1
        if self.__powerup_timer >= POWERUP_SPAWN_INTERVAL and len(self.__powerups) < 4:
            self.__powerup_timer = 0
            self.__powerups.append(PowerUp(random.choice(list(PowerUp.TYPES.keys()))))

        for pu in self.__powerups:
            pu.update()

        self._check_collisions()
        self._check_powerup_collisions()
        self._check_scoring()

    def _check_collisions(self):
        rp = self.__player2 if self.__two_player else self.__ai
        if rp is None:
            return

        for ball in self.__balls:
            if ball.rect.colliderect(self.__player.rect) and ball.velocity_x < 0:
                hit = ball.bounce_off_paddle(self.__player)
                self.__particles.emit(hit[0], hit[1], SUN_OUTER, count=20)
                self.__particles.emit(hit[0], hit[1], SHIELD_CYAN, count=10)
                self.__sound.play("paddle_hit")
                self.__screen_shake = 5
                self.__rally_count += 1
                self.__stats["total_hits"] += 1
                self.__stats["max_rally"] = max(self.__stats["max_rally"], self.__rally_count)

            if ball.rect.colliderect(rp.rect) and ball.velocity_x > 0:
                hit = ball.bounce_off_paddle(rp)
                self.__particles.emit(hit[0], hit[1], SUN_OUTER, count=20)
                self.__particles.emit(hit[0], hit[1], SHIELD_MAGENTA, count=10)
                self.__sound.play("paddle_hit")
                self.__screen_shake = 5
                self.__rally_count += 1
                self.__stats["total_hits"] += 1
                self.__stats["max_rally"] = max(self.__stats["max_rally"], self.__rally_count)

            # Map Obstacles
            for obs in self.__obstacles:
                if ball.rect.colliderect(obs.rect):
                    ball.bounce_off_obstacle(obs.rect)
                    self.__particles.emit(ball.rect.centerx, ball.rect.centery, ASTEROID_COLOR, count=10)
                    self.__sound.play("paddle_hit")
                    self.__screen_shake = 3
                    
            # BlackHole Gravity
            for bh in self.__blackholes:
                dx = bh.rect.centerx - ball.rect.centerx
                dy = bh.rect.centery - ball.rect.centery
                dist = math.sqrt(dx*dx + dy*dy)
                if dist > 0 and dist < bh.radius * 4:
                    pull = 0.4 * (bh.radius * 4 - dist) / (bh.radius * 4)
                    ball._Ball__velocity_x += (dx / dist) * pull
                    ball._Ball__velocity_y += (dy / dist) * pull
                if dist < bh.radius:
                    ball.bounce_off_obstacle(bh.rect)

            # Wormhole Teleport
            for wh in self.__wormholes:
                if wh.cooldown <= 0 and ball.rect.colliderect(wh.rect):
                    if wh.target:
                        ball._rect.centerx = wh.target.rect.centerx
                        ball._rect.centery = wh.target.rect.centery
                        wh.target.cooldown = 40
                        wh.cooldown = 40
                        self.__particles.emit(wh.target.rect.centerx, wh.target.rect.centery, wh.target._color, count=20)
                        self.__sound.play("menu_select")

    def _check_powerup_collisions(self):
        rp = self.__player2 if self.__two_player else self.__ai
        for pu in self.__powerups[:]:
            if not pu.is_active:
                continue
            for ball in self.__balls[:]:
                if ball.rect.colliderect(pu.rect):
                    target = rp if ball.velocity_x > 0 else self.__player
                    ptype = pu.power_type
                    if ptype == "big_paddle" and target:
                        target.activate_big_paddle()
                        self.__active_powerup_text = f"{pu.info['name']} aktif!"
                    elif ptype == "speed_boost" and target:
                        target.activate_speed_boost()
                        self.__active_powerup_text = f"{pu.info['name']} aktif!"
                    elif ptype == "slow_ball":
                        for b in self.__balls:
                            b.slow_down()
                        self.__active_powerup_text = "Top yavasliyor!"
                    elif ptype == "multi_ball":
                        new_balls = ball.split()
                        self.__balls.extend(new_balls)
                        self.__active_powerup_text = "Coklu Top Kaosu!"
                        self.__screen_shake = 10
                        
                    self.__powerup_text_timer = 120
                    self.__particles.emit(pu.center_x, pu.center_y, pu.color, count=25)
                    self.__sound.play("menu_select")
                    if pu in self.__powerups:
                        self.__powerups.remove(pu)
                    break

    def _check_scoring(self):
        scored = False
        remaining = []
        for ball in self.__balls:
            if ball.is_out_left():
                self.__scoreboard.add_score_right()
                scored = True
            elif ball.is_out_right():
                self.__scoreboard.add_score_left()
                scored = True
            else:
                remaining.append(ball)

        if not remaining and self.__balls:
            self.__balls = [Ball()]
            remaining = self.__balls
            self.__rally_count = 0
            self.__player.reset()
            rp = self.__player2 if self.__two_player else self.__ai
            if rp:
                rp.reset()
            self.__powerups.clear()

        self.__balls = remaining

        if scored:
            self.__sound.play("score")
            self.__score_flash = 25
            if self.__scoreboard.check_winner():
                self._create_gameover_buttons()
                self.__state = Game.STATE_GAME_OVER
                self.__sound.play("win")

    # ================================================================
    # ÇİZİM
    # ================================================================
    def _draw(self):
        sx = sy = 0
        if self.__screen_shake > 0:
            sx = random.randint(-4, 4)
            sy = random.randint(-4, 4)

        # Uzay arkaplanı
        self.__screen.fill(DARK_BG)
        self.__screen.blit(self.__nebula_surface, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        # Takımyıldızları
        for c in self.__constellations:
            c.draw(self.__screen, self.__frame_count)

        # Yıldızlar
        for star in self.__stars:
            star.draw(self.__screen, self.__frame_count)

        # Kayan yıldızlar
        for ss in self.__shooting_stars:
            ss.draw(self.__screen)

        # Durum bazlı çizim
        if self.__state == Game.STATE_MENU:
            self._draw_menu()
        elif self.__state == Game.STATE_MODE:
            self._draw_mode_menu()
        elif self.__state == Game.STATE_MAP:
            self._draw_map_menu()
        elif self.__state == Game.STATE_DIFFICULTY:
            self._draw_difficulty_menu()
        elif self.__state == Game.STATE_PLAYING:
            self._draw_game(sx, sy)
        elif self.__state == Game.STATE_PAUSED:
            self._draw_game(0, 0)
            self._draw_overlay()
            self._draw_pause()
        elif self.__state == Game.STATE_GAME_OVER:
            self._draw_game(0, 0)
            self._draw_overlay()
            self._draw_gameover()

        fps = self.__font_tiny.render(f"FPS: {int(self.__clock.get_fps())}", True, (40, 45, 70))
        self.__screen.blit(fps, (10, SCREEN_HEIGHT - 22))

        pygame.display.flip()

    def _draw_menu(self):
        # Başlık glow
        title_text = "SPACE PONG"
        shadow = self.__font_title.render(title_text, True, (80, 60, 15))
        self.__screen.blit(shadow, shadow.get_rect(center=(SCREEN_WIDTH // 2 + 3, 143)))

        glow = 0.7 + 0.3 * math.sin(self.__frame_count * 0.04)
        title_color = (int(255 * glow), int(220 * glow), int(50 * glow))
        title = self.__font_title.render(title_text, True, title_color)
        self.__screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 140)))

        # Alt başlık
        sub = self.__font_small.render("Uzay Tenisi  •  OOP Edition", True, SUBTITLE_COLOR)
        self.__screen.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, 210)))

        # Mini güneş ikonu
        sun_y = 270
        for r in range(25, 0, -2):
            alpha = int(30 * (r / 25))
            s = pygame.Surface((50, 50), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 120, 0, alpha), (25, 25), r)
            self.__screen.blit(s, (SCREEN_WIDTH // 2 - 25, sun_y - 25), special_flags=pygame.BLEND_RGB_ADD)
        pygame.draw.circle(self.__screen, SUN_CORE, (SCREEN_WIDTH // 2, sun_y), 8)
        pygame.draw.circle(self.__screen, (255, 255, 200), (SCREEN_WIDTH // 2 - 2, sun_y - 2), 3)

        # Butonlar
        for btn in self.__menu_buttons:
            btn.draw(self.__screen, ">> " if btn.selected else "")

        # Kontroller
        cy = 520
        controls = [
            ("W / S", "Sol Kalkan"),
            ("Arrow / Down", "Sag Kalkan (2P)"),
            ("ESC", "Duraklat"),
            ("Mouse", "Menu Navigasyonu"),
        ]
        for i, (key, desc) in enumerate(controls):
            k = self.__font_small.render(key, True, SHIELD_CYAN)
            d = self.__font_small.render(f"  {desc}", True, (70, 75, 120))
            kx = SCREEN_WIDTH // 2 - 130
            self.__screen.blit(k, (kx, cy + i * 28))
            self.__screen.blit(d, (kx + k.get_width(), cy + i * 28))

        copy = self.__font_tiny.render("2026 - Space Pong OOP Project", True, (35, 40, 65))
        self.__screen.blit(copy, copy.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 22)))

    def _draw_mode_menu(self):
        title = self.__font_subtitle.render("Oyun Modu Secin", True, SUN_CORE)
        self.__screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 180)))

        for btn in self.__mode_buttons:
            btn.draw(self.__screen, ">> " if btn.selected else "")

        d1 = self.__font_small.render("Yapay zekaya karsi oyna", True, SUBTITLE_COLOR)
        d2 = self.__font_small.render("Ayni klavyede arkadasinla oyna", True, SUBTITLE_COLOR)
        self.__screen.blit(d1, d1.get_rect(center=(SCREEN_WIDTH // 2, 335)))
        self.__screen.blit(d2, d2.get_rect(center=(SCREEN_WIDTH // 2, 415)))

    def _draw_difficulty_menu(self):
        title = self.__font_subtitle.render("Zorluk Seviyesi", True, SUN_CORE)
        self.__screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 180)))

        for i, btn in enumerate(self.__diff_buttons):
            btn.draw(self.__screen, ">> " if btn.selected else "")
            if i < len(DIFFICULTIES) and btn.selected:
                desc = self.__font_small.render(DIFFICULTIES[i]["desc"], True, SUBTITLE_COLOR)
                self.__screen.blit(desc, desc.get_rect(center=(SCREEN_WIDTH // 2, btn.rect.bottom + 20)))

    def _draw_map_menu(self):
        title = self.__font_subtitle.render("Harita Secimi", True, SUN_CORE)
        self.__screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 180)))

        for i, btn in enumerate(self.__map_buttons):
            btn.draw(self.__screen, ">> " if btn.selected else "")
            if i < len(MAPS) and btn.selected:
                desc = self.__font_small.render(MAPS[i]["desc"], True, SUBTITLE_COLOR)
                self.__screen.blit(desc, desc.get_rect(center=(SCREEN_WIDTH // 2, btn.rect.bottom + 20)))

    def _draw_game(self, sx, sy):
        # Orta çizgi
        x = SCREEN_WIDTH // 2
        y = 0
        while y < SCREEN_HEIGHT:
            pygame.draw.rect(self.__screen, CENTER_LINE_COLOR,
                           (x - CENTER_LINE_WIDTH // 2, y, CENTER_LINE_WIDTH, CENTER_LINE_DASH_LENGTH))
            y += CENTER_LINE_DASH_LENGTH + CENTER_LINE_GAP

        if not all([self.__player, self.__balls, self.__scoreboard]):
            return
        rp = self.__player2 if self.__two_player else self.__ai
        if rp is None:
            return

        if sx != 0 or sy != 0:
            gs = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            self.__player.draw(gs)
            rp.draw(gs)
            for b in self.__balls:
                b.draw(gs)
            self.__scoreboard.draw(gs)
            self.__particles.draw(gs)
            for pu in self.__powerups:
                pu.draw(gs)
            for obs in self.__obstacles:
                obs.draw(gs)
            for bh in self.__blackholes:
                bh.draw(gs)
            for wh in self.__wormholes:
                wh.draw(gs)
            self.__screen.blit(gs, (sx, sy))
        else:
            self.__player.draw(self.__screen)
            rp.draw(self.__screen)
            for b in self.__balls:
                b.draw(self.__screen)
            self.__scoreboard.draw(self.__screen)
            self.__particles.draw(self.__screen)
            for pu in self.__powerups:
                pu.draw(self.__screen)
            for obs in self.__obstacles:
                obs.draw(self.__screen)
            for bh in self.__blackholes:
                bh.draw(self.__screen)
            for wh in self.__wormholes:
                wh.draw(self.__screen)

        if self.__score_flash > 0:
            self.__score_flash -= 1
            alpha = int(60 * (self.__score_flash / 25))
            flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            flash.fill((255, 200, 50, alpha))
            self.__screen.blit(flash, (0, 0))

        if self.__rally_count > 2:
            rc = SUN_CORE if self.__rally_count < 8 else SUN_OUTER if self.__rally_count < 15 else NEON_RED
            rt = self.__font_small.render(f"Ralli: {self.__rally_count}", True, rc)
            self.__screen.blit(rt, rt.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40)))

        if self.__powerup_text_timer > 0:
            pt = self.__font_small.render(self.__active_powerup_text, True, SUN_CORE)
            self.__screen.blit(pt, pt.get_rect(center=(SCREEN_WIDTH // 2, 110)))

        if self.__two_player:
            mt = self.__font_tiny.render("2 Oyunculu  |  P1: W/S  -  P2: Up/Down", True, (45, 50, 75))
        else:
            dn = self.__selected_difficulty["name"] if self.__selected_difficulty else ""
            mt = self.__font_tiny.render(f"1 Oyunculu  |  Zorluk: {dn}  |  W/S", True, (45, 50, 75))
        self.__screen.blit(mt, mt.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 15)))

    def _draw_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill(OVERLAY_COLOR)
        self.__screen.blit(overlay, (0, 0))

    def _draw_pause(self):
        cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        title = self.__font_title.render("DURAKLATILDI", True, SUN_CORE)
        self.__screen.blit(title, title.get_rect(center=(cx, cy - 60)))
        for btn in self.__pause_buttons:
            btn.draw(self.__screen, ">> " if btn.selected else "")

    def _draw_gameover(self):
        cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        winner = self.__scoreboard.check_winner()

        if winner == "left":
            text = "OYUNCU 1 KAZANDI!" if self.__two_player else "KAZANDINIZ!"
            color = SHIELD_CYAN if self.__two_player else NEON_GREEN
        else:
            text = "OYUNCU 2 KAZANDI!" if self.__two_player else "KAYBETTINIZ!"
            color = SHIELD_MAGENTA if self.__two_player else NEON_RED

        scale = 1.0 + 0.04 * math.sin(self.__frame_count * 0.08)
        wf = pygame.font.Font(None, int(72 * scale))
        wt = wf.render(text, True, color)
        self.__screen.blit(wt, wt.get_rect(center=(cx, cy - 60)))

        score = self.__font_option.render(
            f"{self.__scoreboard.score_left}  -  {self.__scoreboard.score_right}", True, WHITE)
        self.__screen.blit(score, score.get_rect(center=(cx, cy)))

        stats = [
            f"Toplam Vurus: {self.__stats['total_hits']}",
            f"En Uzun Ralli: {self.__stats['max_rally']}",
        ]
        for i, s in enumerate(stats):
            st = self.__font_small.render(s, True, SUBTITLE_COLOR)
            self.__screen.blit(st, st.get_rect(center=(cx, cy + 35 + i * 25)))

        for btn in self.__gameover_buttons:
            btn.draw(self.__screen, ">> " if btn.selected else "")
