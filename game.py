"""
SPACE TURDS - the competitive, deeply unhinged edition.

Ugly aliens are pooping on the planet. Blast the turds before they splash down,
and blast the aliens before they drop any more. Chain kills for combo
multipliers, climb the leaderboard, and beat today's Daily Challenge.

Controls
    Mouse / arrow keys / A-D   move the ship
    Hold click / SPACE         fire
    P or ESC                   pause
    M                          mute
"""
import datetime
import json
import math
import os
import random
import subprocess
import sys
import zlib

import pygame

import sprites

# --------------------------------------------------------------------------
# Config
# --------------------------------------------------------------------------
W, H = 640, 640
FPS = 60
HERE = os.path.dirname(os.path.abspath(__file__))
SAVE_PATH = os.path.join(HERE, "spaceturds_save.json")


def asset(name):
    return os.path.join(HERE, name)


BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 60, 60)
GREEN = (80, 230, 110)
YELLOW = (255, 220, 60)
ORANGE = (255, 150, 40)
CYAN = (70, 220, 255)
PURPLE = (190, 110, 255)
PINK = (255, 110, 190)
GOLD = (255, 205, 50)
BROWN = (120, 72, 30)
GREY = (150, 150, 170)
DIM = (90, 90, 110)
GOO = [(120, 200, 60), (170, 230, 90), (80, 140, 40), (200, 240, 140)]
MULT_COLORS = [WHITE, GREEN, CYAN, YELLOW, ORANGE, PINK, PURPLE, RED]

RANKS = [
    (0, "Toilet Trainee"),
    (1000, "Plunger Private"),
    (4000, "Sewer Sergeant"),
    (10000, "Lieutenant Loo"),
    (25000, "Captain Flush"),
    (60000, "Major Movement"),
    (125000, "Colonel Clog"),
    (250000, "Admiral Bowel"),
    (500000, "Supreme Poobah"),
]

ACHIEVEMENTS = [
    ("first_blood", "First Flush", "Blast your first turd"),
    ("combo_10", "Chain Reaction", "Reach a 10x combo"),
    ("combo_25", "Turdinator", "Reach a 25x combo"),
    ("combo_50", "Legendary Loo", "Reach a 50x combo"),
    ("golden", "Golden Touch", "Blast a golden turd"),
    ("constipated", "Constipation", "Splat an alien before it poops"),
    ("alien_25", "Pest Control", "Splat 25 aliens in one run"),
    ("boss", "Regicide", "Defeat an alien boss"),
    ("wave_5", "Deep Space Janitor", "Reach wave 5"),
    ("wave_10", "Sewer Legend", "Reach wave 10"),
    ("spotless", "Spotless", "Clear wave 3+ without losing a life"),
    ("sharpshooter", "Sharpshooter", "Clear a wave with 80%+ accuracy"),
    ("close_call", "Close Call", "Clear a wave with 1 life left"),
    ("nuke", "Nuclear Option", "Detonate a nuke"),
    ("hoarder", "Power Hungry", "Grab 10 power-ups in one run"),
    ("score_10k", "Five Figures", "Score 10,000 in one run"),
    ("score_50k", "Turd Tycoon", "Score 50,000 in one run"),
    ("lifetime_1000", "Mass Extinction", "Blast 1,000 things (lifetime)"),
    ("daily", "Daily Grind", "Play a Daily Challenge"),
    ("streak_3", "Regular", "Play the Daily 3 days in a row"),
    ("top_dog", "Top of the Bowl", "Take #1 on the Classic board"),
]
ACH_BY_ID = {a[0]: a for a in ACHIEVEMENTS}

TURD_KINDS = {
    "normal": dict(points=10, hp=1, speed=1.0, zigzag=0),
    "stinky": dict(points=25, hp=1, speed=1.6, zigzag=40),
    "armored": dict(points=40, hp=3, speed=0.7, zigzag=0),
    "golden": dict(points=150, hp=1, speed=1.3, zigzag=60),
    "mega": dict(points=300, hp=8, speed=0.55, zigzag=0),
}

# kind -> (color, display name, duration in frames, drop weight)
POWERUPS = {
    "triple": (ORANGE, "SPREAD", 600, 25),
    "rapid": (YELLOW, "RAPID FIRE", 600, 25),
    "shield": (CYAN, "SHIELD", 480, 18),
    "slowmo": (PURPLE, "SLOW-MO", 420, 15),
    "nuke": (RED, "NUKE!", 0, 10),
    "life": (PINK, "EXTRA LIFE", 0, 7),
}

COMBO_SHOUTS = {
    5: "DOUBLE DOO!", 10: "TRIPLE TURD!", 15: "ULTRA FLUSH!", 20: "MEGA DUMP!",
    25: "TURDINATOR!", 30: "POOPOCALYPSE!", 40: "GODLIKE PLUMBER!", 50: "LEGENDARY LOO!",
}
ESCAPE_MSGS = [
    "SPLASHDOWN!", "Code brown!", "Plop.", "Planet: dunked.", "Somebody call a plumber!",
    "A village has been bonked.", "The ocean is ruined. Again.", "Grandma saw that one.",
]
WAVE_SUBS = [
    "They had the space burrito", "Hold your nose", "Incoming stink",
    "The sky is falling (it's poop)", "Clench and shoot", "Bring a mop",
    "Their colons are fully loaded", "This is not a drill. It's worse.",
]
BOSS_NAMES = ["QUEEN BLORPA", "LORD STINKULON", "THE COLON-EL", "EMPEROR GUTZ", "BARON VON BOWEL"]
TAGLINES = [
    "now with 40% more brown", "rated E for Ewww", "no plumbers were harmed",
    "the galaxy is clogged", "they will not stop eating", "hold click. pray.",
]

SHIP_LINES = {
    "hit": ["SON OF A BISCUIT!", "FUDGE NUGGETS!", "WHY IS IT WARM?!", "MY BEAUTIFUL PAINT JOB!",
            "IT'S IN THE VENTS!", "I CAN TASTE IT", "HOLY GUACAMOLE!", "OH FIDDLESTICKS!",
            "I'M NOT PAID ENOUGH FOR THIS", "THAT'S GOING ON MY RECORD", "MOTHER OF PEARL!"],
    "low": ["TELL MY TOASTER I LOVE IT", "I DON'T WANT TO GO OUT LIKE THIS",
            "ONE MORE AND I'M MOVING TO MARS", "I SEE A LIGHT... IT'S BROWN"],
    "dead": ["WORTH IT.", "I REGRET NOTHING", "AVENGE MEEEE", "FLUSH ME INTO THE SUN"],
    "alien": ["BACK TO YOUR SEWER PLANET!", "SIT ON THAT, BLORP!", "AND STAY OUT!",
              "EAT FIBER, LOSER!", "THAT'S FOR GRANDMA!", "BYE BYE, BUTT GOBLIN!",
              "TOUCH GRASS. OH WAIT."],
    "combo": ["I AM THE PLUNGER OF JUSTICE", "UNCLOG THE GALAXY!", "WHO'S A GOOD SPACESHIP? ME!",
              "THIS IS MY PURPOSE NOW", "I'M BUILT DIFFERENT", "SOMEBODY STOP ME. PLEASE DON'T.",
              "I HAVE TRANSCENDED"],
    "power": ["OOH, SHINY", "YES. YES. YES.", "I FEEL ALIVE", "GIMME GIMME GIMME", "UNLIMITED POWAAAH"],
    "nuke": ["EVERYBODY CLENCH!", "TASTE THE RAINBOW... OF DOOM", "FLUSH ALL THE THINGS!"],
    "wave": ["HERE COMES THE BROWN WAVE", "NOSE PLUGS: ENGAGED", "I'VE SEEN THINGS... BROWN THINGS",
             "WHO KEEPS FEEDING THEM?!", "SPACE WAS SUPPOSED TO BE CLEAN", "OK. OK. I'M CALM."],
    "boss": ["OH NO. IT'S WEARING A CROWN.", "THAT'S THE BIGGEST BUTT I'VE EVER SEEN",
             "MOMMY?", "I'M GONNA NEED A BIGGER PLUNGER"],
    "boss_kill": ["THE QUEEN IS DEAD. LONG LIVE ME.", "ROYALLY FLUSHED!", "WHO'S THE KING NOW?!"],
    "idle": ["SPACE SMELLS WEIRD TODAY", "I SHOULD'VE BEEN A SUBMARINE", "IS THIS MY LIFE NOW",
             "I HAVE NOT BLINKED IN 3 HOURS", "BRB, HOSING OFF"],
    "overtake": ["SEE YA, %s!", "EAT MY EXHAUST, %s!", "%s? MORE LIKE %s-WHO?", "LATER, %s!"],
    "top": ["#1, BABY! BOW BEFORE THE BOWL!", "TOP OF THE BOWL!"],
}
ALIEN_TAUNTS = [
    "SPECIAL DELIVERY", "BOMBS AWAY", "BLORP", "I HAD THE SPACE BURRITO", "THIS ONE'S A BIG ONE",
    "EAT IT, EARTHLING", "SORRY NOT SORRY", "HOLD MY TENTACLE", "IT'S COMING OUT",
    "OOOOH YEAHHH", "FOR THE HIVE!", "GRUNT", "*ALIEN NOISES*",
]

CPU_RIVALS = [
    ("PLUNGER PETE", 45000), ("CAPTAIN CRAPPER", 28000), ("DOODOO DAN", 17000), ("LADY LOO", 11000),
    ("SIR FLUSHALOT", 7000), ("BIDET BETTY", 4200), ("STINKY STEVE", 2500), ("WIPEOUT WENDY", 1400),
    ("NUMBER TWO", 700), ("ROOKIE ROLL", 250),
]
CPU_NAMES = [n for n, _ in CPU_RIVALS] + ["GASSY GARY", "SQUATTY POTTY", "MAJOR LEAK", "TP TERRY",
                                          "COUNT FLUSHULA", "BOWL BUSTER"]

