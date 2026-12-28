# From a temperature probe to a PLC task

Use Chapters 2 and 5 together. The contact reference, the 4–20 mA transmitter and the CPU answer different questions about the temperature of a moving textile web. Start with the numerical model, then examine what each bench test can establish.

```mermaid
flowchart TD
  A["Reference bath and Pt100"] --> B["Transmitter, 4–20 mA"]
  C["Calibrated current source"] --> D["Shunt and ADC"]
  B --> D
  D --> E["Frame with time and status"]
  F["Recorded test frame"] --> G["PLC input image"]
  E --> G
  G --> H["Periodic task"]
```

| Test | What to predict before running it |
|---|---|
| Two-wire Pt100 with two 0.8 Ω leads | The linearized indication rises by 4.16 °C. Which reference test would expose the offset? |
| 62.5 °C on the 0–100 °C teaching transmitter | Predict the current, shunt voltage and big-endian word. Explain why the decoded sensor value can have more digits than the reference accuracy warrants. |
| Frame acquired at 12 ms and received at 16 ms | A 20 ms snapshot sees an 8 ms old observation. An output transfer at 24 ms uses a 12 ms old observation. |
| Same frame received at 21 ms | At 20 ms it has not arrived. At 30 ms its acquisition age exceeds the assumed 9 ms limit. |
| Bearing vibration at 780 Hz sampled at 1 kHz | A peak at 220 Hz has two possible origins. Specify an acquisition that distinguishes them. |

Run these commands from the repository root with Python 3.8 or later.

```sh
python extension/sensor_to_cpu.py
python -m unittest discover -s tests -p test_sensor_to_cpu.py
```

For the baseline, 14 mA gives 3.50 V and the two bytes B3 33. Reading those bytes as a signed integer gives −19661. Change only the byte order, then change only the arrival time. In the first experiment the value changes; in the second the set of decisions allowed to use the value changes. For an edge-monitoring study, keep the acquisition time, arrival time, status and calibration identifier with each sample.
