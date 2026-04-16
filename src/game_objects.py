# ============================================================================
# game_objects.py - Oyun Nesneleri (UZAY TEMASI)
# ============================================================================

import pygame
import random
import math
from abc import ABC, abstractmethod

from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    PADDLE_WIDTH, PADDLE_HEIGHT, PADDLE_SPEED, PADDLE_MARGIN,
    PADDLE_COLOR_LEFT, PADDLE_COLOR_RIGHT,
    BALL_SIZE, BALL_SPEED_INITIAL, BALL_SPEED_INCREMENT, BALL_MAX_SPEED,
    BALL_COLOR, WHITE, SCORE_COLOR,
    WINNING_SCORE, GLOW_RADIUS, GLOW_INTENSITY,
    POWERUP_SIZE, POWERUP_DURATION,
    SUN_CORE, SUN_INNER, SUN_OUTER, SUN_CORONA,
    SHIELD_CYAN, SHIELD_CYAN_BRIGHT, SHIELD_MAGENTA, SHIELD_MAGENTA_BRIGHT,
    NEON_CYAN, NEON_MAGENTA, NEON_YELLOW, NEON_ORANGE, NEON_BLUE, NEON_GREEN
)
from src.utils import clamp


# ============================================================================
# SOYUT TEMEL SINIF
# ============================================================================
class GameObject(ABC):
    """Tüm oyun nesneleri için soyut temel sınıf (Abstraction)."""

    def __init__(self, x, y, width, height, color):
        self._rect = pygame.Rect(x, y, width, height)
        self._color = color
        self._active = True

    @abstractmethod
    def update(self):
        pass

    @abstractmethod
    def draw(self, surface):
        pass

    @abstractmethod
    def reset(self):
        pass

    @property
    def rect(self):
        return self._rect

    @property
    def x(self):
        return self._rect.x

    @x.setter
    def x(self, value):
        self._rect.x = value

    @property
    def y(self):
        return self._rect.y

    @y.setter
    def y(self, value):
        self._rect.y = value

    @property
    def center_x(self):
        return self._rect.centerx

    @property
    def center_y(self):
        return self._rect.centery

    @property
    def color(self):
        return self._color

    @color.setter
    def color(self, value):
        self._color = value

    @property
    def is_active(self):
        return self._active

    @is_active.setter
    def is_active(self, value):
        self._active = value

    def _draw_glow(self, surface, color, center, radius=GLOW_RADIUS, intensity=GLOW_INTENSITY):
        glow_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for i in range(radius, 0, -3):
            alpha = int(intensity * (i / radius))
            pygame.draw.circle(glow_surf, (*color[:3], alpha), (radius, radius), i)
        surface.blit(glow_surf, (center[0] - radius, center[1] - radius),
                     special_flags=pygame.BLEND_RGB_ADD)


