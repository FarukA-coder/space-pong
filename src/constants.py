# ============================================================================
# constants.py - Oyun Sabitleri (UZAY TEMASI)
# ============================================================================

# --- Ekran Ayarları ---
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 750
FPS = 60
TITLE = "Space Pong - Uzay Tenisi"

# --- Uzay Renk Paleti ---
BLACK = (2, 2, 8)
WHITE = (255, 255, 255)
DARK_BG = (3, 3, 12)
SPACE_DEEP = (5, 5, 18)

# Yıldız renkleri
STAR_WHITE = (220, 225, 255)
STAR_BLUE = (150, 180, 255)
STAR_YELLOW = (255, 240, 180)
STAR_RED = (255, 180, 160)

# Güneş renkleri (top)
SUN_CORE = (255, 220, 50)
SUN_INNER = (255, 180, 0)
SUN_OUTER = (255, 120, 0)
SUN_CORONA = (255, 80, 0)

# Raket renkleri (enerji kalkanı)
SHIELD_CYAN = (0, 200, 255)
SHIELD_CYAN_BRIGHT = (100, 230, 255)
SHIELD_MAGENTA = (200, 50, 255)
SHIELD_MAGENTA_BRIGHT = (230, 130, 255)

# Nebula renkleri
NEBULA_BLUE = (20, 30, 80)
NEBULA_PURPLE = (40, 15, 60)
NEBULA_RED = (50, 10, 25)

# UI renkler
SCORE_COLOR = (200, 200, 255)
TITLE_COLOR = (255, 220, 100)
MENU_SELECTED = (100, 255, 200)
MENU_UNSELECTED = (100, 110, 160)
MENU_HOVER = (200, 220, 255)
SUBTITLE_COLOR = (140, 150, 200)
OVERLAY_COLOR = (2, 2, 10, 200)

# Neon (UI/efekt)
NEON_CYAN = SHIELD_CYAN
NEON_MAGENTA = SHIELD_MAGENTA
NEON_GREEN = (100, 255, 180)
NEON_YELLOW = SUN_CORE
NEON_ORANGE = SUN_OUTER
NEON_PINK = (255, 120, 200)
NEON_RED = (255, 80, 80)
NEON_BLUE = (80, 140, 255)

# --- Raket Ayarları ---
PADDLE_WIDTH = 16
PADDLE_HEIGHT = 110
PADDLE_SPEED = 8
PADDLE_MARGIN = 40
PADDLE_COLOR_LEFT = SHIELD_CYAN
PADDLE_COLOR_RIGHT = SHIELD_MAGENTA

# --- Top (Güneş) Ayarları ---
BALL_SIZE = 18
BALL_SPEED_INITIAL = 10
BALL_SPEED_INCREMENT = 1.0
BALL_MAX_SPEED = 24
BALL_COLOR = SUN_CORE

# --- Skor ---
WINNING_SCORE = 7

# --- Zorluk ---
DIFFICULTY_EASY = {"name": "Kolay", "ai_speed_factor": 0.55, "ai_reaction": 45, "desc": "Sakin bir uzay yolculuğu"}
DIFFICULTY_MEDIUM = {"name": "Orta", "ai_speed_factor": 0.8, "ai_reaction": 22, "desc": "Asteroid kuşağında meydan okuma"}
DIFFICULTY_HARD = {"name": "Zor", "ai_speed_factor": 1.0, "ai_reaction": 6, "desc": "Kara delik sınırında savaş!"}
DIFFICULTIES = [DIFFICULTY_EASY, DIFFICULTY_MEDIUM, DIFFICULTY_HARD]

# --- Parçacık ---
PARTICLE_COUNT = 15
PARTICLE_LIFETIME = 35
PARTICLE_SPEED = 5
PARTICLE_SIZE_MIN = 2
PARTICLE_SIZE_MAX = 6

# --- Font ---
MENU_FONT_SIZE_TITLE = 90
MENU_FONT_SIZE_OPTION = 40
MENU_FONT_SIZE_SMALL = 26

# --- Orta Çizgi (Uzay çizgisi) ---
CENTER_LINE_DASH_LENGTH = 12
CENTER_LINE_GAP = 10
CENTER_LINE_WIDTH = 2
CENTER_LINE_COLOR = (25, 30, 60)

# --- Glow ---
GLOW_RADIUS = 25
GLOW_INTENSITY = 90

# --- Power-Up ---
POWERUP_SIZE = 30
POWERUP_DURATION = 300
POWERUP_SPAWN_INTERVAL = 240

# --- Yıldız Alanı ---
STAR_COUNT = 200
STAR_TWINKLE_SPEED = 0.03
CONSTELLATION_COUNT = 5
SHOOTING_STAR_CHANCE = 0.003  # Her karede kayan yıldız olasılığı

# --- Harita ve Engeller ---
ASTEROID_COLOR = (120, 110, 130)
BLACKHOLE_COLOR = (10, 0, 20)
BLACKHOLE_GLOW_COLOR = (80, 20, 120)
WORMHOLE_COLOR_1 = (0, 255, 150)
WORMHOLE_COLOR_2 = (255, 50, 150)

MAP_CLASSIC = {"id": "classic", "name": "Klasik Uzay", "desc": "Engelsiz, saf yetenek."}
MAP_ASTEROID = {"id": "asteroid", "name": "Asteroid Kusagi", "desc": "Ortada seken uzay kayalari."}
MAP_QUANTUM = {"id": "quantum", "name": "Kuantum Alani", "desc": "Portallar ve karadelikler!"}
MAPS = [MAP_CLASSIC, MAP_ASTEROID, MAP_QUANTUM]
