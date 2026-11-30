import board
import digitalio
import os,random

#audio
try:
    from audiocore import WaveFile
except ImportError:
    from audioio import WaveFile

try:
    from audioio import AudioOut
except ImportError:
    try:
        from audiopwmio import PWMAudioOut as AudioOut
    except ImportError:
        pass  # not always supported by every board!

sounds = os.listdir('sounds/droid/')
numSounds = len(sounds)
a = AudioOut(board.A0)
soundfile = "sounds/powerup.wav"
data = open(soundfile, "rb")
wav = WaveFile(data)
a.play(wav)
while a.playing:
    pass

def playRandom():
    i = random.randint(0,numSounds-1)
    soundfile = "sounds/droid/"+sounds[i]
    print("playing %s"%soundfile)
    data = open(soundfile, "rb")
    wav = WaveFile(data)
    a.play(wav)
