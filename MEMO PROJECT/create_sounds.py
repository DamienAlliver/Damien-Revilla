import wave
import struct
import math
import os

def generate_tone(filename, frequency, duration, volume=0.5, sample_rate=44100):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with wave.open(filename, 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        
        num_frames = int(duration * sample_rate)
        for i in range(num_frames):
            # fade out
            env = 1.0 - (i / num_frames)
            val = math.sin(2.0 * math.pi * frequency * i / sample_rate) * volume * env
            # 16-bit
            data = struct.pack('<h', int(val * 32767.0))
            w.writeframesraw(data)

# flip: short high pop
generate_tone('assets/sounds/flip.wav', 600, 0.1, 0.3)
# match: nice chime
generate_tone('assets/sounds/match.wav', 880, 0.4, 0.5)
# error: low buzz
generate_tone('assets/sounds/error.wav', 150, 0.4, 0.5)

# bgm: just a quiet repeating chord sequence
with wave.open('assets/sounds/bgm.wav', 'w') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    sample_rate = 44100
    w.setframerate(sample_rate)
    duration = 4.0 # 4 sec loop
    num_frames = int(duration * sample_rate)
    for i in range(num_frames):
        # A minor chord (A, C, E)
        f1, f2, f3 = 220.0, 261.63, 329.63
        t = i / sample_rate
        val = (math.sin(2.0 * math.pi * f1 * t) + 
               math.sin(2.0 * math.pi * f2 * t) + 
               math.sin(2.0 * math.pi * f3 * t)) * 0.05
        w.writeframesraw(struct.pack('<h', int(val * 32767.0)))

print("Sound files generated.")
