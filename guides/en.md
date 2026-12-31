# Laboratory guide

[English](en.md) · [Français](fr.md) · [Nederlands](nl.md) · [Tiếng Việt](vi.md)

## Course history

Kim Phuc Tran wrote the first draft in **2012** and taught the course in **2013**. He revised and completed the core teaching materials between **2014 and 2018**. In **2026**, he updated the examples and references, edited the English text and published this edition. The survey of connected devices and the industrial AI exercises are new to the 2026 edition. The Python laboratories in this repository accompany the book.

[Read the English textbook online](https://cdn.jsdelivr.net/gh/kimphuctran/industrial-automatic-control-devices@4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Download the PDF](https://raw.githubusercontent.com/kimphuctran/industrial-automatic-control-devices/4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Illustrated course guide](../textbook/COURSE.md)

Run `python -m device_labs all --out results` in the repository root. Read each CSV as a time trace, except the calibration CSV, where a row corresponds to one reference mass. For each experiment submit one annotated excerpt, a predicted change, the result, and one limitation of the evidence. All timing, tolerance and acceptance limits below are exercise specifications.

## 1. Can the scale release a product?

A 0–20 kg transmitter has a nominal output of 4–20 mA. At five reference masses from 0 to 20 kg the synthetic standard gives a line with a small zero and span error. Fit current as a function of mass, then invert the fit for production measurements. A fit in the opposite direction makes a different assumption about where measurement error acts.

Read `calibration.csv`. At each of the four independent check masses (2, 7, 13 and 18 kg), compare nominal and corrected indications with the reference. Calculate maximum absolute error by hand from those four rows. The nominal indication reaches 0.1375 kg error; the corrected indication reaches 0.01011 kg. The acceptance limit is 0.05 kg.

```sh
python -m device_labs calibration --span-shift-pct 1 --out results/drift
```

This changes the slope after the original calibration. The maximum corrected error becomes 0.16989 kg. Which mass sets the limit? Explain why repeating the fit on the original five points would miss the change. These four validation points cannot establish full-range uncertainty or reveal hysteresis.

## 2. Follow the diverter over individual scans

An energized solenoid extends a spring-return cylinder. The controller reads its home and extended switches, samples the start, reset and part signals, computes one state transition and writes its command. Each row of `sequence.csv` contains inputs and the **resulting** state and command. Loss of the ordinary process permit, contradictory end switches or an invalid input packet sends the process state to HOLD. Power-up begins in HOLD. With healthy inputs and home confirmed, a reset edge leads to STOPPED and a later start edge leads to READY.

```sh
python -m device_labs sequence --scenario nominal --out results/nominal
python -m device_labs sequence --scenario jam --out results/jam
```

Under nominal travel, a part at 40 ms commands extension. At 60 ms the end switch causes retraction, then the home switch closes at 90 ms. In the jam trace, extension feedback never arrives during the 80 ms deadline. Find the first scan with no extend command after the jam and identify the cause. The default experiment injects an old packet at 110 ms in READY. Check why fresh inputs at 120 ms do not restart the process and why READY only returns at 180 ms. The two switches are independent feedback inputs in these traces.

## 3. Drive saturation and stored integral action

The simulated motor reaches 240 rpm at full drive. A 0.60 s time constant governs speed; the controller samples every 0.05 s. The command steps from 140 to 320 rpm at 2 s and falls to 120 rpm at 5 s. Both PI designs use proportional gain 0.008 duty/rpm and integral gain 0.025 duty/(rpm·s). The conditional design freezes an integral update when it would push an already excessive demand farther past a limit.

Use `speed.csv`. At 5 s compare the two integral terms and drive duties. The CSV stores the speed before the controller step and after the plant response. The recovery score sums end-of-step absolute speed errors times 0.05 s from 5 to 12 s. Settling is the time to the first end-of-step sample after which every remaining sample is within 3 rpm. Conditional integration yields 26.81 rpm·s and 1.45 s; plain PI yields 301.64 rpm·s and 3.20 s.

```sh
python -m device_labs speed --high-rpm 180 --out results/reachable
```

Both designs now settle in 1.20 s. Compare the duration of saturation in both experiments and explain the change. What additional data would this model need to estimate actual motor current?

## 4. Separate data quality from condition

A simple motor-current reference model predicts amperes from load in kg and speed in rpm. Its coefficients are given. Calibrate only the residual limit using the maximum absolute residual in the first 20 healthy samples plus 0.06 A. The 70 later arrivals form the evaluation set. An injected 0.50 A shift is active at source times from 50 through 69 s. A condition alarm needs two consecutive eligible samples above the 0.09499 A limit in absolute value. A bad quality flag, future timestamp or age above the configured limit makes the frame ineligible and clears the consecutive count.

Inspect `monitor.csv` from 49 through 58 s. Distinguish the first alert at 51 s, the stale readings at 54 and 55 s, and the fresh sample at 56 s. Report coverage (64/70), alarms on eligible fault samples (14/17) and false alerts on eligible healthy samples (0/47). The six excluded samples produce quality alarms. Explain how excluding them changes the meaning of the fraction and why the single synthetic episode gives no estimate of field reliability.

```sh
python -m device_labs monitor --age-limit-s 5 --out results/age5
```

Coverage rises to 67/70. A frame stamped in the future and two frames with bad source quality still fail. Justify a freshness limit from a process timescale before recommending a value.

## 5. Commission the complete cell

In `capstone.csv` the integrated simulator runs two cases with 10 ms scans. The drive targets 140 rpm. A scale reading above 12 kg requests diversion when a part arrives within ±3 rpm of target. Simulated items have masses 8, 14, 16 and 17.5 kg. Each scan reads the cylinder switches, writes the valve command and advances cylinder travel. Compare the two cases at 4200, 4210, 4500 and 4600 ms.

In the baseline the gate completes three diversions. In the age challenge a 40 ms-old position frame arrives during the third item's extension. The controller removes the command in that scan, stays in HOLD as fresh frames return, accepts reset at 4500 ms and starts only on the later start edge at 4600 ms. Two diversions complete. Record the interrupted part as an unresolved disposition. The trace establishes the cylinder command and switch sequence, not the physical destination of a real product.

```sh
python -m device_labs capstone --fault-age-ms 30 --out results/boundary
```

The simulator accepts frames of age ≤30 ms. The challenge now fails to demonstrate a stale trip, while the nominal case still passes. Produce an acceptance sheet with one row per requirement, citing time, signal and expected observation. Include one proposal for independent product-exit evidence. Score the submission out of 10: 2 points for units and calibration, 2 for scan chronology, 2 for drive recovery, 2 for data-quality denominators and 2 for reproducible commissioning evidence.

## From the PLC to predictive maintenance

In the [Chapter 10 extension](../extension/EDGE.md), Le Hoang Nguyen’s ongoing doctoral research motivates a practical question. Will an alarm calibrated on two conveyors transfer to a third? Compare the source and local thresholds, count false alarm starts per eligible healthy hour and explain the current and vibration terms at 1,252 s. Repeat with target 0 and identify the missed event.

The [second case](../extension/EDGE.md#6-when-should-the-detector-adapt) draws on Viet Hieu Tran’s research. Why does 1.910 A at 1,140 s raise no alarm when 1.810 A at 1,252 s does? Compare the loads and vibrations. Explain what you would check before updating the reference model.

```sh
python -m extension.edge_conveyors
python -m extension.edge_conveyors --target 0
```

The CSV files contain simulated values. Use the [three-testbed dataset](https://doi.org/10.57745/OHCU8G) by Le Hoang Nguyen, Kim Duc Tran, Sebastien Thomassey and Kim Phuc Tran for the separate research exercise.

## Device atlas and industrial AI extensions

The English edition has 13 chapters, four appendices and 31 figures. Choose two of the [35 device families](../atlas/devices.csv) and describe the independent check needed at each. Run `python atlas/replay.py` to reconstruct three decisions on one filter, then `python extension/industrial_ai.py --out results/industrial_ai` to compare two textile inspection rules by site. Connect the decision audit to threshold transfer across three machines. [Filter replay](../atlas/replay.py) · [Textile walkthrough](../extension/INDUSTRIAL_AI.md) · [Three-conveyor study](../extension/EDGE.md)

[Search the offline atlas](../atlas/index.html)

[Camera-guided picking: calibration, belt travel and jaw timing](../extension/VISION_PICK.md)

## Program a PLC with Python and C++

Read the scan at 70 ms. The carton weighs exactly 1 kg, yet its quality bit is clear. Predict the event, then replay all fourteen rows. Open the Revolution Pi adapter to see where Python receives its input image and the Arduino Opta sketch to see how C++ drives the two indicator LEDs.

[Program a PLC with Python and C++](../extension/plc_programming/README.md)
