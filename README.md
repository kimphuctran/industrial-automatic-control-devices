# Industrial Automatic Control Devices

Kim Phuc Tran · Python laboratory companion to the English textbook.

[Read the English textbook online](https://cdn.jsdelivr.net/gh/kimphuctran/industrial-automatic-control-devices@4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Download the PDF](https://raw.githubusercontent.com/kimphuctran/industrial-automatic-control-devices/4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Explore the illustrated chapters and appendices](textbook/COURSE.md) · [Download the editable LaTeX book](https://raw.githubusercontent.com/kimphuctran/industrial-automatic-control-devices/4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Control_Devices_Springer_LaTeX.zip)

[Software credits for references 73, 75, 77 and 78](textbook/COURSE.md#software-credits)

## Teaching

From 2009 to 2018, I taught the following courses at Phan Chau Trinh University (PCT) and Dong A University (UDA).

- Engineering Mathematics
- Circuit Theory
- Automatic Control Theory
- Industrial Automatic Control Devices
- Digital Signal Processing and Telecommunications (including information theory)

## Textbook history

| Year | Milestone |
|---|---|
| 2012 | I wrote the first draft of *Thiết bị điều khiển tự động công nghiệp* (Industrial Automatic Control Devices). |
| 2013 | I taught the course. |
| 2014–2018 | I revised and completed the core teaching materials. |
| 2026 | I updated the examples and references, edited the English text and published this edition. |

The 166-page English edition includes a survey of connected devices and new industrial AI exercises. Its 13 chapters and four appendices contain 31 figures, four Python laboratories and a virtual commissioning project. The book uses the Springer Nature `SNmono` LaTeX class and measures 170 × 244 mm.

[Teaching profile of Kim Phuc Tran](https://sites.google.com/view/kim-phuc-tran#h.4tq8yq7n190f)

Follow a product through a simulated weighing conveyor. Convert a transmitter current to kilograms, reconstruct a PLC scan from its trace, compare two drive responses, and separate a motor-current alarm from an unusable measurement. A commissioning exercise brings the scale, drive and diverter together. The experiments use synthetic signals and run offline.

**Laboratory guides** · [English](guides/en.md) · [Français](guides/fr.md) · [Nederlands](guides/nl.md) · [Tiếng Việt](guides/vi.md)

Chapter 9 follows a field measurement through IO-Link, OPC UA and MQTT/Sparkplug to the industrial data consumer. Its TSN example sizes an egress window and checks the physical timing budget. Appendix B examines PLC migration, standby transfer and historian recovery under load. [Read the IIoT section](textbook/COURSE.md#9-field-instrumentation-and-the-industrial-internet-of-things) · [Work through the PLC deployment exercises](textbook/COURSE.md#appendix-b-the-deployment-of-a-plc)

The [standalone Appendix B deployment exercise](extension/README.md) simulates standby handover and telemetry backlog clearance with adjustable delays and rates.

Chapter 13 replays what a maintenance adviser could know before a filter inspection. Appendix C maps 35 device families to the physical quantities, confounders and independent checks students can investigate. Appendix D compares two textile inspection rules across two sites and accounts for uncertain cases that exceed a review budget. [Chapter 13 replay](atlas/replay.py) · [Search the offline device atlas in four languages](atlas/index.html) · [Device inventory (CSV)](atlas/devices.csv) · [Textile decision audit](extension/industrial_ai.py) · [Textile exercise and baseline](extension/INDUSTRIAL_AI.md)

Chapters 2 and 5 follow the same temperature reading from a Pt100 reference and a 4–20 mA transmitter to memory and a PLC task. The [sensor-to-CPU practical](extension/SENSOR_TO_CPU.md) lets students reproduce the conversion, change byte order and replay a late sample.

In the [camera-guided picking exercise](extension/VISION_PICK.md), a camera reports the correct part identity, yet a gripper closes upstream. Two belt speeds help distinguish a fixed calibration offset from belt travel during the exposure-to-closure interval.

In [Programming a PLC with Python and C++](extension/plc_programming/README.md), students program a checkweigher that reports one decision per carton. Replay a common trace with Python and C++, map the controller to a Revolution Pi or Arduino Opta, and compare the scan logic with IEC Structured Text.

## Predictive maintenance on three PLC-controlled conveyors

[Chapter 10 case and Python exercise](extension/EDGE.md) · [Research dataset](https://doi.org/10.57745/OHCU8G) by Le Hoang Nguyen, Kim Duc Tran, Sebastien Thomassey and Kim Phuc Tran

Le Hoang Nguyen’s doctoral research at GEMTEX connects the conveyor practical to human-centred edge AI. When the motor draws more current, which evidence would justify an inspection? Compare thresholds across machines, explain a vibration and current alarm, and measure false alarms and delay. The offline exercise uses simulated data. A separate assignment uses the published recordings.

Viet Hieu Tran’s doctoral research adds a second question. [When should a detector adapt to a change in production?](extension/EDGE.md#6-when-should-the-detector-adapt) In the same replay, a higher motor current raises no alarm while a lower one triggers an alert. Reconstruct the two decisions and decide what evidence an operator would need before updating the baseline.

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

## Project history

My work on industrial monitoring in 2016–2023 gave me a way to extend the course I first taught in 2013. For the 2026 English edition, I developed practical exercises in which students use a conveyor simulation to distinguish a motor-current alarm from an unusable reading.

— Kim Phuc Tran
