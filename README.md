# Industrial Automatic Control Devices

Kim Phuc Tran · Python laboratory companion to the English textbook.

[Read the complete English textbook (PDF)](textbook/Industrial_Automatic_Control_Devices.pdf) · [Explore the illustrated guide to all twelve chapters](textbook/COURSE.md)

## Teaching and publication history

| Year | Milestone |
|---|---|
| 2012 | Kim Phuc Tran wrote the original course manuscript for *Thiết bị điều khiển tự động công nghiệp* (Industrial Automatic Control Devices). |
| 2013 | He taught the course at Dong A University in Da Nang, Vietnam. |
| 2026 | He revised and completed the English textbook. This edition includes illustrated device studies, four Python laboratories and a virtual commissioning project. |

[Teaching profile of Kim Phuc Tran](https://sites.google.com/view/kim-phuc-tran#h.4tq8yq7n190f)

Follow a product through a simulated weighing conveyor. Convert a transmitter current to kilograms, reconstruct a PLC scan from its trace, compare two drive responses, and separate a motor-current alarm from an unusable measurement. A commissioning exercise brings the scale, drive and diverter together. The experiments use synthetic signals and run offline.

**Laboratory guides** · [English](guides/en.md) · [Français](guides/fr.md) · [Nederlands](guides/nl.md) · [Tiếng Việt](guides/vi.md)

## Run a first experiment

Open a terminal in the directory containing this README. Use Python 3.8 or later. Each command uses only the standard library. If your interpreter is named `python3` or `py`, substitute that name.

```sh
python -m device_labs all --out results
python -m unittest discover -s tests -v
```

Open `results/summary.json` for the scores and the five CSV files for the underlying traces. Decimal points and comma delimiters follow the English CSV convention. Running one experiment writes its own CSV and `<experiment>_summary.json`. Use a separate output directory for each variant to retain both traces.

| Experiment | First question | Baseline checkpoint |
|---|---|---|
| [Calibration](device_labs/calibration.py) | Does the scale satisfy a 0.05 kg error limit at unseen masses? | Maximum corrected error 0.01011 kg |
| [Sequence](device_labs/sequence.py) | Which scan withdrew the run permission, and what restored it? | Stale frame at 110 ms, READY at 180 ms |
| [Speed](device_labs/speed.py) | How long does the drive recover after an unattainable request? | 1.45 s with conditional integration, 3.20 s with plain PI |
| [Monitor](device_labs/monitor.py) | How many fault samples are observable, and how many raise an alarm? | 14/17 eligible fault samples, 0/47 false-positive healthy samples |
| [Capstone](device_labs/capstone.py) | Does stale feedback interrupt an ongoing diversion and inhibit uncommanded restart? | Three completed diversions normally, two under the age challenge |

Each guide gives a perturbation, its expected result and an interpretation question. A passed model test is evidence about the simulated logic and parameters used in the exercise. All outputs are files on the local computer.
