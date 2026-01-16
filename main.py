import os
import sys
import random
import pygame
try:
    from PIL import Image
except Exception:
    Image = None

# Game constants
WIDTH, HEIGHT = 480, 640
# Internal/base resolution. We render the game to a `game_surface` at this
# resolution and scale it to the actual window size so the UI is resolution-
# independent and matches mobile/desktop aspect ratios.
BASE_WIDTH, BASE_HEIGHT = WIDTH, HEIGHT
FPS = 60
GRAVITY = 0.5
FLAP_VELOCITY = -9
OBSTACLE_SPEED = 3
OBSTACLE_INTERVAL_MS = 1500
GAP_SIZE = 180
# How forgiving collision detection is. Small overlaps (width or height) less than
# this value will be ignored. Increase to make collisions more forgiving.
COLLISION_ALLOWANCE = 8

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
PLAYER_GIF = os.path.join(ASSETS_DIR, "dollar.gif")
PLAYER_IMAGE = os.path.join(ASSETS_DIR, "dollar.png")

# Audio setup: try to initialize the mixer but continue gracefully if it fails
SOUND_AVAILABLE = False
flap_sound = None
score_sound = None
hit_sound = None
end_sound = None
end_scheduled = False
try:
    pygame.mixer.init()
    SOUND_AVAILABLE = True
except Exception:
    SOUND_AVAILABLE = False


def load_sound(name):
    """Return a pygame.mixer.Sound or None if loading fails or mixer unavailable."""
    if not SOUND_AVAILABLE:
        return None
    path = os.path.join(ASSETS_DIR, name)
    if not os.path.exists(path):
        return None
    try:
        s = pygame.mixer.Sound(path)
        return s
    except Exception:
        return None

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Flappy Cash")
clock = pygame.time.Clock()
game_surface = pygame.Surface((BASE_WIDTH, BASE_HEIGHT))
is_fullscreen = False
font = pygame.font.SysFont(None, 36)
large_font = pygame.font.SysFont(None, 56)

SPAWN_EVENT = pygame.USEREVENT + 1
pygame.time.set_timer(SPAWN_EVENT, OBSTACLE_INTERVAL_MS)

# event to play the end sound after a short delay (1 second)
END_SOUND_EVENT = pygame.USEREVENT + 2

# load sfx (optional)
flap_sound = load_sound('flap.wav')
score_sound = load_sound('score.wav')
hit_sound = load_sound('hit.wav')
end_sound = load_sound('end.wav')


def load_player_image():
    # kept for single-frame fallback (not animated)
    if os.path.exists(PLAYER_IMAGE):
        try:
            img = pygame.image.load(PLAYER_IMAGE).convert_alpha()
            img = pygame.transform.smoothscale(img, (64, 48))
            return img
        except Exception:
            pass
    # fallback placeholder
    surf = pygame.Surface((64, 48), pygame.SRCALPHA)
    surf.fill((50, 200, 50))
    pygame.draw.rect(surf, (10, 120, 10), (4, 4, 56, 40))
    return surf


def load_player_frames():
    """Return a list of pygame Surfaces for the player animation.
    Prefer `dollar.gif` frames if present and Pillow is available, otherwise fall back to `dollar.png` or placeholder.
    """
    frames = []
    # Try GIF + Pillow
    if Image is not None and os.path.exists(PLAYER_GIF):
        try:
            pil = Image.open(PLAYER_GIF)
            n = getattr(pil, 'n_frames', 1)
            for i in range(n):
                pil.seek(i)
                f = pil.convert('RGBA')
                # resize to target size
                f = f.resize((64, 48), Image.Resampling.LANCZOS if hasattr(Image, 'Resampling') else Image.ANTIALIAS)
                data = f.tobytes()
                surf = pygame.image.fromstring(data, f.size, f.mode).convert_alpha()
                frames.append(surf)
        except Exception:
            frames = []

    # fallback to single PNG
    if not frames and os.path.exists(PLAYER_IMAGE):
        try:
            img = pygame.image.load(PLAYER_IMAGE).convert_alpha()
            img = pygame.transform.smoothscale(img, (64, 48))
            frames = [img]
        except Exception:
            frames = []

    # final fallback placeholder
    if not frames:
        surf = pygame.Surface((64, 48), pygame.SRCALPHA)
        surf.fill((50, 200, 50))
        pygame.draw.rect(surf, (10, 120, 10), (4, 4, 56, 40))
        frames = [surf]

    return frames


