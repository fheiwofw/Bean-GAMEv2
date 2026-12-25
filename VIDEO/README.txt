CUTSCENE VIDEOS
===============

Drop .mp4 files in this folder. The game looks for these exact names:

    park_abduction.mp4       intro    - plays once, the first time you press START
    landing.mp4              arrival  - plays once, the first time you reach Shrekboger
    ending_victory.mp4       ending 1 - you killed all 1000 goobers
    ending_give_up.mp4       ending 2 - you pressed GIVE UP
    ending_goobers.mp4       ending 3 - the goobers killed you
    ending_gun_stolen.mp4    ending 4 - a goober took your gun at one heart
    ending_boss.mp4          ending 5 - THE COMPILER killed you

Only the first two exist so far. A missing file is not a crash -- the game
prints a line to the console and goes straight to the coded ending screen.

abduction.mp4 is still in this folder but nothing points at it any more.

TO USE DIFFERENT FILENAMES
--------------------------
Edit the CUTSCENES dict at the top of CODE/cutscene.py. That is the only
place a path appears.

NOTES
-----
Any size works. The video is scaled to fit the 1280x720 window with its
shape kept, so a 960x720 clip gets black bars down the sides rather than
being stretched.

ESC, SPACE, RETURN or a click skips a cutscene. Skipping counts the same as
watching it, so nothing replays later.

SOUND
-----
Cutscenes play silently off OpenCV, which needs nothing installed.

For cutscene audio you need FFmpeg on PATH:
    brew install ffmpeg

pyvidplayer2 shells out to FFmpeg even for a silent clip (it generates silent
audio to sync the picture against), so without FFmpeg it cannot play anything
at all -- hence the OpenCV path. With FFmpeg present the game uses
pyvidplayer2 instead and a clip's own audio plays, ducking the game music
while it does.
