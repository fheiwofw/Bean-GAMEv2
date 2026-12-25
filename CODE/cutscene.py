import os
import shutil

import pygame


_HERE = os.path.dirname(os.path.abspath(__file__))
VIDEO_ROOT = os.path.join(_HERE, '..', 'VIDEO')

# Drop a new file in VIDEO/ and change the filename here. Nothing else.
CUTSCENES = {
    "intro": "park_abduction.mp4",
    "arrival": "landing.mp4",
    "ending_victory": "ending_victory.mp4",
    "ending_give_up": "ending_give_up.mp4",
    "ending_goobers": "ending_goobers.mp4",
    "ending_gun_stolen": "ending_gun_stolen.mp4",
    "ending_boss": "ending_boss.mp4",
}

VOLUME = 0.8
PROMPT_FRAMES = 150
FADE_FRAMES = 16
FADE_DELAY = 10
FALLBACK_FPS = 24.0

_missing_reported = set()
_told_about_ffmpeg = False


def path_for(key):
    name = CUTSCENES.get(key)

    if not name:
        return None

    path = os.path.normpath(os.path.join(VIDEO_ROOT, name))

    return path if os.path.isfile(path) else None


def warn_missing(key):
    if key in _missing_reported:
        return

    _missing_reported.add(key)
    name = CUTSCENES.get(key, key)
    print(f"[cutscene] no video for '{key}' -- expected VIDEO/{name}, skipping")


def have_ffmpeg():
    return shutil.which("ffmpeg") is not None


class FrameReader:
    """Silent playback straight off OpenCV.

    pyvidplayer2 needs FFmpeg even with no_audio=True -- it generates silent
    audio with it and syncs the picture against played audio chunks -- so this
    exists to play a clip when FFmpeg is not installed. Paced off the wall
    clock, so a slow frame drops rather than slowing the whole cutscene down.
    """

    def __init__(self, path):
        import cv2

        self.cv2 = cv2
        self.capture = cv2.VideoCapture(path)

        if not self.capture.isOpened():
            raise OSError(f"OpenCV could not open {os.path.basename(path)}")

        width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        rate = self.capture.get(cv2.CAP_PROP_FPS)

        self.original_size = (max(2, width), max(2, height))
        self.fps = rate if rate and rate > 1 else FALLBACK_FPS
        self.current_size = self.original_size

        self.active = False
        self.started = 0
        self.frame_surf = None

        # Decode one frame now. isOpened() can be True on a file whose codec
        # this OpenCV build cannot read, and finding that out during playback
        # just flashes black for a frame and looks like nothing happened.
        ok, self.pending = self.capture.read()

        if not ok:
            self.capture.release()
            raise OSError(f"OpenCV opened but could not decode "
                          f"{os.path.basename(path)} -- codec not supported")

        self.index = 1

    def resize(self, size):
        self.current_size = size

    def set_volume(self, volume):
        pass

    def play(self):
        self.active = True
        self.started = pygame.time.get_ticks()

    def stop(self):
        self.active = False

    def close(self):
        self.capture.release()

    def surface_for(self, frame):
        if self.current_size != self.original_size:
            frame = self.cv2.resize(frame, self.current_size,
                                    interpolation=self.cv2.INTER_AREA)

        frame = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB)
        height, width = frame.shape[:2]

        return pygame.image.frombuffer(frame.tobytes(), (width, height), "RGB")

    def draw(self, surface, pos, force_draw=True):
        due = int((pygame.time.get_ticks() - self.started) * self.fps / 1000)
        latest = self.pending
        self.pending = None

        # Catch up by reading past any frames we are late for, converting only
        # the one that actually gets shown.
        while self.active and self.index <= due:
            ok, frame = self.capture.read()
            self.index += 1

            if ok:
                latest = frame
            else:
                self.active = False

        if latest is not None:
            self.frame_surf = self.surface_for(latest)

        if self.frame_surf is None:
            return False

        surface.blit(self.frame_surf, pos)

        return True


