#!/usr/bin/env python3
# SPDX-FileCopyrightText: Simon A. F. Lund <os@safl.dk>
#
# SPDX-License-Identifier: BSD-3-Clause

"""Write smashbox's spoken letters and numbers with the Piper text-to-speech
engine, as a stand-in until they are recorded by a person.

Each item in ``WORDS`` becomes ``OUTDIR/<item>.wav``, the Danish word for it
spoken by the Piper voice MODEL, its silence trimmed and its peak set to
``PEAK``. ``WORDS`` also lists what to say when recording the files by hand.

    make_voice.py --model da_DK-talesyntese-medium.onnx [--piper piper] OUTDIR

The Danish Piper voice was finetuned from a voice trained on recordings
under a research licence, so its output is not committed: OUTDIR is
normally ``apps/smashbox/assets/sounds/voice``, which .gitignore excludes.
"""

from __future__ import annotations

import argparse
import io
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

# Item as smashbox shows it -> the Danish word spoken for it. The letters
# are said by their Danish names.
WORDS = {
    "A": "a", "B": "be", "C": "se", "D": "de", "E": "e", "F": "æf",
    "G": "ge", "H": "hå", "I": "i", "J": "jod", "K": "kå", "L": "æl",
    "M": "æm", "N": "æn", "O": "o", "P": "pe", "Q": "ku", "R": "ær",
    "S": "æs", "T": "te", "U": "u", "V": "ve", "W": "dobbelt-ve",
    "X": "æks", "Y": "y", "Z": "sæt",
    "0": "nul", "1": "en", "2": "to", "3": "tre", "4": "fire", "5": "fem",
    "6": "seks", "7": "syv", "8": "otte", "9": "ni", "10": "ti",
    "11": "elleve", "12": "tolv", "13": "tretten", "14": "fjorten",
    "15": "femten", "16": "seksten", "17": "sytten", "18": "atten",
    "19": "nitten", "20": "tyve", "21": "enogtyve", "22": "toogtyve",
    "23": "treogtyve", "24": "fireogtyve", "25": "femogtyve",
    "26": "seksogtyve", "27": "syvogtyve", "28": "otteogtyve",
    "29": "niogtyve", "30": "tredive",
}

PEAK = 0.7            # of full scale
SILENCE = 0.02        # of the peak; quieter stretches count as silence
GAP_SECS = 0.2        # silence that separates the word from a click or breath
FRAME_SECS = 0.01
EDGE_SECS = 0.01      # kept before and after the sound


def trim_and_normalize(samples: np.ndarray, rate: int) -> np.ndarray:
    """Keep the sound around the loudest sample, up to GAP_SECS of silence on
    either side, plus EDGE_SECS, and scale the peak to PEAK. A click or breath
    further from the word than GAP_SECS is cut with the silence. Takes and
    returns float samples."""
    peak = np.abs(samples).max()
    if peak == 0:
        return samples
    frame = max(int(FRAME_SECS * rate), 1)
    count = -(-len(samples) // frame)
    padded = np.zeros(count * frame)
    padded[:len(samples)] = np.abs(samples)
    loud = padded.reshape(count, frame).max(axis=1) >= SILENCE * peak
    gap = max(int(GAP_SECS / FRAME_SECS), 1)
    first = last = int(np.argmax(np.abs(samples))) // frame
    while True:
        before = np.flatnonzero(loud[max(first - gap, 0):first])
        after = np.flatnonzero(loud[last + 1:last + 1 + gap])
        if not before.size and not after.size:
            break
        if before.size:
            first = max(first - gap, 0) + int(before[0])
        if after.size:
            last = last + 1 + int(after[-1])
    edge = int(EDGE_SECS * rate)
    start = max(first * frame - edge, 0)
    end = min((last + 1) * frame + edge, len(samples))
    return samples[start:end] * (PEAK / peak)


def read_wav(data: bytes) -> tuple[np.ndarray, int]:
    with wave.open(io.BytesIO(data)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError("expected 16-bit mono WAV")
        frames = w.readframes(w.getnframes())
        return np.frombuffer(frames, np.int16) / 32768.0, w.getframerate()


def write_wav(path: Path, samples: np.ndarray, rate: int):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((samples * 32767).astype(np.int16).tobytes())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Write smashbox's spoken letters and numbers with Piper.")
    ap.add_argument("--model", required=True, help="the Piper voice, .onnx")
    ap.add_argument("--piper", default="piper", help="the piper command")
    ap.add_argument("outdir", type=Path)
    args = ap.parse_args(argv)

    args.outdir.mkdir(parents=True, exist_ok=True)
    for item, word in WORDS.items():
        wav = subprocess.run([args.piper, "-m", args.model, "-f", "-"],
                             input=word.encode(), capture_output=True,
                             check=True).stdout
        samples, rate = read_wav(wav)
        path = args.outdir / f"{item.lower()}.wav"
        write_wav(path, trim_and_normalize(samples, rate), rate)
        print(f"{path}: {word}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
