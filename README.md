# Fixed-point notch filter

**Embedded DSP** · C99 + Python · Compiled C with synthetic inputs

## How deep is a digital notch after integer rounding?

The compiled C filter gave -58.35 dB gain at 50 Hz and -0.09 dB at 30 Hz. Q2.14 coefficients were [15797, -25561, 15797, -25449, 15099].

![Fixed-point notch filter simulation results](results/plot.svg)

[Plot data](results/samples.csv) · [Implementation](lab.py) · [3 automated tests](test_lab.py)

## How the experiment works

Place zeros at ±50 Hz on the unit circle and poles at the same angles with a smaller radius. Normalize DC gain and quantize coefficients to signed Q2.14. A C99 routine processes one int16 sample per call with a 64-bit accumulator and saturating output. Sweep sine tones in 1 Hz steps and measure the last second of each five-second run.

## Reproduce the result

Use Python 3.11 or 3.12 in a virtual environment. On Linux or WSL, install a C99 compiler available as `cc`. The driver builds [notch.c](notch.c) in a temporary directory and loads it with ctypes. The streaming interface is in [notch.h](notch.h). From the repository root, run the following commands.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python lab.py
```

The driver writes the plot, CSV and summary to `results/`. Each run replaces the preceding outputs. To restore the figure above, run `python lab.py` with no arguments.

## Change one parameter

Move the poles toward the unit circle. Compare notch width, residual output and settling time.

```sh
python lab.py --radius 0.99
```

**Comparison run**  
The compiled C filter gave -45.55 dB gain at 50 Hz and -0.01 dB at 30 Hz. Q2.14 coefficients were [16224, -26252, 16224, -26245, 16058].

## Design question

**Why widen the products?**  
Five signed products may exceed a 32-bit sum even when each product fits. Saturating after rounding keeps large outputs from wrapping.

## Limits

The floating curve is analytic. The C curve uses simulated 15,000-count peak tones. Results depend on amplitude, rounding and settling time. Timing and memory on a microcontroller are unmeasured.

---

[Browse the ECE collection](https://github.com/Suryagnik414#ece-lab-collection) · [Suryagnik Roy](https://suryagnik414.github.io/)