def open_with_library(path):
    try:
        from pyvidplayer2 import Video
    except ImportError:
        print("[cutscene] pyvidplayer2 is not installed -- run "
              "'.venv/bin/pip install pyvidplayer2' for cutscenes with sound")
        return None, True

    for silent in (False, True):
        try:
            return Video(path, no_audio=silent), silent
        except Exception as problem:
            if silent:
                print(f"[cutscene] pyvidplayer2 could not open "
                      f"{os.path.basename(path)}: {problem}")

    return None, True


def open_video(path):
    """Returns (player, silent). FFmpeg gets checked up front rather than
    discovered halfway through playback."""
    global _told_about_ffmpeg

    if have_ffmpeg():
        video, silent = open_with_library(path)

        if video is not None:
            return video, silent
    elif not _told_about_ffmpeg:
        _told_about_ffmpeg = True
        print("[cutscene] playing silently off OpenCV")

    try:
        return FrameReader(path), True
    except Exception as problem:
        print(f"[cutscene] could not play {os.path.basename(path)}: {problem}")

    return None, True


def letterbox(video, screen_size):
    """Largest size that fits the screen without changing the shape."""
    width, height = screen_size
    source_w, source_h = video.original_size

    scale = min(width / source_w, height / source_h)
    size = (max(2, int(source_w * scale)), max(2, int(source_h * scale)))

    return size, ((width - size[0]) // 2, (height - size[1]) // 2)


def wipe(screen, brighten):
    snapshot = screen.copy()
    veil = pygame.Surface(screen.get_size())
    veil.fill((0, 0, 0))

    for frame in range(FADE_FRAMES + 1):
        share = frame / FADE_FRAMES
        veil.set_alpha(int(255 * (1 - share if brighten else share)))

        screen.blit(snapshot, (0, 0))
        screen.blit(veil, (0, 0))
        pygame.display.flip()
        pygame.time.delay(FADE_DELAY)


def play(screen, key):
    """Show a cutscene. Returns True only if a video actually played.

    Nothing in here may take the game down with it -- a cutscene is decoration
    and a broken one must not cost the player their run.
    """
    path = path_for(key)

    if path is None:
        warn_missing(key)
        return False

    video, silent = open_video(path)

    if video is None:
        return False

    # Only duck the game music for a clip that has its own sound -- muting it
    # for a silent video just gives you nine seconds of nothing.
    duck = not silent and pygame.mixer.music.get_busy()

    if duck:
        pygame.mixer.music.pause()

    played = True

    try:
        _show(screen, video, silent)
    except SystemExit:
        raise
    except Exception as problem:
        print(f"[cutscene] {os.path.basename(path)} stopped early: "
              f"{type(problem).__name__}: {problem}")
        played = False
    finally:
        try:
            video.close()
        except Exception:
            pass

        if duck:
            pygame.mixer.music.unpause()

        screen.fill((0, 0, 0))
        pygame.display.flip()
        pygame.event.clear()

    return played


def _show(screen, video, silent):
    size, spot = letterbox(video, screen.get_size())
    video.resize(size)

    if not silent:
        video.set_volume(VOLUME)

    prompt_font = pygame.font.SysFont("slkscr", 22)
    prompt = prompt_font.render("ESC / SPACE / CLICK = SKIP", False, (235, 235, 235))

    clock = pygame.time.Clock()
    shown = 0

    # Fade the game away first -- the video then opens on black rather than
    # cutting over whatever screen the player was looking at.
    wipe(screen, False)
    video.play()

    while video.active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                video.close()
                pygame.quit()
                raise SystemExit

            skipped = (
                (event.type == pygame.KEYDOWN
                 and event.key in (pygame.K_ESCAPE, pygame.K_SPACE, pygame.K_RETURN))
                or event.type == pygame.MOUSEBUTTONDOWN
            )

            if skipped:
                video.stop()

        screen.fill((0, 0, 0))
        video.draw(screen, spot, force_draw=True)

        if shown < PROMPT_FRAMES:
            prompt.set_alpha(min(255, (PROMPT_FRAMES - shown) * 6))
            screen.blit(prompt, (screen.get_width() - prompt.get_width() - 24,
                                 screen.get_height() - 40))
            shown += 1

        pygame.display.flip()
        clock.tick(60)
