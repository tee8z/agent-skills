#!/usr/bin/env python3
"""Generate a short original background track: soft chords, an arpeggio, a bass
pulse, and an optional rising chime at the payoff second.

    music.py -o music.wav --duration 16 [--accent 10.0] [--bpm 120]

The track is synthesized here, so it has no licensing questions. It is mono,
44.1 kHz, peak-normalized, with a short fade-in and a longer fade-out.
"""
import argparse, math, struct, wave

SR = 44100
# Cmaj9, Am9, Fmaj9, Gsus2 (MIDI notes), and the arpeggio over each.
CHORDS = [[48, 55, 64, 71, 74], [45, 52, 60, 67, 71], [41, 48, 57, 64, 67], [43, 50, 57, 62, 67]]
ARP = [[72, 76, 79, 83], [69, 72, 76, 79], [65, 69, 72, 76], [67, 71, 74, 79]]
CHIME = [(84, 0.0), (88, 0.09), (91, 0.18), (96, 0.27)]


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def sample(t, bar, accent):
    chord = int(t // bar) % len(CHORDS)
    tc = t % bar
    env = min(1, tc / 0.8) * min(1, (bar - tc) / 0.6 + 0.15)
    pad = sum(0.5 * math.sin(2 * math.pi * hz(n) * t) + 0.15 * math.sin(2 * math.pi * hz(n) * 2.003 * t)
              for n in CHORDS[chord])
    s = 0.05 * env * (0.85 + 0.15 * math.sin(2 * math.pi * 0.25 * t)) * pad
    beat = bar / 8
    step = int(t / (beat / 2))
    ts = t - step * beat / 2
    s += 0.06 * math.sin(2 * math.pi * hz(ARP[chord][step % 4]) * t) * math.exp(-ts * 9)
    s += 0.10 * math.sin(2 * math.pi * hz(CHORDS[chord][0] - 12) * t) * math.exp(-(t % beat) * 6)
    if accent is not None:
        for note, delay in CHIME:
            tt = t - accent - delay
            if 0 <= tt < 2:
                s += 0.09 * math.sin(2 * math.pi * hz(note) * tt) * math.exp(-tt * 3.5)
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--duration", type=float, required=True, help="seconds")
    p.add_argument("--accent", type=float, help="second at which to play the chime")
    p.add_argument("--bpm", type=float, default=120)
    a = p.parse_args()

    n = int(SR * a.duration)
    bar = 4 * 2 * 60 / a.bpm  # two 4/4 bars per chord
    buf = [sample(i / SR, bar, a.accent) for i in range(n)]
    peak = max(abs(x) for x in buf) or 1
    fade = lambda i: min(1, i / (SR * 0.6), (n - i) / (SR * 1.8))
    with wave.open(a.output, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(32767 * 0.8 * buf[i] / peak * fade(i))) for i in range(n)))


if __name__ == "__main__":
    main()