# ============================================================================
# RAKET: UZAY ENERJİ KALKANI
# ============================================================================
class Paddle(GameObject):
    """Enerji kalkanı şeklinde uzay raketi (Inheritance)."""

    def __init__(self, x, y, color, speed=PADDLE_SPEED):
        super().__init__(x, y, PADDLE_WIDTH, PADDLE_HEIGHT, color)
        self.__speed = speed
        self.__base_speed = speed
        self.__initial_y = y
        self.__initial_height = PADDLE_HEIGHT
        self._direction = 0
        self.__power_timer = 0
        self.__powered_up = False
        self.__pulse_timer = 0

        # Hangi taraf olduğunu belirle
        self.__is_left = (x < SCREEN_WIDTH // 2)
        if self.__is_left:
            self.__bright_color = SHIELD_CYAN_BRIGHT
        else:
            self.__bright_color = SHIELD_MAGENTA_BRIGHT

    def update(self):
        self._rect.y += self._direction * self.__speed
        self._rect.y = clamp(self._rect.y, 0, SCREEN_HEIGHT - self._rect.height)
        self.__pulse_timer += 1

        if self.__power_timer > 0:
            self.__power_timer -= 1
            if self.__power_timer <= 0:
                self._deactivate_power()

    def draw(self, surface):
        cx, cy = self._rect.centerx, self._rect.centery
        h = self._rect.height
        w = self._rect.width

        # Glow efekti (uzay kalkanı parlaması)
        pulse = 0.7 + 0.3 * math.sin(self.__pulse_timer * 0.06)
        glow_intensity = int(60 * pulse)
        self._draw_glow(surface, self._color, (cx, cy), radius=40, intensity=glow_intensity)

        # Dış enerji halkası
        shield_surf = pygame.Surface((w + 20, h + 20), pygame.SRCALPHA)
        sw, sh = shield_surf.get_size()

        # Kalkan çizgileri (dikey enerji çubukları)
        for i in range(0, h, 4):
            seg_alpha = int(180 * pulse * (1.0 - abs(i - h / 2) / (h / 2) * 0.3))
            seg_width = w + int(4 * math.sin((i + self.__pulse_timer * 2) * 0.05))
            seg_color = (*self._color[:3], seg_alpha)
            pygame.draw.rect(shield_surf, seg_color,
                           (10 + (w - seg_width) // 2, 10 + i, seg_width, 3),
                           border_radius=2)

        surface.blit(shield_surf, (cx - sw // 2, cy - sh // 2))

        # İç çekirdek (parlak çizgi)
        inner_alpha = int(220 * pulse)
        inner_surf = pygame.Surface((6, h - 10), pygame.SRCALPHA)
        inner_surf.fill((*self.__bright_color[:3], inner_alpha))
        surface.blit(inner_surf, (cx - 3, cy - (h - 10) // 2))

        # Üst ve alt uç noktaları (enerji düğümleri)
        node_size = int(5 * pulse)
        pygame.draw.circle(surface, self.__bright_color, (cx, self._rect.top + 3), node_size)
        pygame.draw.circle(surface, self.__bright_color, (cx, self._rect.bottom - 3), node_size)

        # Power-up göstergesi
        if self.__powered_up:
            pygame.draw.rect(surface, NEON_YELLOW, self._rect.inflate(8, 8), 2, border_radius=4)

    def reset(self):
        self._rect.y = self.__initial_y
        self._rect.height = self.__initial_height
        self._direction = 0
        self.__speed = self.__base_speed
        self.__power_timer = 0
        self.__powered_up = False

    def activate_big_paddle(self):
        self._rect.height = int(self.__initial_height * 1.6)
        self.__powered_up = True
        self.__power_timer = POWERUP_DURATION

    def activate_speed_boost(self):
        self.__speed = int(self.__base_speed * 1.5)
        self.__powered_up = True
        self.__power_timer = POWERUP_DURATION

    def _deactivate_power(self):
        self._rect.height = self.__initial_height
        self.__speed = self.__base_speed
        self.__powered_up = False

    @property
    def speed(self):
        return self.__speed

    @property
    def direction(self):
        return self._direction

    @direction.setter
    def direction(self, value):
        self._direction = clamp(value, -1, 1)


# ============================================================================
# OYUNCU RAKETİ (Polymorphism)
# ============================================================================
class PlayerPaddle(Paddle):
    def __init__(self, x, y, color, up_key=pygame.K_w, down_key=pygame.K_s):
        super().__init__(x, y, color)
        self.__up_key = up_key
        self.__down_key = down_key

    def update(self):
        keys = pygame.key.get_pressed()
        self._direction = 0
        if keys[self.__up_key]:
            self._direction = -1
        elif keys[self.__down_key]:
            self._direction = 1
        super().update()


# ============================================================================
# AI RAKETİ (Polymorphism)
# ============================================================================
class AIPaddle(Paddle):
    def __init__(self, x, y, color, difficulty):
        super().__init__(x, y, color, speed=int(PADDLE_SPEED * difficulty["ai_speed_factor"]))
        self.__reaction_delay = difficulty["ai_reaction"]
        self.__frame_counter = 0
        self.__target_y = SCREEN_HEIGHT // 2

    def update(self, balls=None):
        if balls:
            self.__frame_counter += 1
            if self.__frame_counter >= self.__reaction_delay:
                self.__frame_counter = 0
                approaching = [b for b in balls if b.velocity_x > 0]
                if approaching:
                    target_ball = max(approaching, key=lambda b: b.x)
                    self.__target_y = target_ball.center_y + random.randint(-20, 20)
                else:
                    self.__target_y = SCREEN_HEIGHT // 2

            paddle_center = self._rect.centery
            dead_zone = 12
            if paddle_center < self.__target_y - dead_zone:
                self._direction = 1
            elif paddle_center > self.__target_y + dead_zone:
                self._direction = -1
            else:
                self._direction = 0
        Paddle.update(self)

    def set_difficulty(self, difficulty):
        self.__reaction_delay = difficulty["ai_reaction"]


# ============================================================================
# TOP: GÜNEŞ
# ============================================================================
class Ball(GameObject):
    """Güneş şeklinde oyun topu."""

    def __init__(self):
        x = SCREEN_WIDTH // 2 - BALL_SIZE // 2
        y = SCREEN_HEIGHT // 2 - BALL_SIZE // 2 + random.choice([-120, -80, 80, 120])
        super().__init__(x, y, BALL_SIZE, BALL_SIZE, SUN_CORE)
        self.__velocity_x = BALL_SPEED_INITIAL * random.choice([-1, 1])
        self.__velocity_y = BALL_SPEED_INITIAL * random.uniform(-0.8, 0.8)
        self.__speed = BALL_SPEED_INITIAL
        self.__trail = []
        self.__hit_count = 0
        self.__corona_timer = 0

    def update(self):
        self._rect.x += self.__velocity_x
        self._rect.y += self.__velocity_y
        self.__corona_timer += 1

        if self._rect.top <= 0:
            self._rect.top = 0
            self.__velocity_y = abs(self.__velocity_y)
        elif self._rect.bottom >= SCREEN_HEIGHT:
            self._rect.bottom = SCREEN_HEIGHT
            self.__velocity_y = -abs(self.__velocity_y)

        self.__trail.append((self._rect.centerx, self._rect.centery))
        if len(self.__trail) > 12:
            self.__trail.pop(0)

    def draw(self, surface):
        cx, cy = self._rect.centerx, self._rect.centery
        r = BALL_SIZE // 2

        # İz efekti (güneş izi - turuncu → sarı solarak)
        for i, pos in enumerate(self.__trail):
            progress = i / max(len(self.__trail), 1)
            alpha = int(100 * progress)
            size = max(2, int(r * 0.8 * progress))
            trail_color = (255, int(120 + 100 * progress), 0, alpha)
            trail_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, trail_color, (size, size), size)
            surface.blit(trail_surf, (pos[0] - size, pos[1] - size))

        # Corona (güneş taçküresi) - dış glow
        corona_pulse = 1.0 + 0.15 * math.sin(self.__corona_timer * 0.1)
        corona_r = int(r * 3.5 * corona_pulse)
        corona_surf = pygame.Surface((corona_r * 2, corona_r * 2), pygame.SRCALPHA)
        for cr in range(corona_r, 0, -2):
            progress = cr / corona_r
            alpha = int(40 * progress)
            color = (255, int(80 + 60 * progress), 0, alpha)
            pygame.draw.circle(corona_surf, color, (corona_r, corona_r), cr)
        surface.blit(corona_surf, (cx - corona_r, cy - corona_r),
                     special_flags=pygame.BLEND_RGB_ADD)

        # Güneş lekeleri (solar flare efekti)
        flare_count = 8
        for i in range(flare_count):
            angle = (self.__corona_timer * 0.02 + i * (2 * math.pi / flare_count))
            flare_r = r * (1.3 + 0.3 * math.sin(self.__corona_timer * 0.08 + i))
            fx = cx + math.cos(angle) * flare_r * 0.8
            fy = cy + math.sin(angle) * flare_r * 0.8
            flare_surf = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(flare_surf, (255, 200, 50, 80), (4, 4), 4)
            surface.blit(flare_surf, (int(fx) - 4, int(fy) - 4),
                        special_flags=pygame.BLEND_RGB_ADD)

        # İç katman - turuncu
        pygame.draw.circle(surface, SUN_OUTER, (cx, cy), r + 2)

        # Orta katman - sarı-turuncu
        pygame.draw.circle(surface, SUN_INNER, (cx, cy), r)

        # Çekirdek - parlak sarı
        pygame.draw.circle(surface, SUN_CORE, (cx, cy), r - 3)

        # Beyaz merkez noktası
        pygame.draw.circle(surface, (255, 255, 220), (cx - 2, cy - 2), 3)

    def reset(self):
        self._rect.x = SCREEN_WIDTH // 2 - BALL_SIZE // 2
        self._rect.y = SCREEN_HEIGHT // 2 - BALL_SIZE // 2 + random.choice([-120, -80, 80, 120])
        self.__speed = BALL_SPEED_INITIAL
        angle = random.uniform(-math.pi / 4, math.pi / 4)
        direction = random.choice([-1, 1])
        self.__velocity_x = self.__speed * math.cos(angle) * direction
        self.__velocity_y = self.__speed * math.sin(angle)
        self.__trail.clear()
        self.__hit_count = 0

    def bounce_off_paddle(self, paddle):
        hit_point = (self._rect.centerx, self._rect.centery)
        relative_hit = (self._rect.centery - paddle.rect.centery) / (paddle.rect.height / 2)
        relative_hit = clamp(relative_hit, -1, 1)
        self.__speed = min(self.__speed + BALL_SPEED_INCREMENT, BALL_MAX_SPEED)
        self.__hit_count += 1
        max_angle = math.pi / 3
        angle = relative_hit * max_angle
        direction = 1 if self.__velocity_x < 0 else -1
        self.__velocity_x = self.__speed * math.cos(angle) * direction
        self.__velocity_y = self.__speed * math.sin(angle)
        return hit_point

    def bounce_off_obstacle(self, obstacle_rect):
        dr = abs(self._rect.right - obstacle_rect.left)
        dl = abs(self._rect.left - obstacle_rect.right)
        db = abs(self._rect.bottom - obstacle_rect.top)
        dt = abs(self._rect.top - obstacle_rect.bottom)
        m = min(dr, dl, db, dt)
        if m == dr or m == dl:
            self.__velocity_x = -self.__velocity_x
        if m == db or m == dt:
            self.__velocity_y = -self.__velocity_y

    def slow_down(self):
        self.__speed = max(BALL_SPEED_INITIAL * 0.6, self.__speed * 0.6)
        speed_ratio = self.__speed / max(abs(self.__velocity_x), abs(self.__velocity_y), 0.1)
        self.__velocity_x *= speed_ratio * 0.6
        self.__velocity_y *= speed_ratio * 0.6

    def split(self):
        b1 = Ball()
        b1._rect.x = self._rect.x
        b1._rect.y = self._rect.y
        b1._Ball__speed = self.__speed
        b1._Ball__velocity_x = self.__velocity_x
        b1._Ball__velocity_y = -self.__velocity_y
        
        b2 = Ball()
        b2._rect.x = self._rect.x
        b2._rect.y = self._rect.y
        b2._Ball__speed = self.__speed
        b2._Ball__velocity_x = self.__velocity_x
        b2._Ball__velocity_y = self.__velocity_y * 1.5
        return [b1, b2]

    def is_out_left(self):
        return self._rect.right < 0

    def is_out_right(self):
        return self._rect.left > SCREEN_WIDTH

    @property
    def velocity_x(self):
        return self.__velocity_x

    @property
    def velocity_y(self):
        return self.__velocity_y

    @property
    def hit_count(self):
        return self.__hit_count


# ============================================================================
# SKOR TABLOSU
# ============================================================================
class ScoreBoard(GameObject):
    def __init__(self):
        super().__init__(0, 0, SCREEN_WIDTH, 80, SCORE_COLOR)
        self.__score_left = 0
        self.__score_right = 0
        self.__font = None
        self.__small_font = None
        self.__combo_left = 0
        self.__combo_right = 0

    def _ensure_fonts(self):
        if self.__font is None:
            self.__font = pygame.font.Font(None, 80)
            self.__small_font = pygame.font.Font(None, 30)

    def update(self):
        pass

    def draw(self, surface):
        self._ensure_fonts()

        left_text = self.__font.render(str(self.__score_left), True, SHIELD_CYAN)
        surface.blit(left_text, left_text.get_rect(center=(SCREEN_WIDTH // 4, 45)))

        right_text = self.__font.render(str(self.__score_right), True, SHIELD_MAGENTA)
        surface.blit(right_text, right_text.get_rect(center=(3 * SCREEN_WIDTH // 4, 45)))

        vs = self.__small_font.render("☀", True, SUN_CORE)
        surface.blit(vs, vs.get_rect(center=(SCREEN_WIDTH // 2, 45)))

        if self.__combo_left > 1:
            t = self.__small_font.render(f"x{self.__combo_left}", True, NEON_ORANGE)
            surface.blit(t, (SCREEN_WIDTH // 4 - 15, 75))
        if self.__combo_right > 1:
            t = self.__small_font.render(f"x{self.__combo_right}", True, NEON_ORANGE)
            surface.blit(t, (3 * SCREEN_WIDTH // 4 - 15, 75))

    def reset(self):
        self.__score_left = 0
        self.__score_right = 0
        self.__combo_left = 0
        self.__combo_right = 0

    def add_score_left(self):
        self.__score_left += 1
        self.__combo_left += 1
        self.__combo_right = 0

    def add_score_right(self):
        self.__score_right += 1
        self.__combo_right += 1
        self.__combo_left = 0

    @property
    def score_left(self):
        return self.__score_left

    @property
    def score_right(self):
        return self.__score_right

    def check_winner(self):
        if self.__score_left >= WINNING_SCORE:
            return "left"
        elif self.__score_right >= WINNING_SCORE:
            return "right"
        return None


# ============================================================================
# POWER-UP (Uzay kristali)
# ============================================================================
class PowerUp(GameObject):
    TYPES = {
        "big_paddle": {"color": NEON_YELLOW, "symbol": "+", "name": "Buyuk Kalkan"},
        "speed_boost": {"color": NEON_ORANGE, "symbol": ">", "name": "Hiz Artisi"},
        "slow_ball": {"color": NEON_BLUE, "symbol": "*", "name": "Yavas Top"},
        "multi_ball": {"color": NEON_MAGENTA, "symbol": "oo", "name": "Coklu Top"},
    }

    def __init__(self, power_type):
        side = random.choice([-1, 1])
        x = SCREEN_WIDTH // 2 + side * random.randint(150, 400)
        y = random.randint(80, SCREEN_HEIGHT - 80)
        info = PowerUp.TYPES[power_type]
        super().__init__(x, y, POWERUP_SIZE, POWERUP_SIZE, info["color"])
        self.__type = power_type
        self.__info = info
        self.__timer = 0
        self.__font = None

    def update(self):
        self.__timer += 1

    def draw(self, surface):
        if not self._active:
            return

        pulse = 1.0 + 0.2 * math.sin(self.__timer * 0.08)
        size = int(POWERUP_SIZE * pulse)
        cx, cy = self._rect.centerx, self._rect.centery

        # Uzay kristali glow
        self._draw_glow(surface, self._color, (cx, cy), radius=30, intensity=40)

        # Dönen kristal (altıgen)
        angle_offset = self.__timer * 0.03
        points = []
        for i in range(6):
            a = angle_offset + i * (math.pi / 3)
            px = cx + math.cos(a) * size // 2
            py = cy + math.sin(a) * size // 2
            points.append((px, py))

        # Dış çizgi
        crystal_surf = pygame.Surface((size + 20, size + 20), pygame.SRCALPHA)
        offset_points = [(p[0] - cx + size // 2 + 10, p[1] - cy + size // 2 + 10) for p in points]
        pygame.draw.polygon(crystal_surf, (*self._color, 50), offset_points)
        pygame.draw.polygon(crystal_surf, (*self._color, 180), offset_points, 2)
        surface.blit(crystal_surf, (cx - size // 2 - 10, cy - size // 2 - 10))

        # Sembol
        if self.__font is None:
            self.__font = pygame.font.Font(None, 22)
        sym = self.__font.render(self.__info["symbol"], True, WHITE)
        surface.blit(sym, sym.get_rect(center=(cx, cy)))

    def reset(self):
        self._active = False

    @property
    def power_type(self):
        return self.__type

    @property
    def info(self):
        return self.__info

# ============================================================================
# HARİTA ENGELLERİ (Obstacles)
# ============================================================================
from src.constants import ASTEROID_COLOR, BLACKHOLE_COLOR, BLACKHOLE_GLOW_COLOR, WORMHOLE_COLOR_1, WORMHOLE_COLOR_2

class Asteroid(GameObject):
    def __init__(self, x, y, width, height, speed_y=0):
        super().__init__(x, y, width, height, ASTEROID_COLOR)
        self.speed_y = speed_y
        self.base_y = y
        self.timer = random.randint(0, 100)
    
    def update(self):
        self.timer += 1
        if self.speed_y != 0:
            self._rect.y = self.base_y + math.sin(self.timer * 0.02) * self.speed_y
            
    def draw(self, surface):
        cx, cy = self._rect.centerx, self._rect.centery
        w, h = self._rect.width, self._rect.height
        pygame.draw.ellipse(surface, self._color, self._rect)
        pygame.draw.ellipse(surface, (150, 140, 160), self._rect, 2)
        
        # Kraterler
        pygame.draw.circle(surface, (100, 90, 110), (cx - w//4, cy - h//4), min(w, h)//6)
        pygame.draw.circle(surface, (90, 80, 100), (cx + w//4, cy + h//5), min(w, h)//5)
        
    def reset(self):
        self._rect.y = self.base_y

class BlackHole(GameObject):
    def __init__(self, x, y, radius):
        super().__init__(x - radius, y - radius, radius*2, radius*2, BLACKHOLE_COLOR)
        self.radius = radius
        self.timer = 0
        
    def update(self):
        self.timer += 1
        
    def draw(self, surface):
        cx, cy = self._rect.centerx, self._rect.centery
        self._draw_glow(surface, BLACKHOLE_GLOW_COLOR, (cx, cy), radius=self.radius*3, intensity=120)
        pygame.draw.circle(surface, self._color, (cx, cy), self.radius)
        # Event horizon
        pygame.draw.circle(surface, (120, 50, 200), (cx, cy), self.radius+2, 2)
        
        # Dönen madde
        angle = self.timer * 0.1
        rx = cx + math.cos(angle) * (self.radius * 1.5)
        ry = cy + math.sin(angle) * (self.radius * 1.5)
        pygame.draw.circle(surface, (200, 100, 255), (int(rx), int(ry)), 3)

    def reset(self):
        pass

class Wormhole(GameObject):
    def __init__(self, x, y, radius, color):
        super().__init__(x - radius, y - radius, radius*2, radius*2, color)
        self.radius = radius
        self.timer = 0
        self.target = None # Diğer wormhole
        self.cooldown = 0
        
    def update(self):
        self.timer += 1
        if self.cooldown > 0:
            self.cooldown -= 1
            
    def draw(self, surface):
        cx, cy = self._rect.centerx, self._rect.centery
        pulse = 1.0 + 0.1 * math.sin(self.timer * 0.1)
        r = int(self.radius * pulse)
        self._draw_glow(surface, self._color, (cx, cy), radius=r*2, intensity=80)
        pygame.draw.circle(surface, (30, 30, 30), (cx, cy), r)
        
        # Spiral
        for i in range(4):
            angle = self.timer * 0.05 + i * (math.pi / 2)
            for d in range(10, r, 5):
                dx = cx + math.cos(angle + d*0.1) * d
                dy = cy + math.sin(angle + d*0.1) * d
                pygame.draw.circle(surface, self._color, (int(dx), int(dy)), 2)

    def reset(self):
        self.cooldown = 0