class Player:
    def __init__(self, x, y, frames):
        self.frames = frames
        self.frame_idx = 0
        self.frame_timer = 0
        self.frame_delay = 100  # ms per frame
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=(x, y))
        self.vel = 0

    def flap(self):
        self.vel = FLAP_VELOCITY

    def update(self, dt=0):
        self.vel += GRAVITY
        self.rect.y += int(self.vel)
        # animate
        if len(self.frames) > 1:
            self.frame_timer += dt
            if self.frame_timer >= self.frame_delay:
                self.frame_timer = 0
                self.frame_idx = (self.frame_idx + 1) % len(self.frames)
                self.image = self.frames[self.frame_idx]
                # preserve center
                center = self.rect.center
                self.rect = self.image.get_rect(center=center)
        # clamp to screen
        if self.rect.top < 0:
            self.rect.top = 0
            self.vel = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT
            self.vel = 0

    def draw(self, surf):
        surf.blit(self.image, self.rect)


class Obstacle:
    def __init__(self, x, gap_y, gap_size=GAP_SIZE, width=60):
        self.x = x
        self.width = width
        self.gap_y = gap_y
        self.gap_size = gap_size
        self.passed = False

    def update(self):
        self.x -= OBSTACLE_SPEED

    def off_screen(self):
        return self.x + self.width < 0

    def collides_with(self, rect):
        top_rect = pygame.Rect(self.x, 0, self.width, self.gap_y - self.gap_size // 2)
        bottom_rect = pygame.Rect(self.x, self.gap_y + self.gap_size // 2, self.width, HEIGHT - (self.gap_y + self.gap_size // 2))
        # Use an allowance so small overlaps are ignored (more forgiving).
        # Consider collision only when overlap area is sufficiently large.
        if rect.colliderect(top_rect):
            overlap = rect.clip(top_rect)
            if overlap.width > COLLISION_ALLOWANCE and overlap.height > COLLISION_ALLOWANCE:
                return True
        if rect.colliderect(bottom_rect):
            overlap = rect.clip(bottom_rect)
            if overlap.width > COLLISION_ALLOWANCE and overlap.height > COLLISION_ALLOWANCE:
                return True
        return False

    def draw(self, surf):
        # Draw the arm stems
        top_rect = pygame.Rect(self.x, 0, self.width, self.gap_y - self.gap_size // 2)
        bottom_rect = pygame.Rect(self.x, self.gap_y + self.gap_size // 2, self.width, HEIGHT - (self.gap_y + self.gap_size // 2))
        arm_color = (200, 160, 120)
        hand_color = (240, 220, 200)
        pygame.draw.rect(surf, arm_color, top_rect)
        pygame.draw.rect(surf, arm_color, bottom_rect)
        # Draw hands as rounded squares at ends
        hand_size = 40
        # bottom hand
        bh_x = self.x + self.width - hand_size // 2
        bh_y = (self.gap_y + self.gap_size // 2) + 10
        pygame.draw.ellipse(surf, hand_color, (bh_x, bh_y, hand_size, hand_size // 1.2))
        # top hand
        th_x = self.x + self.width - hand_size // 2
        th_y = (self.gap_y - self.gap_size // 2) - 10 - hand_size // 1
        pygame.draw.ellipse(surf, hand_color, (th_x, th_y, hand_size, hand_size // 1.2))


def draw_text_center(surf, text, y, size=36, color=(255, 255, 255)):
    if size >= 48:
        f = large_font
    else:
        f = font
    txt = f.render(text, True, color)
    r = txt.get_rect(center=(WIDTH // 2, y))
    surf.blit(txt, r)


def main():
    global screen, game_surface, is_fullscreen, end_scheduled
    frames = load_player_frames()
    player = Player(WIDTH // 4, HEIGHT // 2, frames)
    obstacles = []
    score = 0
    best = 0
    running = True
    state = 'menu'  # 'menu', 'playing', 'gameover'

    while running:
        dt = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                # when user resizes window, recreate the screen in RESIZABLE mode
                if not is_fullscreen:
                    screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            elif event.type == END_SOUND_EVENT:
                # play the delayed end sound once and disable timer
                if end_sound:
                    try:
                        end_sound.play()
                    except Exception:
                        pass
                pygame.time.set_timer(END_SOUND_EVENT, 0)
                end_scheduled = False
            elif event.type == SPAWN_EVENT and state == 'playing':
                gap_y = random.randint(int(GAP_SIZE / 2) + 50, HEIGHT - int(GAP_SIZE / 2) - 50)
                obstacles.append(Obstacle(WIDTH + 20, gap_y))
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if state == 'menu':
                        state = 'playing'
                        player = Player(WIDTH // 4, HEIGHT // 2, frames)
                        obstacles = []
                        score = 0
                        # cancel any pending end sound when starting/restarting
                        end_scheduled = False
                        pygame.time.set_timer(END_SOUND_EVENT, 0)
                    elif state == 'playing':
                        player.flap()
                        if flap_sound:
                            try:
                                flap_sound.play()
                            except Exception:
                                pass
                    elif state == 'gameover':
                        state = 'menu'
                elif event.key == pygame.K_F11:
                    # toggle fullscreen
                    is_fullscreen = not is_fullscreen
                    if is_fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((BASE_WIDTH, BASE_HEIGHT), pygame.RESIZABLE)

        if state == 'playing':
            player.update(dt)
            # update obstacles
            for ob in obstacles:
                ob.update()
                if not ob.passed and ob.x + ob.width < player.rect.left:
                    ob.passed = True
                    score += 1
                    if score_sound:
                        try:
                            score_sound.play()
                        except Exception:
                            pass
                if ob.collides_with(player.rect):
                    if state != 'gameover':
                        state = 'gameover'
                        best = max(best, score)
                        if hit_sound:
                            try:
                                hit_sound.play()
                            except Exception:
                                pass
                        # schedule end sound 1s later if available
                        if end_sound and not end_scheduled:
                            try:
                                pygame.time.set_timer(END_SOUND_EVENT, 1000)
                                end_scheduled = True
                            except Exception:
                                pass
            # remove off-screen
            obstacles = [o for o in obstacles if not o.off_screen()]
            # check floor/ceiling
            if player.rect.top <= 0 or player.rect.bottom >= HEIGHT:
                if state != 'gameover':
                    state = 'gameover'
                    best = max(best, score)
                    if hit_sound:
                        try:
                            hit_sound.play()
                        except Exception:
                            pass
                    if end_sound and not end_scheduled:
                        try:
                            pygame.time.set_timer(END_SOUND_EVENT, 1000)
                            end_scheduled = True
                        except Exception:
                            pass

        # draw to internal game surface at BASE size
        game_surface.fill((135, 206, 235))  # sky blue
        # city ground
        pygame.draw.rect(game_surface, (80, 200, 120), (0, BASE_HEIGHT - 80, BASE_WIDTH, 80))

        for ob in obstacles:
            ob.draw(game_surface)

        player.draw(game_surface)

        # HUD on game surface
        score_surf = font.render(f"Score: {score}", True, (255, 255, 255))
        game_surface.blit(score_surf, (10, 10))
        best_surf = font.render(f"Best: {best}", True, (255, 255, 255))
        game_surface.blit(best_surf, (BASE_WIDTH - best_surf.get_width() - 10, 10))

        if state == 'menu':
            draw_text_center(game_surface, "Flappy Cash", BASE_HEIGHT // 2 - 40, size=56)
            draw_text_center(game_surface, "Press Enter to start", BASE_HEIGHT // 2 + 10, size=36)
            draw_text_center(game_surface, "Press Enter to flap while playing", BASE_HEIGHT // 2 + 60, size=24)
        elif state == 'gameover':
            draw_text_center(game_surface, "Game Over", BASE_HEIGHT // 2 - 20, size=56)
            draw_text_center(game_surface, f"Score: {score}", BASE_HEIGHT // 2 + 30, size=36)
            draw_text_center(game_surface, "Press Enter to return to menu", BASE_HEIGHT // 2 + 80, size=24)

        # scale & blit to window while preserving aspect ratio
        win_w, win_h = screen.get_size()
        scale = min(win_w / BASE_WIDTH, win_h / BASE_HEIGHT)
        scaled_w = max(1, int(BASE_WIDTH * scale))
        scaled_h = max(1, int(BASE_HEIGHT * scale))
        scaled = pygame.transform.smoothscale(game_surface, (scaled_w, scaled_h))
        screen.fill((0, 0, 0))
        x = (win_w - scaled_w) // 2
        y = (win_h - scaled_h) // 2
        screen.blit(scaled, (x, y))
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
    
