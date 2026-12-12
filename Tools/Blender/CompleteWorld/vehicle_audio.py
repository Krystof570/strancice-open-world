"""Generate repeatable, seamlessly periodic prototype sounds for the fictional Lípa 1.6."""
import argparse
import json
from pathlib import Path
import wave

import numpy as np

RATE = 48000
LENGTH = 2.4
N = int(RATE * LENGTH)
FREQ = np.fft.rfftfreq(N, 1 / RATE)


def periodic_noise(rng, low, high):
    bins = np.fft.rfft(rng.standard_normal(N))
    filter_shape = (1 - np.exp(-(FREQ / low) ** 2)) * np.exp(-(FREQ / high) ** 2)
    result = np.fft.irfft(bins * filter_shape, n=N)
    return result / result.std()


def engine(rng, rpm, load, cabin):
    # Four cylinders, four-stroke. Circular frequency bins keep the full buffer periodic.
    shaft_bin = round(rpm / 60 * LENGTH)
    t = np.arange(N) * (2 * np.pi / N)
    shaft = shaft_bin * t
    firing = 2 * shaft
    modulation = .99 + .008 * np.sin(7 * t) + .002 * np.sin(13 * t)
    signal = np.sin(firing - .4) * .63
    for harmonic in range(2, 20):
        pressure = (1 + load * .55) * np.exp(-harmonic / (4.1 + load * 2.7)) / harmonic
        signal += pressure * np.sin(firing * harmonic + rng.uniform(-np.pi, np.pi))
    signal += .119 * np.sin(shaft + .4) + .055 * np.sin(shaft / 2) if shaft_bin % 2 == 0 else .119 * np.sin(shaft + .4)
    signal *= modulation
    signal += periodic_noise(rng, 38, 720 if cabin else 1500) * (.026 + .052 * load) * (1 + .21 * np.cos(firing))
    if cabin:
        attenuation = 1 / (1 + (FREQ / 210) ** 2) ** .68
        signal = np.fft.irfft(np.fft.rfft(signal) * attenuation)
    return signal, shaft_bin * 60 / LENGTH


def tire(rng, surface):
    high, low, bite = {"asphalt": (1850, 75, .045), "wet": (3550, 147, .09),
                       "gravel": (2150, 103, .23)}[surface]
    noise = periodic_noise(rng, low, high)
    t = np.arange(N) * 2 * np.pi / N
    noise *= .91 + .052 * np.sin(3 * t + .1) + .03 * np.cos(7 * t)
    if surface == "gravel":
        impacts = np.zeros(N)
        hit = np.arange(460) / RATE
        scatter = np.exp(-hit * 366) * np.sin(hit * 2 * np.pi * 630)
        for start in rng.integers(0, N, 43):
            impacts[(start + np.arange(len(hit))) % N] += scatter * rng.uniform(.25, .97)
        noise += 2.5 * impacts
    noise += bite * periodic_noise(rng, 32, 155)
    return noise


def wav(path, samples, peak):
    samples = np.rint(samples / max(abs(samples)) * peak * ((1 << 23) - 1)).astype(np.int32)
    packed = np.column_stack([(samples >> s) & 255 for s in (0, 8, 16)]).astype(np.uint8)
    with wave.open(str(path), "wb") as file:
        file.setparams((1, 3, RATE, N, "NONE", "not compressed"))
        file.writeframes(packed.tobytes())
    with wave.open(str(path), "rb") as file:
        assert (file.getnframes(), file.getframerate(), file.getsampwidth(), file.getnchannels()) == (N, RATE, 3, 1)
    diffs = np.abs(np.diff(samples.astype(np.float64)))
    ratio = abs(int(samples[0]) - int(samples[-1])) / max(1, float(np.quantile(diffs, .99)))
    assert ratio < 1.0, (path, ratio)
    return round(ratio, 4)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(16)
    clips = []
    for name, rpm, load, cabin, peak in [
        ("Engine_Idle", 825, .15, False, .35), ("Engine_Low_Load", 1700, .38, False, .45),
        ("Engine_Mid_Load", 3025, .61, False, .53), ("Engine_High_Load", 4925, .91, False, .59),
        ("Engine_Cabin", 2725, .51, True, .35),
    ]:
        signal, actual_rpm = engine(rng, rpm, load, cabin)
        filename = f"Lipa_{name}.wav"
        seam = wav(args.out / filename, signal, peak)
        clips.append({"file": filename, "rpm": actual_rpm, "load": load, "cabin": cabin, "seam_ratio": seam})
    for surface in ("asphalt", "wet", "gravel"):
        filename = f"Lipa_Tire_{surface.title()}.wav"
        seam = wav(args.out / filename, tire(rng, surface), .31)
        clips.append({"file": filename, "speed_km_h_reference": 65, "surface": surface, "seam_ratio": seam})
    data = {"source": "Original procedural prototype for the fictional Lípa 1.6. No external samples.",
            "format": "PCM WAV mono 48000 Hz 24 bit", "duration_s": LENGTH, "loop_samples": [0, N],
            "integration": "Blend engine layers by RPM and load; crossfade tire layers by physical surface. Keep existing gameplay audio until UE import and audition.",
            "clips": clips}
    (args.out / "audio.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"PASS {len(clips)} WAV files: PCM shape, exact period, seam below adjacent-difference P99")


if __name__ == "__main__":
    main()
