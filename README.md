বল দে, পল্টু!
A 51-second Bengali call-and-response lyric video. Boltu (red) and Poltu (blue) trade English prompts, Bengali answers and a football. The backing track is an original instrumental for recording two voices over; there is no recorded dialogue or singing.

Render locally
On Ubuntu, install Python 3.12 with venv, FFmpeg, fonts-noto-core and fonts-dejavu-core. The font paths in art.py use the Ubuntu layout. Pillow needs RAQM support for Bengali shaping (included in the Linux wheel).

python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python render.py

output/ will contain bol-de-poltu.mp4 (1080×1920, 24 fps), an MP3 and an uncompressed 44.1 kHz stereo WAV. Use --out PATH to change the destination.

Performance cues
Each row of LINES in lyrics.py is a two-second bar at 120 bpm. Each half-second is one beat. The third field gives the reply's offset in beats and the last two fields name the speakers. Most replies land on beat three. Start the quiz at 0:04, the chant at 0:24, the own goal at 0:40, and the last joke at 0:46. Leave room for the whistle and the final drum hit.

music.py synthesizes the score with NumPy. art.py draws the scene and render.py animates it. If changing the number of bars, update the chord progression and action cues to match.