DAILY_MODS = [
    ("TURBO TURDS", "Everything falls 35% faster. Score x1.25", dict(speed=1.35, score=1.25)),
    ("GOLD RUSH", "Golden turds everywhere", dict(golden=6.0)),
    ("GLASS CANNON", "One life. Score x2", dict(lives=1, score=2.0)),
    ("IRON BOWELS", "Armored turds galore. Score x1.25", dict(armored=3.0, score=1.25)),
    ("COLD TURKEY", "No power-ups. Score x1.5", dict(powerups=False, score=1.5)),
    ("BURRITO NIGHT", "Aliens poop twice as fast. Score x1.5", dict(poop=2.0, score=1.5)),
    ("STINK STORM", "Stinky zig-zaggers rule the skies", dict(stinky=3.0)),
]
MAX_LIVES = 5
BOARD_SIZE = 10
COMBO_WINDOW = 150


def today_str():
    return datetime.date.today().isoformat()


def yesterday_str():
    return (datetime.date.today() - datetime.timedelta(days=1)).isoformat()


def daily_mod(date):
    return DAILY_MODS[zlib.crc32(date.encode()) % len(DAILY_MODS)]


def cpu_daily_board(date):
    rng = random.Random("cpu-" + date)
    mult = daily_mod(date)[2].get("score", 1.0)
    names = rng.sample(CPU_NAMES, 5)
    board = [{"name": n, "score": int(round(rng.randint(600, 14000) * mult, -1)), "wave": 0,
              "date": date, "cpu": True} for n in names]
    board.sort(key=lambda e: -e["score"])
    return board


# --------------------------------------------------------------------------
# Save data
# --------------------------------------------------------------------------
DEFAULT_SAVE = {
    "high_score": 0, "xp": 0, "total_kills": 0, "best_combo": 0, "best_wave": 0,
    "games_played": 0, "achievements": [], "last_name": "",
    "boards": {"classic": []}, "daily": {"date": "", "entries": []},
    "daily_last": "", "daily_streak": 0,
}


def load_save():
    data = json.loads(json.dumps(DEFAULT_SAVE))
    try:
        with open(SAVE_PATH) as f:
            stored = json.load(f)
        for k in DEFAULT_SAVE:
            if k in stored:
                data[k] = stored[k]
    except (OSError, ValueError):
        pass
    if not data["boards"].get("classic"):
        board = [{"name": n, "score": s, "wave": 0, "date": "", "cpu": True} for n, s in CPU_RIVALS]
        if data["high_score"] > 0:
            board.append({"name": "PLAYER 1", "score": data["high_score"], "wave": data["best_wave"],
                          "date": "", "cpu": False})
        board.sort(key=lambda e: -e["score"])
        data["boards"]["classic"] = board[:BOARD_SIZE]
    return data


def write_save(data):
    try:
        with open(SAVE_PATH, "w") as f:
            json.dump(data, f, indent=2)
    except OSError:
        pass


def rank_info(xp):
    idx = 0
    for i, (need, _) in enumerate(RANKS):
        if xp >= need:
            idx = i
    cur_need, title = RANKS[idx]
    if idx + 1 < len(RANKS):
        nxt_need, nxt_title = RANKS[idx + 1]
        return idx, title, (xp - cur_need) / float(nxt_need - cur_need), nxt_title, nxt_need
    return idx, title, 1.0, None, None


def fmt(n):
    return "{:,}".format(int(n))


# --------------------------------------------------------------------------
# Entities
# --------------------------------------------------------------------------
class Bullet(object):
    def __init__(self, img, x, y, vx=0.0, vy=-15.0):
        self.img = img
        self.x, self.y, self.vx, self.vy = float(x), float(y), vx, vy
        self.rect = pygame.Rect(0, 0, 6, 18)
        self.rect.center = (int(x), int(y))
        self.dead = False

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (int(self.x), int(self.y))
        if self.rect.bottom < 0 or self.x < -20 or self.x > W + 20:
            self.dead = True

    def draw(self, surf):
        surf.blit(self.img, self.img.get_rect(center=self.rect.center), special_flags=pygame.BLEND_RGB_ADD)


