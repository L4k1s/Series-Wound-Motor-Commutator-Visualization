# Series-Wound Motor Commutator Visualization

This project provides a visualization of the commutation process in a series-wound motor (Reihenschlussmotor), implemented using Python and Manim.

The animation illustrates the magnetic field in the commutator under either DC or AC operation, with a focus on explaining the origin of commutator sparking (brush arcing / Bürstenfeuer).

In particular, the visualization highlights why commutator machines exhibit problematic behavior under AC supply. This effect historically influenced the electrification of early railway systems in Central Europe, which used a reduced frequency of 16⅔ Hz to mitigate commutation issues.

---

## References

The visualization is based on the technical explanations and diagrams from:

> Hering, Martin, Gutekunst, Kempkes:
> *Elektrotechnik und Elektronik für Maschinenbauer*,
> 4th edition, Springer Vieweg, Berlin, 2018, p. 316 ff.

---

## Example

![AC commutator visualization](SeriesWoundMotorAC_Demo.gif)
---

## Features

* Visualization of commutator segment movement (unrolled representation)
* Comparison of DC vs AC current behavior
* Dynamic display of:

  * magnetic field direction
  * commutation process
* Adjustable simulation parameters

---

## Usage

The animation can be generated using Manim:

```bash
manim -pql series_wound_motor.py SeriesWoundMotor
```

Simulation behavior can be modified via parameters in the script (e.g. frequency, time window, resolution).

---

## Requirements

* Python 3.13
* Manim 0.20.1
* MiKTeX 25.12

---

## Notes

This visualization is intended for educational purposes, especially for explaining commutation phenomena in electrical machines.
