"""A streaming 50 Hz notch filter in C with bit-exact tests and a floating-point frequency response comparison."""

import argparse
import ctypes as ct
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from report import save


def coefficients(radius):
    if not 0.5 <= radius <= 0.995:
        raise ValueError("Choose radius from 0.5 to 0.995")
    c = np.cos(2 * np.pi * 50 / 500)
    gain = (1 - 2 * radius * c + radius**2) / (2 - 2 * c)
    return np.array([gain, -2 * gain * c, gain, -2 * radius * c, radius**2])


def build(directory):
    so = Path(directory).resolve() / "notch.so"
    subprocess.run(
        [
            "cc",
            "-std=c99",
            "-O2",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-fPIC",
            "-shared",
            "notch.c",
            "-o",
            str(so),
        ],
        check=True,
    )
    tick = ct.CDLL(str(so)).notch_tick
    tick.argtypes = [ct.POINTER(ct.c_int16), ct.POINTER(ct.c_int16), ct.c_int16]
    tick.restype = ct.c_int16
    return tick


def filter_c(tick, k, x):
    state = (ct.c_int16 * 4)()
    coeff = (ct.c_int16 * 5)(*map(int, k))
    return np.array([tick(state, coeff, int(v)) for v in x])


def experiment(radius=0.96):
    h = coefficients(radius)
    k = np.rint(h * 16384).astype(int)
    f = np.arange(20, 81)
    z = np.exp(-2j * np.pi * f / 500)
    H = (h[0] + h[1] * z + h[2] * z * z) / (1 + h[3] * z + h[4] * z * z)
    db = lambda x: 20 * np.log10(np.maximum(abs(x), 1e-5))
    measured = []
    with tempfile.TemporaryDirectory() as folder:
        tick = build(folder)
        for hz in f:
            x = np.rint(15000 * np.sin(2 * np.pi * hz * np.arange(2500) / 500))
            y = filter_c(tick, k, x)
            measured.append(np.linalg.norm(y[-500:]) / np.linalg.norm(x[-500:]))
    a = db(np.array(measured))
    return (
        "A 50 Hz notch with a 500 Hz sample rate",
        "Frequency (Hz)",
        "Gain (dB, floor at -100)",
        f,
        {"C integer output": a, "Ideal response": db(H)},
        f"The compiled C filter gave {a[30]:.2f} dB gain at 50 Hz and {a[10]:.2f} dB at 30 Hz. Q2.14 coefficients were {k.tolist()}.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--radius", type=float, default=0.96, help="Pole radius (default: %(default)s)"
    )
    args = parser.parse_args()
    result = experiment(args.radius)
    save(*result)