class Turd(object):
    is_alien = False
    is_boss = False

    def __init__(self, kind, frames, flash_frames, x, y, speed):
        spec = TURD_KINDS[kind]
        self.kind = kind
        self.frames, self.flash_frames = frames, flash_frames
        mid = frames[len(frames) // 2]
        self.rect = mid.get_rect(topleft=(int(x), int(y)))
        self.x, self.y, self.base_x = float(x), float(y), float(x)
        self.speed = speed * spec["speed"]
        self.hp = self.max_hp = spec["hp"]
        self.points = spec["points"]
        self.zigzag = spec["zigzag"]
        self.phase = random.uniform(0, math.tau)
        self.flash = 0
        self.dead = False

    def hitbox(self):
        return self.rect

    def update(self, slow):
        self.y += self.speed * slow
        self.phase += 0.05 * slow
        if self.zigzag:
            self.x = max(0, min(W - self.rect.width, self.base_x + math.sin(self.phase) * self.zigzag))
        self.rect.topleft = (int(self.x), int(self.y))
        if self.flash:
            self.flash -= 1

    def draw(self, surf, t):
        n = len(self.frames)
        i = int((math.sin(self.phase * 1.3) * 0.5 + 0.5) * (n - 1) + 0.5)
        img = (self.flash_frames if self.flash else self.frames)[i]
        surf.blit(img, img.get_rect(center=self.rect.center))
        if self.max_hp > 1:
            w = min(self.rect.width, 6 * self.max_hp)
            bar = pygame.Rect(0, 0, w, 4)
            bar.midbottom = (self.rect.centerx, self.rect.top - 2)
            pygame.draw.rect(surf, (40, 40, 60), bar)
            pygame.draw.rect(surf, CYAN, (bar.x, bar.y, int(w * self.hp / float(self.max_hp)), 4))


class Alien(object):
    """An ugly alien that flies around the top of the screen pooping turds."""
    is_alien = True
    is_boss = False

    def __init__(self, frames, direction, y, speed, ammo, hp, points):
        self.normal, self.strain_img, self.flash_img = frames
        w = self.normal.get_width()
        self.x = -w if direction > 0 else W
        self.y = self.base_y = float(y)
        self.vx = speed * direction
        self.rect = self.normal.get_rect(topleft=(int(self.x), int(self.y)))
        self.ammo = self.start_ammo = ammo
        self.hp = self.max_hp = hp
        self.points = points
        self.kind = "alien"
        self.entered = False
        self.leaving = False
        self.poop_cd = 60.0
        self.strain = 0
        self.flash = 0
        self.phase = random.uniform(0, math.tau)
        self.dead = False

    def hitbox(self):
        return self.rect.inflate(-self.rect.width * 0.2, -self.rect.height * 0.3)

    def update(self, slow):
        self.phase += 0.06 * slow
        shake = random.uniform(-2, 2) if self.strain else 0
        self.x += self.vx * slow
        if self.leaving:
            self.base_y -= 2.5 * slow
        w = self.rect.width
        if self.entered:
            if (self.x < 0 and self.vx < 0) or (self.x > W - w and self.vx > 0):
                self.vx = -self.vx
        elif 0 <= self.x <= W - w:
            self.entered = True
        self.rect.topleft = (int(self.x + shake), int(self.base_y + math.sin(self.phase) * 6))
        if self.leaving and self.rect.bottom < -10:
            self.dead = True
        if self.flash:
            self.flash -= 1

    def draw(self, surf, t):
        if self.flash:
            img = self.flash_img
        elif self.strain:
            img = self.strain_img
            squash = 1.0 - 0.08 * abs(math.sin(self.strain * 0.4))
            img = pygame.transform.scale(img, (int(img.get_width() * (2 - squash)),
                                               int(img.get_height() * squash)))
        else:
            img = self.normal
        surf.blit(img, img.get_rect(midbottom=self.rect.midbottom))
        if self.hp < self.max_hp and not self.is_boss:
            bar = pygame.Rect(0, 0, 44, 5)
            bar.midbottom = (self.rect.centerx, self.rect.top + 4)
            pygame.draw.rect(surf, (40, 40, 60), bar)
            pygame.draw.rect(surf, GREEN, (bar.x, bar.y, int(44 * self.hp / float(self.max_hp)), 5))


class BossAlien(Alien):
    is_boss = True

    def __init__(self, frames, wave_no, name):
        super(BossAlien, self).__init__(frames, 1, -200, 0, 10 ** 9, 40 + 15 * (wave_no // 5),
                                        2500 * (wave_no // 5))
        self.kind = "boss"
        self.name = name
        self.x = W / 2.0 - self.normal.get_width() / 2.0
        self.entered = True

    def update(self, slow):
        if self.base_y < 20:
            self.base_y += 1.2 * slow
        else:
            self.phase += 0.016 * slow
        span = (W - self.rect.width) / 2.0 + 30
        self.x = W / 2.0 - self.rect.width / 2.0 + math.sin(self.phase) * span
        shake = random.uniform(-3, 3) if self.strain else 0
        self.rect.topleft = (int(self.x + shake), int(self.base_y))
        if self.flash:
            self.flash -= 1


class PowerUp(object):
    def __init__(self, kind, img, x, y):
        self.kind, self.img = kind, img
        self.x, self.y = float(x), float(y)
        self.rect = img.get_rect(center=(int(x), int(y)))
        self.t = 0
        self.dead = False

    def update(self):
        self.t += 1
        self.y += 2.0
        self.rect.center = (int(self.x + math.sin(self.t * 0.1) * 6), int(self.y))
        if self.rect.top > H:
            self.dead = True

    def draw(self, surf, glow):
        surf.blit(glow, glow.get_rect(center=self.rect.center), special_flags=pygame.BLEND_RGB_ADD)
        scale = 1.0 + 0.08 * math.sin(self.t * 0.25)
        img = pygame.transform.rotozoom(self.img, math.sin(self.t * 0.08) * 12, scale)
        surf.blit(img, img.get_rect(center=self.rect.center))


class Particle(object):
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "size", "grav")

    def __init__(self, x, y, color, speed=5.0, life=40, size=4, grav=0.15):
        ang = random.uniform(0, math.tau)
        spd = random.uniform(0.3, 1.0) * speed
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(ang) * spd, math.sin(ang) * spd
        self.life = self.max_life = random.randint(max(1, life // 2), life)
        self.color, self.size, self.grav = color, size, grav

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.grav
        self.vx *= 0.98
        self.life -= 1

    def draw(self, surf):
        s = max(1, int(self.size * self.life / self.max_life + 0.5))
        surf.fill(self.color, (int(self.x), int(self.y), s, s))


class Floater(object):
    def __init__(self, text, x, y, color, font, life=50, vy=-1.2):
        self.img = font.render(text, True, color)
        self.shadow = font.render(text, True, BLACK)
        self.x, self.y, self.vy = x, y, vy
        self.life = self.max_life = life

    def update(self):
        self.y += self.vy
        self.vy *= 0.97
        self.life -= 1

    def draw(self, surf):
        alpha = max(0, min(255, int(255 * self.life / (self.max_life * 0.4))))
        rect = self.img.get_rect(center=(int(self.x), int(self.y)))
        self.shadow.set_alpha(alpha)
        self.img.set_alpha(alpha)
        surf.blit(self.shadow, rect.move(2, 2))
        surf.blit(self.img, rect)


class Bubble(object):
    """Comic speech bubble that follows something with a .rect."""

    def __init__(self, text, target, font, below, life=120, fill=WHITE, ink=BLACK):
        self.img = font.render(text, True, ink)
        self.target, self.below, self.fill = target, below, fill
        self.life = self.max_life = life

    def update(self):
        self.life -= 1

    def draw(self, surf):
        r = self.target.rect
        box = self.img.get_rect().inflate(16, 10)
        if self.below:
            box.midtop = (r.centerx, r.bottom + 4)
        else:
            box.midbottom = (r.centerx, r.top - 10)
        box.clamp_ip(surf.get_rect().inflate(-6, -6))
        pop = min(1.0, (self.max_life - self.life) / 6.0)
        if pop < 1.0:
            box = box.inflate(-int(box.width * (1 - pop)), -int(box.height * (1 - pop)))
        tx = max(box.left + 10, min(box.right - 10, r.centerx))
        if self.below:
            tip = (r.centerx, r.bottom - 6)
            base = box.top + 2
        else:
            tip = (r.centerx, r.top - 2)
            base = box.bottom - 2
        tail = [(tx - 6, base), (tx + 6, base), tip]
        pygame.draw.polygon(surf, BLACK, tail)
        pygame.draw.rect(surf, BLACK, box.inflate(4, 4), border_radius=9)
        pygame.draw.rect(surf, self.fill, box, border_radius=8)
        inner = [(tx - 4, base), (tx + 4, base), (tip[0], tip[1] + (3 if self.below else -3))]
        pygame.draw.polygon(surf, self.fill, inner)
        if pop >= 1.0:
            surf.blit(self.img, self.img.get_rect(center=box.center))


class Anchor(object):
    dead = False

    def __init__(self, rect):
        self.rect = rect


# --------------------------------------------------------------------------
# Game
# --------------------------------------------------------------------------
class Game(object):
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("Space Turds")
        self.clock = pygame.time.Clock()
        self.world = pygame.Surface((W, H))
        self.save = load_save()
        self.refresh_daily()
        self.muted = False
        self.t = 0
        self.state = "menu"
        self.board_tab = "classic"
        self.toasts = []
        self.particles = []
        self.stars = [[random.uniform(0, W), random.uniform(0, H), random.choice((0.5, 1, 2)),
                       random.randint(80, 255)] for _ in range(110)]
        self.menu_aliens = []
        self.tagline = random.choice(TAGLINES)
        self.running = True
        self._load_assets()
        self._start_music()

    # ---------------- assets ----------------
    def _load_assets(self):
        def font(size, bold=True):
            return pygame.font.SysFont("comicsansms,chalkboardse,arialrounded,arial", size, bold=bold)

        self.f_huge = font(64)
        self.f_big = font(40)
        self.f_med = font(26)
        self.f_small = font(19)
        self.f_tiny = font(15, bold=False)
        self.f_bubble = font(13)

        self.bg = sprites.make_background(W, H)
        self.ship_img = pygame.image.load(asset("playerShip1_orange.png")).convert_alpha()
        angles = [-9, -6, -3, 0, 3, 6, 9]
        self.turd_frames, self.turd_flash = {}, {}
        for kind in TURD_KINDS:
            base = sprites.make_turd(kind).convert_alpha()
            self.turd_frames[kind] = sprites.rotations(base, angles)
            self.turd_flash[kind] = sprites.rotations(sprites.flash_of(base), angles)
        self.alien_frames = []
        for v in range(4):
            n = sprites.make_alien(v, 74).convert_alpha()
            s = sprites.make_alien(v, 74, strain=True).convert_alpha()
            self.alien_frames.append((n, s, sprites.flash_of(n)))
        self.boss_frames = []
        for v in range(4):
            n = sprites.make_alien(v + 4, 190, crown=True).convert_alpha()
            s = sprites.make_alien(v + 4, 190, strain=True, crown=True).convert_alpha()
            self.boss_frames.append((n, s, sprites.flash_of(n)))
        self.menu_alien_img = sprites.make_alien(1, 60).convert_alpha()
        self.pu_imgs = {k: sprites.make_powerup(k, v[0]).convert_alpha() for k, v in POWERUPS.items()}
        self.pu_glow = {k: sprites.make_glow(34, v[0]) for k, v in POWERUPS.items()}
        self.bullet_img = sprites.make_bullet()
        self.bullet_img_alt = sprites.make_bullet((255, 170, 40), (255, 255, 220))
        self.kill_glow = sprites.make_glow(46, (255, 160, 60))
        self.goo_glow = sprites.make_glow(56, (140, 255, 80))
        self.big_glow = sprites.make_glow(150, (255, 200, 120))
        self.heart = sprites.make_heart(26, (255, 60, 70)).convert_alpha()
        self.heart_off = sprites.make_heart(26, (55, 40, 60), (20, 10, 20)).convert_alpha()

        self.sfx = {}
        if pygame.mixer.get_init():
            for name, fname, vol in (("shoot", "pew.ogg", 0.22), ("kill", "die.wav", 0.5),
                                     ("bonus", "shoot.wav", 0.6)):
                try:
                    self.sfx[name] = pygame.mixer.Sound(asset(fname))
                    self.sfx[name].set_volume(vol)
                except pygame.error:
                    pass

    def _start_music(self):
        if not pygame.mixer.get_init():
            return
        try:
            pygame.mixer.music.load(asset("background.wav"))
            pygame.mixer.music.set_volume(0.35)
            pygame.mixer.music.play(-1)
        except pygame.error:
            pass

    def play(self, name):
        if not self.muted and name in self.sfx:
            self.sfx[name].play()

    def toggle_mute(self):
        self.muted = not self.muted
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(0 if self.muted else 0.35)

    # ---------------- helpers ----------------
    def text(self, surf, msg, font, color, pos, anchor="center", shadow=True):
        img = font.render(msg, True, color)
        rect = img.get_rect(**{anchor: pos})
        if shadow:
            surf.blit(font.render(msg, True, BLACK), rect.move(2, 3))
        surf.blit(img, rect)
        return rect

    def burst(self, x, y, colors, n=18, speed=5.0, life=40, size=4, grav=0.15):
        for _ in range(n):
            self.particles.append(Particle(x, y, random.choice(colors), speed, life, size, grav))

    def floater(self, msg, x, y, color, font=None, life=50, vy=-1.2):
        self.floaters.append(Floater(msg, x, y, color, font or self.f_small, life, vy))

    def toast(self, title, body, color):
        self.toasts.append({"title": title, "body": body, "color": color, "t": 0})

    def unlock(self, ach_id):
        if ach_id in self.save["achievements"]:
            return
        self.save["achievements"].append(ach_id)
        write_save(self.save)
        _, name, desc = ACH_BY_ID[ach_id]
        if hasattr(self, "run_new_achievements"):
            self.run_new_achievements.append(ach_id)
        self.toast("ACHIEVEMENT UNLOCKED", name + " - " + desc, GOLD)
        self.play("bonus")

    def say(self, key, force=False, chance=1.0, name=None):
        """The ship talks. It is not well."""
        if self.dying and key != "dead":
            return
        if not force and (self.say_cd > 0 or random.random() > chance):
            return
        line = random.choice(SHIP_LINES[key])
        if name:
            line = line.replace("%s", name)
        self.bubbles = [b for b in self.bubbles if b.target is not self.ship_anchor]
        self.bubbles.append(Bubble(line, self.ship_anchor, self.f_bubble, below=False, life=130))
        self.say_cd = 220

    def alien_say(self, alien, line=None):
        if any(b.target is alien for b in self.bubbles):
            return
        self.bubbles.append(Bubble(line or random.choice(ALIEN_TAUNTS), alien, self.f_bubble, below=True,
                                   life=100, fill=(210, 255, 170), ink=(30, 50, 10)))

    # ---------------- leaderboards ----------------
    def refresh_daily(self):
        today = today_str()
        if self.save["daily"].get("date") != today:
            self.save["daily"] = {"date": today, "entries": cpu_daily_board(today)}

    def board(self, mode):
        if mode == "daily":
            return self.save["daily"]["entries"]
        return self.save["boards"]["classic"]

    def next_rival(self, score):
        above = [e for e in self.board(self.mode) if e["score"] >= score]
        return min(above, key=lambda e: e["score"]) if above else None

    def board_position(self, score):
        return 1 + sum(1 for e in self.board(self.mode) if e["score"] >= score)

    def qualifies(self, score):
        b = self.board(self.mode)
        return score > 0 and (len(b) < BOARD_SIZE or score > min(e["score"] for e in b))

    # ---------------- run lifecycle ----------------
    def new_run(self, mode="classic"):
        self.mode = mode
        if mode == "daily":
            self.refresh_daily()
            date = self.save["daily"]["date"]
            self.mod_name, self.mod_desc, self.mod = daily_mod(date)
            self.seed = "daily-" + date
        else:
            self.mod_name, self.mod_desc, self.mod = None, None, {}
            self.seed = "classic-%d" % random.getrandbits(32)
        self.loot = random.Random(self.seed + "-loot")
        self.score_mult = self.mod.get("score", 1.0)
        self.max_lives = 1 if self.mod.get("lives") == 1 else MAX_LIVES
        self.lives = self.mod.get("lives", 3)
        self.state = "play"
        self.score = self.display_score = 0
        self.kills = self.alien_kills = self.shots = self.hits = 0
        self.combo = self.combo_timer = self.best_combo = 0
        self.turds, self.aliens, self.bullets, self.powerups = [], [], [], []
        self.particles, self.floaters, self.bubbles, self.glows = [], [], [], []
        self.power = {}
        self.fire_cd = 0
        self.shake = 0.0
        self.red_flash = self.white_flash = 0
        self.banner = None
        self.boss = None
        self.boss_count = 0
        self.dying = 0
        self.intermission = 0
        self.say_cd = 0
        self.wave_active = False
        self.powerups_collected = 0
        self.run_new_achievements = []
        self.placement = None
        self.placed_entry = None
        self.copied_t = 0
        self.xp_start = self.save["xp"]
        self.last_rank_idx = rank_info(self.xp_start)[0]
        self.rival = self.next_rival(0)
        self.player_x = self.target_x = W / 2.0
        self.ship_rect = self.ship_img.get_rect(midbottom=(W // 2, H - 20))
        self.ship_anchor = Anchor(self.ship_rect)
        self.start_wave(1)

    def start_wave(self, n):
        self.wave = n
        self.wave_active = True
        self.wave_lost_life = False
        self.wave_shots = self.wave_hits = 0
        # Re-seeded per wave so every Daily player faces the same aliens each wave.
        self.rng = random.Random("%s-w%d" % (self.seed, n))
        self.boss_wave = (n % 5 == 0)
        self.base_speed = min(4.2, 1.0 + 0.12 * n) * self.mod.get("speed", 1.0)
        self.poop_interval = max(28.0, 115.0 - 7 * n) / self.mod.get("poop", 1.0)
        self.alien_hp = 2 + n // 3
        self.alien_speed = 1.1 + 0.08 * n
        self.alien_ammo = 3 + n // 3
        self.spawn_timer = 80
        if self.boss_wave:
            self.aliens_to_spawn = 0
            self.max_onscreen = 0
            name = BOSS_NAMES[self.boss_count % len(BOSS_NAMES)]
            self.boss_count += 1
            self.boss = BossAlien(self.boss_frames[self.rng.randrange(4)], n, name)
            self.aliens.append(self.boss)
            self.set_banner("WAVE %d" % n, "!! %s APPROACHES !!" % name, RED)
            self.say("boss", force=True)
        else:
            self.aliens_to_spawn = 2 + n
            self.max_onscreen = min(5, 1 + (n + 1) // 2)
            self.set_banner("WAVE %d" % n, random.choice(WAVE_SUBS), YELLOW)
            self.say("wave", chance=0.6)
        if n >= 5:
            self.unlock("wave_5")
        if n >= 10:
            self.unlock("wave_10")

    def set_banner(self, title, sub, color, time=150):
        self.banner = {"title": title, "sub": sub, "color": color, "t": 0, "time": time}

    def pick_kind(self, boss=False):
        n = self.wave
        m = self.mod
        weights = {
            "normal": 100,
            "stinky": max(0, min(60, 8 * (n - 1))) * m.get("stinky", 1.0) + (20 if m.get("stinky") else 0),
            "armored": max(0, min(45, 7 * (n - 2))) * m.get("armored", 1.0) + (15 if m.get("armored") else 0),
            "golden": 4 * m.get("golden", 1.0),
            "mega": 12 if boss else 0,
        }
        r = self.rng.uniform(0, sum(weights.values()))
        for kind, w in weights.items():
            r -= w
            if r <= 0:
                return kind
        return "normal"

    def spawn_turd(self, kind, cx, top):
        frames = self.turd_frames[kind]
        w = frames[3].get_width()
        x = max(0, min(W - w, cx - w / 2.0))
        turd = Turd(kind, frames, self.turd_flash[kind], x, top, self.base_speed * self.rng.uniform(0.85, 1.15))
        self.turds.append(turd)
        return turd

    def spawn_alien(self):
        frames = self.alien_frames[self.rng.randrange(4)]
        a = Alien(frames, self.rng.choice((-1, 1)), self.rng.uniform(48, 150),
                  self.alien_speed * self.rng.uniform(0.8, 1.25),
                  max(1, self.alien_ammo + self.rng.randint(-1, 1)), self.alien_hp, 100 + 20 * self.wave)
        a.poop_cd = self.rng.uniform(30, self.poop_interval)
        self.aliens.append(a)

    def alien_poop(self, a):
        kind = self.pick_kind(a.is_boss)
        img_h = self.turd_frames[kind][3].get_height()
        t = self.spawn_turd(kind, a.rect.centerx, a.rect.bottom - img_h * 0.7)
        if a.is_boss:
            t.speed *= 0.6
        self.burst(a.rect.centerx, a.rect.bottom - 8, [BROWN, (90, 55, 20), (160, 110, 60)],
                   n=8, speed=2.5, life=20, size=4)
        a.ammo -= 1
        k = 0.45 if a.is_boss else 1.0
        a.poop_cd = self.poop_interval * k * self.rng.uniform(0.7, 1.3)
        if a.ammo <= 0 and not a.is_boss:
            a.leaving = True
            self.alien_say(a, random.choice(["THAT'S ALL I GOT", "FEEL BETTER NOW", "BYEEE", "*WIPES*"]))
        elif random.random() < 0.18:
            self.alien_say(a)

    def end_run(self):
        s = self.save
        s["games_played"] += 1
        s["xp"] += self.score
        s["best_combo"] = max(s["best_combo"], self.best_combo)
        s["best_wave"] = max(s["best_wave"], self.wave)
        self.new_high = False
        if self.mode == "classic":
            self.new_high = self.score > s["high_score"]
            if self.new_high:
                s["high_score"] = self.score
        else:
            today = today_str()
            if s["daily_last"] != today:
                s["daily_streak"] = s["daily_streak"] + 1 if s["daily_last"] == yesterday_str() else 1
                s["daily_last"] = today
            self.unlock("daily")
            if s["daily_streak"] >= 3:
                self.unlock("streak_3")
            mine = [e["score"] for e in self.board("daily") if not e.get("cpu")]
            self.new_high = self.score > (max(mine) if mine else 0)
        write_save(s)
        self.go = {"t": 0, "xp_before": self.xp_start, "xp_after": s["xp"],
                   "accuracy": (100.0 * self.hits / self.shots) if self.shots else 0.0}
        self.particles = []
        if self.qualifies(self.score):
            self.state = "name"
            self.name_buf = s.get("last_name", "")
            self.name_t = 0
            self.pending_pos = self.board_position(self.score)
        else:
            self.state = "gameover"
        if self.new_high:
            self.play("bonus")

    def submit_name(self):
        name = self.name_buf.strip().upper() or "ANON"
        self.save["last_name"] = name
        entry = {"name": name, "score": self.score, "wave": self.wave, "date": today_str(), "cpu": False}
        b = self.board(self.mode)
        b.append(entry)
        b.sort(key=lambda e: -e["score"])
        del b[BOARD_SIZE:]
        self.placed_entry = entry
        self.placement = b.index(entry) + 1
        if self.mode == "classic" and self.placement == 1:
            self.unlock("top_dog")
        write_save(self.save)
        self.go["t"] = 0
        self.state = "gameover"

    def brag_text(self):
        if self.mode == "classic":
            mode = "CLASSIC"
        else:
            mode = "DAILY %s [%s]" % (self.save["daily"]["date"], self.mod_name)
        name = self.save.get("last_name") or "I"
        place = (" - #%d on the board" % self.placement) if self.placement else ""
        return ("SPACE TURDS %s: %s scored %s (wave %d, %dx combo, %d aliens splatted)%s. Beat that, nerd."
                % (mode, name, fmt(self.score), self.wave, self.best_combo, self.alien_kills, place))

    def copy_brag(self):
        msg = self.brag_text()
        print(msg)
        for cmd in (["pbcopy"], ["xclip", "-selection", "clipboard"], ["clip"]):
            try:
                subprocess.run(cmd, input=msg.encode("utf-8"), check=True, timeout=2)
                self.copy_msg = "Copied! Paste it in the group chat."
                break
            except (OSError, subprocess.SubprocessError):
                continue
        else:
            self.copy_msg = "Printed to terminal (no clipboard tool found)"
        self.copied_t = 150

    # ---------------- combat ----------------
    def multiplier(self):
        return min(8, 1 + self.combo // 5)

    def add_score(self, pts):
        self.score += pts
        if self.score >= 10000:
            self.unlock("score_10k")
        if self.score >= 50000:
            self.unlock("score_50k")
        idx, title = rank_info(self.xp_start + self.score)[:2]
        if idx > self.last_rank_idx:
            self.last_rank_idx = idx
            self.toast("RANK UP!", "You are now " + title, GREEN)
            self.play("bonus")
        passed = None
        while self.rival is not None and self.score > self.rival["score"]:
            passed = self.rival
            self.rival = self.next_rival(self.score)
        if passed is not None:
            pos = self.board_position(self.score)
            if pos == 1:
                self.toast("#1 ON THE BOARD", "You just passed %s. Nobody's left." % passed["name"], GOLD)
                self.say("top", force=True)
            else:
                self.toast("OVERTOOK %s!" % passed["name"], "You're now #%d" % pos, CYAN)
                self.say("overtake", force=True, name=passed["name"])

    def fire(self):
        self.fire_cd = 4 if "rapid" in self.power else 9
        r = self.ship_rect
        new = [Bullet(self.bullet_img, r.left + 12, r.top + 22), Bullet(self.bullet_img, r.right - 12, r.top + 22)]
        if "triple" in self.power:
            new += [Bullet(self.bullet_img_alt, r.centerx, r.top, vx) for vx in (-4.0, 0.0, 4.0)]
        self.bullets.extend(new)
        self.shots += len(new)
        self.wave_shots += len(new)
        self.play("shoot")

    def hit(self, obj):
        obj.hp -= 1
        obj.flash = 4
        self.hits += 1
        self.wave_hits += 1
        hb = obj.hitbox()
        colors = GOO if obj.is_alien else [YELLOW, ORANGE, WHITE]
        self.burst(hb.centerx, hb.bottom - 6, colors, n=5, speed=3, life=15, size=3)
        if obj.is_boss and obj.hp in (obj.max_hp * 2 // 3, obj.max_hp // 3):
            self.alien_say(obj, random.choice(["OW MY DIGNITY", "YOU'LL PAY FOR THAT", "I'M TELLING MOM",
                                               "THAT WAS MY GOOD SIDE"]))
        if obj.hp <= 0:
            self.kill(obj)

    def kill(self, obj, scored=True):
        if obj.dead:
            return
        obj.dead = True
        cx, cy = obj.rect.center
        boss = obj.is_boss
        if obj.is_alien:
            palette = GOO + [(230, 230, 200), (200, 60, 60)]
            glow = self.goo_glow
        else:
            palette = {
                "normal": [BROWN, (160, 100, 45), (90, 55, 20)],
                "stinky": [(100, 200, 60), (60, 140, 40), BROWN],
                "armored": [GREY, (200, 200, 220), BROWN],
                "golden": [GOLD, YELLOW, WHITE],
                "mega": [BROWN, RED, ORANGE, YELLOW, GOLD],
            }[obj.kind]
            glow = self.kill_glow
        big = boss or obj.kind == "mega"
        self.burst(cx, cy, palette, n=160 if boss else (60 if big else 24),
                   speed=12 if boss else (8 if big else 5.5), life=90 if boss else 42, size=7 if big else 5)
        self.glows.append([self.big_glow if big else glow, cx, cy, 10 if big else 6])
        self.shake = max(self.shake, 28 if boss else (12 if big else (6 if obj.is_alien else 3)))
        self.play("kill")
        if not scored:
            return

        self.kills += 1
        self.save["total_kills"] += 1
        self.combo += 1
        self.combo_timer = COMBO_WINDOW
        self.best_combo = max(self.best_combo, self.combo)
        mult = self.multiplier()
        pts = int(obj.points * mult * self.score_mult)
        color = MULT_COLORS[mult - 1]
        extra = ""
        if obj.is_alien and not boss:
            self.alien_kills += 1
            if obj.ammo > 0:
                pts += int(50 * obj.ammo * self.score_mult)
                extra = "%d turds prevented" % obj.ammo
            if obj.ammo == obj.start_ammo:
                self.unlock("constipated")
            if self.alien_kills >= 25:
                self.unlock("alien_25")
            self.floater(random.choice(["BLORP!", "SPLAT!", "SQUELCH!", "GLORP!"]), cx, cy - 34, GOO[1], self.f_med)
            self.say("alien", chance=0.3)
        self.add_score(pts)
        self.floater("+" + fmt(pts), cx, cy, color, self.f_med if mult > 2 or obj.is_alien else self.f_small)
        if extra:
            self.floater(extra, cx, cy + 22, GREY, self.f_tiny, life=60)

        shout = COMBO_SHOUTS.get(self.combo)
        if shout is None and self.combo > 50 and self.combo % 10 == 0:
            shout = "UNSTOPPABLE x%d" % self.combo
        if shout:
            self.floater(shout, W / 2, H / 2 - 40, color, self.f_big, life=70, vy=-0.6)
            self.play("bonus")
            if self.combo >= 10:
                self.say("combo", chance=0.7)

        self.unlock("first_blood")
        for need, aid in ((10, "combo_10"), (25, "combo_25"), (50, "combo_50")):
            if self.combo >= need:
                self.unlock(aid)
        if obj.kind == "golden":
            self.unlock("golden")
            self.floater("GOLDEN!", cx, cy - 30, GOLD, self.f_med)
        if self.save["total_kills"] >= 1000:
            self.unlock("lifetime_1000")

        if boss:
            self.boss = None
            self.unlock("boss")
            self.white_flash = 220
            self.set_banner("%s IS FLUSHED" % obj.name, "+" + fmt(pts), GOLD, time=130)
            self.say("boss_kill", force=True)
            for _ in range(3):
                self.drop_powerup(cx + random.uniform(-60, 60), cy)
        elif obj.kind == "golden":
            self.drop_powerup(cx, cy)
        elif self.loot.random() < (0.2 if obj.is_alien else 0.06):
            self.drop_powerup(cx, cy)

    def drop_powerup(self, x, y):
        if self.mod.get("powerups") is False:
            return
        kinds = list(POWERUPS)
        weights = [POWERUPS[k][3] for k in kinds]
        if self.lives >= self.max_lives:
            weights[kinds.index("life")] = 0
        kind = self.loot.choices(kinds, weights)[0]
        self.powerups.append(PowerUp(kind, self.pu_imgs[kind], x, y))

    def collect(self, pu):
        color, name, dur, _ = POWERUPS[pu.kind]
        self.powerups_collected += 1
        if self.powerups_collected >= 10:
            self.unlock("hoarder")
        self.floater(name, pu.rect.centerx, pu.rect.centery - 20, color, self.f_med)
        self.burst(pu.rect.centerx, pu.rect.centery, [color, WHITE], n=20, speed=4, grav=0)
        self.play("bonus")
        if pu.kind == "nuke":
            self.nuke()
        elif pu.kind == "life":
            self.lives = min(self.max_lives, self.lives + 1)
            self.say("power", chance=0.6)
        else:
            self.power[pu.kind] = min(dur * 2, self.power.get(pu.kind, 0) + dur)
            self.say("power", chance=0.4)

    def nuke(self):
        self.unlock("nuke")
        self.say("nuke", force=True)
        self.white_flash = 255
        self.shake = max(self.shake, 24)
        for obj in list(self.turds) + list(self.aliens):
            if obj.is_boss:
                obj.hp -= 15
                obj.flash = 10
                if obj.hp <= 0:
                    self.kill(obj)
            else:
                self.kill(obj)

    def break_combo(self):
        if self.combo >= 5:
            self.floater("COMBO LOST x%d" % self.combo, W / 2, H - 150, GREY, self.f_small)
        self.combo = 0
        self.combo_timer = 0

    def lose_life(self, x):
        if self.dying:
            return
        self.lives -= 1
        self.wave_lost_life = True
        self.shake = max(self.shake, 14)
        self.red_flash = 170
        self.break_combo()
        self.floater(random.choice(ESCAPE_MSGS), min(max(x, 130), W - 130), H - 140, RED, self.f_med, life=70)
        if self.lives <= 0:
            self.lives = 0
            self.dying = 130
            self.wave_active = False
            r = self.ship_rect
            self.burst(r.centerx, r.centery, [ORANGE, YELLOW, RED, WHITE], n=170, speed=10, life=90, size=6)
            self.glows.append([self.big_glow, r.centerx, r.centery, 14])
            self.shake = 30
            self.say("dead", force=True)
        elif self.lives == 1:
            self.say("low", force=True)
        else:
            self.say("hit", force=True)

    def wave_complete(self):
        self.wave_active = False
        bonus = int(250 * self.wave * self.score_mult)
        perfect = not self.wave_lost_life
        sub = "Wave bonus +" + fmt(bonus)
        if perfect:
            bonus += int(500 * self.wave * self.score_mult)
            sub = "PERFECT! No lives lost  +" + fmt(bonus)
            if self.wave >= 3:
                self.unlock("spotless")
        if self.wave_shots >= 20 and self.wave_hits >= 0.8 * self.wave_shots:
            self.unlock("sharpshooter")
            sub += "   Sharp shooting!"
        if self.lives == 1:
            self.unlock("close_call")
        self.add_score(bonus)
        self.set_banner("WAVE %d CLEARED" % self.wave, sub, GREEN, time=140)
        self.play("bonus")
        self.intermission = 150

    # ---------------- update ----------------
    def update_stars(self, speed=1.0):
        for s in self.stars:
            s[1] += s[2] * speed
            if s[1] > H:
                s[0], s[1] = random.uniform(0, W), 0

    def update_play(self):
        self.t += 1
        slow = 0.45 if "slowmo" in self.power else 1.0
        self.update_stars(1.0 + self.wave * 0.08)
        alive = self.dying == 0

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.target_x -= 10
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.target_x += 10
        half = self.ship_rect.width / 2
        self.target_x = max(half, min(W - half, self.target_x))
        self.player_x += (self.target_x - self.player_x) * 0.35
        self.ship_rect.centerx = int(self.player_x)

        if alive:
            self.fire_cd -= 1
            if (pygame.mouse.get_pressed()[0] or keys[pygame.K_SPACE]) and self.fire_cd <= 0:
                self.fire()
            if self.say_cd > 0:
                self.say_cd -= 1
            elif random.random() < 0.0012:
                self.say("idle")

        for k in list(self.power):
            self.power[k] -= 1
            if self.power[k] <= 0:
                del self.power[k]
                if alive:
                    self.floater(POWERUPS[k][1] + " ended", W / 2, H - 160, GREY, self.f_tiny)

        # alien arrivals
        if self.wave_active and alive and self.aliens_to_spawn > 0:
            self.spawn_timer -= 1
            regulars = sum(1 for a in self.aliens if not a.is_boss and not a.leaving)
            if self.spawn_timer <= 0 and regulars < self.max_onscreen:
                self.spawn_alien()
                self.aliens_to_spawn -= 1
                self.spawn_timer = self.rng.randint(40, 100)

        # aliens: move, strain, poop
        for a in self.aliens:
            a.update(slow)
            if a.dead or a.leaving or not a.entered or a.ammo <= 0 or not alive:
                continue
            if a.is_boss and a.base_y < 20:
                continue
            if a.strain > 0:
                a.strain -= 1
                if a.strain == 0:
                    self.alien_poop(a)
            else:
                a.poop_cd -= slow
                if a.poop_cd <= 0:
                    a.strain = 34 if a.is_boss else 28

        for b in self.bullets:
            b.update()
            if b.dead:
                continue
            for obj in self.turds + self.aliens:
                if not obj.dead and b.rect.colliderect(obj.hitbox()):
                    b.dead = True
                    self.hit(obj)
                    break

        hitbox = self.ship_rect.inflate(-30, -25)
        for turd in self.turds:
            if turd.dead:
                continue
            turd.update(slow)
            if not alive:
                continue
            if turd.rect.colliderect(hitbox):
                if "shield" in self.power:
                    self.kill(turd)
                else:
                    self.kill(turd, scored=False)
                    self.lose_life(turd.rect.centerx)
            elif turd.rect.top > H:
                turd.dead = True
                if "shield" in self.power:
                    self.floater("BLOCKED!", turd.rect.centerx, H - 40, CYAN, self.f_small)
                    self.burst(turd.rect.centerx, H - 10, [CYAN, WHITE], n=12, speed=4)
                else:
                    self.lose_life(turd.rect.centerx)

        for pu in self.powerups:
            pu.update()
            if alive and not pu.dead and pu.rect.colliderect(self.ship_rect.inflate(20, 20)):
                pu.dead = True
                self.collect(pu)

        if self.combo_timer > 0:
            self.combo_timer -= 1
            if self.combo_timer == 0:
                self.break_combo()

        for group in (self.particles, self.floaters, self.bubbles):
            for p in group:
                p.update()
        for g in self.glows:
            g[3] -= 1

        self.bullets = [b for b in self.bullets if not b.dead]
        self.turds = [t for t in self.turds if not t.dead]
        self.aliens = [a for a in self.aliens if not a.dead]
        self.powerups = [p for p in self.powerups if not p.dead]
        self.particles = [p for p in self.particles if p.life > 0 and p.y < H + 20]
        self.floaters = [f for f in self.floaters if f.life > 0]
        self.bubbles = [b for b in self.bubbles if b.life > 0 and not b.target.dead]
        self.glows = [g for g in self.glows if g[3] > 0]

        if alive and self.wave_active and self.aliens_to_spawn == 0 and not self.aliens and not self.turds:
            self.wave_complete()
        if alive and self.intermission > 0:
            self.intermission -= 1
            if self.intermission == 0:
                self.start_wave(self.wave + 1)

        if self.dying:
            self.dying -= 1
            if self.dying == 0:
                self.end_run()
                return

        if self.display_score < self.score:
            self.display_score += max(1, (self.score - self.display_score) // 6)
        self.shake *= 0.86
        self.red_flash = max(0, self.red_flash - 8)
        self.white_flash = max(0, self.white_flash - 10)
        if self.banner:
            self.banner["t"] += 1
            if self.banner["t"] > self.banner["time"]:
                self.banner = None

    def update_menu(self):
        self.t += 1
        self.update_stars(0.6)
        if random.random() < 0.012:
            d = random.choice((-1, 1))
            self.menu_aliens.append([-60 if d > 0 else W, random.uniform(220, 600), d * random.uniform(0.7, 1.5)])
        for a in self.menu_aliens:
            a[0] += a[2]
            if random.random() < 0.01:
                self.particles.append(Particle(a[0] + 30, a[1] + 50, BROWN, speed=0.1, life=200, size=7, grav=0.06))
        self.menu_aliens = [a for a in self.menu_aliens if -80 < a[0] < W + 20]
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0 and p.y < H + 20]

    def update(self):
        if self.state == "play":
            self.update_play()
        elif self.state in ("menu", "achievements", "board"):
            self.update_menu()
        elif self.state in ("gameover", "name"):
            self.t += 1
            self.go["t"] += 1
            if self.state == "name":
                self.name_t += 1
            self.update_stars(0.4)
            if self.new_high and self.go["t"] % 4 == 0:
                self.particles.append(Particle(random.uniform(0, W), -5,
                                               random.choice([GOLD, PINK, CYAN, GREEN, ORANGE]),
                                               speed=2, life=160, size=5, grav=0.05))
            for p in self.particles:
                p.update()
            self.particles = [p for p in self.particles if p.life > 0 and p.y < H + 20]
            if self.copied_t:
                self.copied_t -= 1
        for tt in self.toasts[:3]:
            tt["t"] += 1
        self.toasts = [tt for tt in self.toasts if tt["t"] < 210]

    # ---------------- input ----------------
    def handle_event(self, e):
        if e.type == pygame.QUIT:
            self.quit()
            return
        key = e.key if e.type == pygame.KEYDOWN else None
        if self.state == "name":
            self.handle_name(e, key)
            return
        if key == pygame.K_m:
            self.toggle_mute()
            return
        click = e.type == pygame.MOUSEBUTTONDOWN and e.button == 1
        start = click or key in (pygame.K_SPACE, pygame.K_RETURN)

        if self.state == "menu":
            if start:
                self.new_run("classic")
            elif key == pygame.K_d:
                self.new_run("daily")
            elif key == pygame.K_a:
                self.state = "achievements"
            elif key == pygame.K_l:
                self.refresh_daily()
                self.state = "board"
            elif key in (pygame.K_ESCAPE, pygame.K_q):
                self.quit()
        elif self.state == "achievements":
            if start or key in (pygame.K_ESCAPE, pygame.K_a):
                self.state = "menu"
        elif self.state == "board":
            if key in (pygame.K_TAB, pygame.K_LEFT, pygame.K_RIGHT) or click:
                self.board_tab = "daily" if self.board_tab == "classic" else "classic"
            elif key in (pygame.K_ESCAPE, pygame.K_l, pygame.K_SPACE, pygame.K_RETURN):
                self.state = "menu"
        elif self.state == "play":
            if e.type == pygame.MOUSEMOTION:
                self.target_x = e.pos[0]
            elif key in (pygame.K_ESCAPE, pygame.K_p) and self.dying == 0:
                self.state = "paused"
        elif self.state == "paused":
            if key in (pygame.K_ESCAPE, pygame.K_p, pygame.K_SPACE):
                self.state = "play"
            elif key == pygame.K_q:
                self.end_run()
        elif self.state == "gameover":
            if self.go["t"] < 45:
                return
            if key == pygame.K_c:
                self.copy_brag()
            elif start:
                self.new_run(self.mode)
            elif key in (pygame.K_ESCAPE, pygame.K_q):
                self.particles = []
                self.state = "menu"

    def handle_name(self, e, key):
        if self.name_t < 30:
            return
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.submit_name()
        elif key == pygame.K_BACKSPACE:
            self.name_buf = self.name_buf[:-1]
        elif key == pygame.K_ESCAPE:
            self.name_buf = ""
        elif key is not None and e.unicode and len(self.name_buf) < 12:
            ch = e.unicode.upper()
            if ch.isalnum() or ch in " -_!.":
                self.name_buf += ch
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            self.submit_name()

    def quit(self):
        write_save(self.save)
        self.running = False

    # ---------------- drawing ----------------
    def draw_stars(self, surf):
        for x, y, spd, b in self.stars:
            surf.fill((b, b, min(255, b + 30)), (int(x), int(y), 2 if spd > 1 else 1, 2 + int(spd)))

    def draw_bar(self, surf, rect, prog, color, bg=(40, 40, 60)):
        pygame.draw.rect(surf, bg, rect, border_radius=rect.height // 2)
        if prog > 0:
            fill = rect.copy()
            fill.width = max(rect.height, int(rect.width * min(1.0, prog)))
            pygame.draw.rect(surf, color, fill, border_radius=rect.height // 2)
        pygame.draw.rect(surf, WHITE, rect, 1, border_radius=rect.height // 2)

    def draw_play(self):
        w = self.world
        w.blit(self.bg, (0, 0))
        self.draw_stars(w)
        for t in self.turds:
            t.draw(w, self.t)
        for a in self.aliens:
            a.draw(w, self.t)
        for b in self.bullets:
            b.draw(w)
        for p in self.powerups:
            p.draw(w, self.pu_glow[p.kind])
        if self.dying == 0:
            r = self.ship_rect
            flame = 14 + random.randint(0, 10)
            pygame.draw.polygon(w, ORANGE, [(r.centerx - 11, r.bottom - 6), (r.centerx + 11, r.bottom - 6),
                                            (r.centerx, r.bottom + flame)])
            pygame.draw.polygon(w, YELLOW, [(r.centerx - 5, r.bottom - 6), (r.centerx + 5, r.bottom - 6),
                                            (r.centerx, r.bottom + flame // 2)])
            tilt = max(-12, min(12, (self.player_x - self.target_x) * 0.15))
            ship = pygame.transform.rotozoom(self.ship_img, tilt, 1.0) if abs(tilt) > 0.5 else self.ship_img
            w.blit(ship, ship.get_rect(center=r.center))
            if "shield" in self.power:
                rad = 62 + int(3 * math.sin(self.t * 0.3))
                bubble = pygame.Surface((rad * 2 + 4, rad * 2 + 4), pygame.SRCALPHA)
                c = bubble.get_rect().center
                pygame.draw.circle(bubble, (70, 220, 255, 50), c, rad)
                pygame.draw.circle(bubble, (120, 240, 255, 200), c, rad, 3)
                w.blit(bubble, bubble.get_rect(center=r.center))
                pygame.draw.line(w, CYAN, (0, H - 3), (W, H - 3), 3)
        for g in self.glows:
            w.blit(g[0], g[0].get_rect(center=(g[1], g[2])), special_flags=pygame.BLEND_RGB_ADD)
        for p in self.particles:
            p.draw(w)
        for f in self.floaters:
            f.draw(w)
        for b in self.bubbles:
            b.draw(w)

        ox = oy = 0
        if self.shake > 0.5:
            ox = int(random.uniform(-self.shake, self.shake))
            oy = int(random.uniform(-self.shake, self.shake))
        self.screen.fill(BLACK)
        self.screen.blit(w, (ox, oy))
        for alpha, color in ((self.red_flash, (255, 0, 0)), (self.white_flash, (255, 255, 255))):
            if alpha:
                ov = pygame.Surface((W, H))
                ov.fill(color)
                ov.set_alpha(alpha // 2)
                self.screen.blit(ov, (0, 0))
        if "slowmo" in self.power:
            ov = pygame.Surface((W, H), pygame.SRCALPHA)
            ov.fill((120, 60, 200, 35))
            self.screen.blit(ov, (0, 0))
        self.draw_hud()

    def draw_hud(self):
        s = self.screen
        self.text(s, fmt(self.display_score), self.f_med, WHITE, (14, 4), "topleft")
        pos = self.board_position(self.score)
        if pos == 1 and self.score > 0:
            self.text(s, "#1  TOP OF THE BOWL!", self.f_tiny, GOLD, (16, 38), "topleft")
        elif self.rival is not None:
            gap = self.rival["score"] - self.score + 1
            self.text(s, "#%d  next: %s  (%s to go)" % (pos, self.rival["name"], fmt(gap)), self.f_tiny, GREY,
                      (16, 38), "topleft")
        if self.mode == "daily":
            self.text(s, "DAILY: " + self.mod_name, self.f_tiny, PURPLE, (16, 58), "topleft")
        self.text(s, "WAVE %d" % self.wave, self.f_small, YELLOW, (W // 2, 6), "midtop")
        if self.wave_active and not self.boss_wave:
            left = self.aliens_to_spawn + sum(1 for a in self.aliens if not a.leaving)
            self.text(s, "%d aliens left" % left, self.f_tiny, GREY, (W // 2, 31), "midtop")
        for i in range(self.max_lives):
            img = self.heart if i < self.lives else self.heart_off
            s.blit(img, img.get_rect(topright=(W - 10 - i * 30, 8)))

        if self.boss is not None:
            r = pygame.Rect(W // 2 - 150, 56, 300, 14)
            self.draw_bar(s, r, self.boss.hp / float(self.boss.max_hp), RED)
            self.text(s, self.boss.name, self.f_tiny, WHITE, (W // 2, 72), "midtop")

        if self.combo >= 2:
            mult = self.multiplier()
            color = MULT_COLORS[mult - 1]
            scale = 1.0 + 0.15 * max(0, math.sin(self.t * 0.3)) if mult > 1 else 1.0
            img = self.f_big.render("x%d" % mult, True, color)
            if scale != 1.0:
                img = pygame.transform.rotozoom(img, 0, scale)
            s.blit(img, img.get_rect(bottomleft=(14, H - 34)))
            self.text(s, "%d COMBO" % self.combo, self.f_tiny, color, (16, H - 32), "topleft")
            self.draw_bar(s, pygame.Rect(16, H - 12, 110, 6), self.combo_timer / float(COMBO_WINDOW), color)

        x = W - 16
        for k, left in sorted(self.power.items()):
            color, name, dur, _ = POWERUPS[k]
            r = pygame.Rect(0, 0, 100, 8)
            r.bottomright = (x, H - 12)
            self.draw_bar(s, r, left / float(dur), color)
            self.text(s, name, self.f_tiny, color, (r.centerx, r.top - 2), "midbottom")
            x -= 116

        if self.banner:
            b = self.banner
            t = b["t"]
            k = min(1.0, t / 15.0, (b["time"] - t) / 20.0)
            if k > 0:
                pop = 1.0 + max(0.0, 0.5 - t / 20.0)
                img = self.f_huge.render(b["title"], True, b["color"])
                sh = self.f_huge.render(b["title"], True, BLACK)
                if img.get_width() > W - 40:
                    f = (W - 40) / float(img.get_width())
                    img = pygame.transform.rotozoom(img, 0, f)
                    sh = pygame.transform.rotozoom(sh, 0, f)
                if pop != 1.0:
                    img = pygame.transform.rotozoom(img, 0, pop)
                    sh = pygame.transform.rotozoom(sh, 0, pop)
                img.set_alpha(int(255 * k))
                sh.set_alpha(int(255 * k))
                rect = img.get_rect(center=(W // 2, H // 2 - 60))
                s.blit(sh, rect.move(3, 4))
                s.blit(img, rect)
                sub = self.f_small.render(b["sub"], True, WHITE)
                sub.set_alpha(int(255 * k))
                s.blit(sub, sub.get_rect(center=(W // 2, H // 2 - 8)))

        if self.muted:
            self.text(s, "MUTED", self.f_tiny, GREY, (W - 16, 40), "topright")

    def draw_rank_block(self, s, y, xp):
        idx, title, prog, nxt, nxt_need = rank_info(xp)
        self.text(s, "RANK %d: %s" % (idx + 1, title.upper()), self.f_med, GREEN, (W // 2, y))
        self.draw_bar(s, pygame.Rect(W // 2 - 160, y + 22, 320, 12), prog, GREEN)
        if nxt:
            msg = "%s / %s XP  -  next: %s" % (fmt(xp), fmt(nxt_need), nxt)
        else:
            msg = "%s XP  -  MAX RANK. Bow before the Poobah." % fmt(xp)
        self.text(s, msg, self.f_tiny, GREY, (W // 2, y + 48))

    def draw_backdrop(self, s, dim=0):
        s.blit(self.bg, (0, 0))
        self.draw_stars(s)
        if dim:
            ov = pygame.Surface((W, H), pygame.SRCALPHA)
            ov.fill((0, 0, 0, dim))
            s.blit(ov, (0, 0))

    def draw_menu(self):
        s = self.screen
        self.draw_backdrop(s)
        for p in self.particles:
            p.draw(s)
        for x, y, d in self.menu_aliens:
            img = self.menu_alien_img if d > 0 else pygame.transform.flip(self.menu_alien_img, True, False)
            s.blit(img, (int(x), int(y + 5 * math.sin(self.t * 0.08 + x * 0.01))))
        bob = int(6 * math.sin(self.t * 0.05))
        self.text(s, "SPACE TURDS", self.f_huge, ORANGE, (W // 2, 70 + bob))
        self.text(s, self.tagline, self.f_small, (220, 180, 120), (W // 2, 118 + bob))
        self.draw_rank_block(s, 165, self.save["xp"])

        sv = self.save
        stats = [("HIGH SCORE", fmt(sv["high_score"])), ("BEST WAVE", "%d" % sv["best_wave"]),
                 ("BEST COMBO", "%d" % sv["best_combo"]),
                 ("ACHIEVEMENTS", "%d / %d" % (len(sv["achievements"]), len(ACHIEVEMENTS)))]
        for i, (label, val) in enumerate(stats):
            y = 245 + i * 26
            self.text(s, label, self.f_small, GREY, (W // 2 - 10, y), "midright")
            self.text(s, val, self.f_small, GOLD if i == 0 else WHITE, (W // 2 + 10, y), "midleft")

        name, desc, _ = daily_mod(sv["daily"]["date"])
        mine = [e["score"] for e in sv["daily"]["entries"] if not e.get("cpu")]
        streak = sv["daily_streak"] if sv["daily_last"] in (today_str(), yesterday_str()) else 0
        cards = [
            (pygame.Rect(30, 365, 280, 120), ORANGE, "CLASSIC", "[SPACE / CLICK]",
             ["Endless waves. Chase the", "all-time board."]),
            (pygame.Rect(330, 365, 280, 120), PURPLE, "DAILY: " + name, "[D]",
             [desc, "Today's best: %s   Streak: %d" % (fmt(max(mine)) if mine else "-", streak)]),
        ]
        pulse = (self.t // 30) % 2 == 0
        for rect, color, title, keyhint, lines in cards:
            panel = pygame.Surface(rect.size, pygame.SRCALPHA)
            panel.fill((15, 12, 30, 210))
            s.blit(panel, rect)
            pygame.draw.rect(s, color, rect, 3, border_radius=12)
            title_font = self.f_med if self.f_med.size(title)[0] < rect.width - 20 else self.f_small
            self.text(s, title, title_font, color, (rect.centerx, rect.top + 22))
            for j, line in enumerate(lines):
                self.text(s, line, self.f_tiny, WHITE, (rect.centerx, rect.top + 52 + j * 20), shadow=False)
            self.text(s, keyhint, self.f_small, YELLOW if pulse else GREY, (rect.centerx, rect.bottom - 18))
        self.text(s, "[L] leaderboards   [A] achievements   [M] mute   [Q] quit", self.f_tiny, GREY,
                  (W // 2, 515))
        self.text(s, "Shoot the turds. Shoot the aliens pooping them. Don't let anything land.",
                  self.f_tiny, DIM, (W // 2, 600))

    def draw_board_table(self, s, entries, top, highlight=None, row_h=30, compact=False, x0=60, x1=None):
        x1 = x1 or W - 60
        medal = [GOLD, (200, 200, 215), (205, 127, 50)]
        font = self.f_tiny if compact else self.f_small
        for i, e in enumerate(entries):
            y = top + i * row_h
            me = e is highlight
            if me:
                pygame.draw.rect(s, (80, 60, 10), (x0 - 10, y - row_h // 2 + 1, x1 - x0 + 20, row_h - 2),
                                 border_radius=6)
            color = GOLD if me else (DIM if e.get("cpu") else WHITE)
            self.text(s, "%d." % (i + 1), font, medal[i] if i < 3 else GREY, (x0, y), "midleft")
            name = e["name"] + (" (cpu)" if e.get("cpu") and not compact else "")
            self.text(s, name, font, color, (x0 + (28 if compact else 40), y), "midleft")
            self.text(s, fmt(e["score"]), font, color, (x1, y), "midright")
            if not compact and e.get("wave"):
                self.text(s, "w%d" % e["wave"], self.f_tiny, GREY, (x1 - 110, y), "midright")

    def draw_board(self):
        s = self.screen
        self.draw_backdrop(s, dim=90)
        self.text(s, "LEADERBOARDS", self.f_big, GOLD, (W // 2, 40))
        tabs = (("classic", "CLASSIC"), ("daily", "DAILY " + self.save["daily"]["date"]))
        for i, (tab, label) in enumerate(tabs):
            r = pygame.Rect(70 + i * 255, 80, 245, 36)
            on = self.board_tab == tab
            pygame.draw.rect(s, (60, 40, 90) if on else (25, 20, 40), r, border_radius=10)
            pygame.draw.rect(s, YELLOW if on else DIM, r, 2, border_radius=10)
            self.text(s, label, self.f_small, WHITE if on else GREY, r.center)
        if self.board_tab == "daily":
            name, desc, _ = daily_mod(self.save["daily"]["date"])
            self.text(s, "Today's rule: %s - %s" % (name, desc), self.f_tiny, PURPLE, (W // 2, 135))
        self.draw_board_table(s, self.board(self.board_tab), 175, row_h=38)
        self.text(s, "TAB / click to switch    ESC to go back", self.f_tiny, GREY, (W // 2, H - 22))

    def draw_achievements(self):
        s = self.screen
        self.draw_backdrop(s, dim=90)
        got = self.save["achievements"]
        self.text(s, "ACHIEVEMENTS  %d/%d" % (len(got), len(ACHIEVEMENTS)), self.f_big, GOLD, (W // 2, 34))
        for i, (aid, name, desc) in enumerate(ACHIEVEMENTS):
            y = 70 + i * 26
            ok = aid in got
            pygame.draw.circle(s, GOLD if ok else (50, 50, 70), (50, y + 10), 9)
            if ok:
                pygame.draw.lines(s, BLACK, False, [(45, y + 10), (49, y + 14), (55, y + 5)], 3)
            self.text(s, name, self.f_small, WHITE if ok else DIM, (70, y), "topleft", shadow=False)
            self.text(s, desc, self.f_tiny, GREY if ok else (80, 80, 100), (290, y + 3), "topleft", shadow=False)
        self.text(s, "ESC to go back", self.f_tiny, GREY, (W // 2, H - 18))

    def draw_paused(self):
        self.draw_play()
        ov = pygame.Surface((W, H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 160))
        self.screen.blit(ov, (0, 0))
        self.text(self.screen, "PAUSED", self.f_huge, WHITE, (W // 2, H // 2 - 40))
        self.text(self.screen, "P to resume    Q to bail out", self.f_small, GREY, (W // 2, H // 2 + 20))

    def draw_name(self):
        s = self.screen
        self.draw_backdrop(s, dim=60)
        for p in self.particles:
            p.draw(s)
        board = "DAILY" if self.mode == "daily" else "CLASSIC"
        self.text(s, "YOU MADE THE BOARD!", self.f_big, GOLD, (W // 2, 120))
        self.text(s, "#%d on the %s leaderboard with %s" % (self.pending_pos, board, fmt(self.score)),
                  self.f_small, WHITE, (W // 2, 175))
        self.text(s, "ENTER YOUR NAME", self.f_med, YELLOW, (W // 2, 260))
        box = pygame.Rect(0, 0, 380, 64)
        box.center = (W // 2, 320)
        pygame.draw.rect(s, (20, 16, 40), box, border_radius=12)
        pygame.draw.rect(s, YELLOW, box, 3, border_radius=12)
        cursor = "_" if (self.t // 20) % 2 == 0 else " "
        self.text(s, self.name_buf + cursor, self.f_big, WHITE, box.center)
        self.text(s, "ENTER to confirm", self.f_small, GREY, (W // 2, 395))
        self.text(s, "Choose wisely. Your enemies will see this.", self.f_tiny, DIM, (W // 2, 430))

    def draw_gameover(self):
        s = self.screen
        g = self.go
        self.draw_backdrop(s, dim=80)
        for p in self.particles:
            p.draw(s)
        if self.new_high:
            bob = int(6 * math.sin(self.t * 0.15))
            label = "NEW PERSONAL BEST!" if self.mode == "daily" else "NEW HIGH SCORE!"
            self.text(s, label, self.f_big, GOLD, (W // 2, 44 + bob))
        else:
            self.text(s, "GAME OVER", self.f_big, RED, (W // 2, 44))
        if self.mode == "daily":
            self.text(s, "DAILY CHALLENGE: " + self.mod_name, self.f_tiny, PURPLE, (W // 2, 78))
        self.text(s, fmt(self.score), self.f_huge, WHITE, (W // 2, 120))
        if self.placement:
            self.text(s, "#%d ON THE BOARD" % self.placement, self.f_med, GOLD, (W // 2, 168))
        else:
            b = self.board(self.mode)
            if b:
                low = min(b, key=lambda e: e["score"])
                self.text(s, "Beat %s (%s) to make the board" % (low["name"], fmt(low["score"])),
                          self.f_small, GREY, (W // 2, 168))

        rows = [("Wave", "%d" % self.wave), ("Turds blasted", "%d" % (self.kills - self.alien_kills)),
                ("Aliens splatted", "%d" % self.alien_kills), ("Best combo", "%d" % self.best_combo),
                ("Accuracy", "%.0f%%" % g["accuracy"]), ("Power-ups", "%d" % self.powerups_collected)]
        for i, (label, val) in enumerate(rows):
            if g["t"] > 15 + i * 6:
                y = 215 + i * 24
                self.text(s, label, self.f_tiny, GREY, (180, y), "midright")
                self.text(s, val, self.f_small, WHITE, (195, y), "midleft")
        self.draw_board_table(s, self.board(self.mode), 210, highlight=self.placed_entry, row_h=19,
                              compact=True, x0=330, x1=W - 40)

        k = min(1.0, max(0.0, (g["t"] - 50) / 90.0))
        xp = int(g["xp_before"] + (g["xp_after"] - g["xp_before"]) * k)
        self.text(s, "+%s XP" % fmt((g["xp_after"] - g["xp_before"]) * k), self.f_small, GREEN, (W // 2, 425))
        self.draw_rank_block(s, 455, xp)
        if rank_info(xp)[0] > rank_info(g["xp_before"])[0]:
            self.text(s, "RANK UP!", self.f_small, YELLOW, (W - 70, 425))

        if self.run_new_achievements and g["t"] > 120:
            names = ", ".join(ACH_BY_ID[a][1] for a in self.run_new_achievements[:3])
            more = len(self.run_new_achievements) - 3
            if more > 0:
                names += " +%d more" % more
            self.text(s, "Unlocked: " + names, self.f_tiny, GOLD, (W // 2, 528))

        if self.copied_t:
            self.text(s, self.copy_msg, self.f_small, CYAN, (W // 2, 562))
        elif g["t"] > 45 and (self.t // 30) % 2 == 0:
            self.text(s, "CLICK or SPACE to go again", self.f_med, YELLOW, (W // 2, 562))
        self.text(s, "[C] copy brag for the group chat      [ESC] menu", self.f_tiny, GREY, (W // 2, 605))

    def draw_toasts(self):
        s = self.screen
        for i, tt in enumerate(self.toasts[:3]):
            t = tt["t"]
            slide = min(1.0, t / 12.0, (210 - t) / 12.0)
            box = pygame.Rect(0, 0, 400, 52)
            if self.state == "play":
                box.midtop = (W // 2, int(-60 + (150 + i * 58) * slide))
            else:  # keep the score/title area clear on other screens
                box.midbottom = (W // 2, int(H + 60 - (110 + i * 58) * slide))
            panel = pygame.Surface(box.size, pygame.SRCALPHA)
            panel.fill((15, 15, 30, 230))
            s.blit(panel, box)
            pygame.draw.rect(s, tt["color"], box, 2, border_radius=8)
            self.text(s, tt["title"], self.f_tiny, tt["color"], (box.centerx, box.top + 5), "midtop")
            self.text(s, tt["body"], self.f_tiny, WHITE, (box.centerx, box.top + 26), "midtop")

    def draw(self):
        {"play": self.draw_play, "paused": self.draw_paused, "menu": self.draw_menu,
         "achievements": self.draw_achievements, "board": self.draw_board, "name": self.draw_name,
         "gameover": self.draw_gameover}[self.state]()
        self.draw_toasts()
        pygame.display.flip()

    # ---------------- main loop ----------------
    def run(self):
        while self.running:
            for e in pygame.event.get():
                self.handle_event(e)
                if not self.running:
                    break
            if not self.running:
                break
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()


def main():
    Game().run()
    sys.exit(0)


if __name__ == "__main__":
    main()
