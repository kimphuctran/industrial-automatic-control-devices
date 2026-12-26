# Which conveyor needs an inspection?

**Chapter 10 · Industrial Automatic Control Devices · Kim Phuc Tran**

A conveyor motor draws more current after a shift change. The drive reports the requested speed. A technician suspects a bearing fault. A second technician points to heavier cartons. What evidence would distinguish those explanations, and when would you ask for a new measurement?

This extension to the [illustrated course](../textbook/COURSE.md#10-model-based-monitoring-and-ai-at-the-machine-edge) draws on Le Hoang Nguyen’s ongoing doctorate at GEMTEX, ENSAIT, Université de Lille, *Human-Centered Edge Artificial Intelligence for Trustworthy Predictive Maintenance in Industry 5.0*. Viet Hieu Tran’s [doctoral research](https://sites.google.com/view/kim-phuc-tran/home#h.y5o4yv81cn6g_l) on explainable anomaly detection in manufacturing brings a second question to the same conveyor. When should the monitor learn a new operating pattern, and when might updating it conceal a fault? The Python exercise is a separate teaching simulation. The research dataset is linked below.

## 1. Follow the event from the PLC to the maintenance desk

| Stage | What the student checks | What can go wrong |
|---|---|---|
| Instrumentation | Compare load in kg, encoder speed in rpm, motor current in A and vibration velocity in mm/s RMS. Record the acquisition window and units. | A change of load, sensor bias or a different sampling window alters the apparent baseline. |
| PLC and drive | Align the run permission, drive command and measured speed by source time. Mark stops, starts and steady running separately. | A latched command can outlive movement. An idle conveyor can generate an extreme residual against a running model. |
| Industrial communication | For an OPC UA observation, retain the source timestamp and status. For MQTT/Sparkplug, track the publishing device, session and message order. | A delayed or replayed value may look plausible on the HMI. Check age and gaps before using it. |
| Edge inference | Compute a residual conditional on load and speed. Display individual score contributions, data quality and the threshold version. | An edge node can respond quickly yet apply a threshold from the wrong machine. |
| Maintenance review | Compare the alarm with a second channel, a recent inspection and the production schedule. Record the decision and subsequent evidence. | A convincing explanation can still be wrong. An advisory alarm has no authority to restart the drive or bypass an interlock. |

Sketch two timelines. On the first, place the input scan, logic execution, output update and travel of the actuator. On the second, place the measurement window, network delay, inference, persistence check and operator review. Which delays can shorten an intervention window? Which belong to the PLC response budget? The experiment below measures only the observation-to-alarm sequence in simulated seconds.

## 2. Run an offline transfer experiment

From the repository root, use Python 3.8 or later. No machine connection or third-party package is needed.

```sh
python -m device_labs monitor --out results
python -m extension.edge_conveyors
python -m extension.edge_conveyors --target 2 --persistence 1
python -m extension.edge_conveyors --target 0 --persistence 3
python -m unittest discover -s tests -p test_edge_conveyors.py -v
```

Open the two CSV files for each run in `results/edge`. The [simulator](edge_conveyors.py) generates three machines with current offsets of 0, 0.045 and 0.17 A. Each has 900 healthy calibration windows and a separate 3,600-second replay. The one-second windows are synthetic features. The generator inserts a change of +0.12 A and +0.065 mm/s from 1,250 s up to, but excluding, 1,370 s. The label is used only for evaluation. This disturbance has no assigned physical cause.

For each eligible running window, use the existing course model for current and a simple vibration reference. Here m is load in kg and n is speed in rpm.

```text
expected current   = 0.65 + 0.032 m + 0.004 n
expected vibration = 0.25 + 0.002 n
current term       = ((measured current − expected current) / 0.035)²
vibration term     = ((measured vibration − expected vibration) / 0.025)²
score              = current term + vibration term
```

The denominators are the simulated noise scales. Each term shows exactly how much that channel contributes to the score. The model omits the machine offset deliberately. Ask what would happen if a technician corrected a sensor bias before recalibrating.

A stopped machine, bad quality, non-finite value or age outside 0–2 s clears the consecutive count. Use the nearest-rank 99th percentile of eligible calibration scores. The **source** threshold uses the two other machines. The **local** threshold uses a separate healthy period from the target. Both see precisely the same target replay. A new alarm starts at the kth consecutive exceedance. Count one alarm per uninterrupted run.

## 3. Check the decision by hand

At t = 1,252 s on machine 2, the simulator yields about 7.514 kg, 161.394 rpm, 1.810 A and 0.675 mm/s. Use the unrounded CSV values for calculations. The current and vibration terms are 61.15 and 16.59. Their sum exceeds the local threshold of 52.02. This is the third consecutive exceedance. A technician can now see why current dominates the score and request a load check and an independent vibration measurement.

| Target and persistence | Calibration | Threshold | False alarm starts per eligible healthy hour | Healthy time in alarm | First new alarm after onset |
|---|---|---:|---:|---:|---:|
| 2, k = 3 | Source | 12.48 | 210.94 | 78.83% | 1 s |
| 2, k = 3 | Local | 52.02 | 0 | 0% | 2 s |
| 2, k = 1 | Local | 52.02 | 34.44 | 0.99% | 0 s |
| 0, k = 3 | Source | 48.60 | 0 | 0% | Missed |
| 0, k = 3 | Local | 8.72 | 0 | 0% | 2 s |

Coverage is 3,464/3,600 windows in each replay. Divide false alarm starts by eligible healthy seconds and multiply by 3,600. Count an alarm already active at fault onset separately from a new detection. The first row looks fast, yet the machine spends most healthy operating time in alarm. On target 0 the transferred threshold misses the event entirely. A single event per replay is insufficient to estimate field reliability.

## 4. Move from simulation to research evidence

Use the [public conveyor dataset](https://doi.org/10.57745/OHCU8G) by L. H. Nguyen, K. D. Tran, S. Thomassey and K. P. Tran, Recherche Data Gouv, V1 (2026). It contains three PLC-controlled belt conveyor testbeds sampled at about 100 Hz, with normal recording S00 and fault recordings S01–S14 on each. Check the actual channel dictionary and event annotations before mapping any variable. The simulator does not read these recordings.

1. Choose one testbed for evaluation. Keep complete recordings together. Fit preprocessing and models on the other two. Form windows only after splitting. Rotate the target across the three testbeds.
2. Report direct transfer first. For the adapted comparison, reserve an initial, explicitly healthy block of target S00 for calibration, exclude it from evaluation for both methods and retain a guard interval at least as long as the feature window. Never calibrate on the target fault labels.
3. Compare a local model, a pooled baseline and a federated model that keeps raw recordings on each client. Document the weighting of model updates, communication volume and variation across machines. Keep threshold adaptation separate from model training. The Python exercise implements the threshold comparison only.
4. Compare event recall at a prespecified false-alarm budget. Include missed events, time in alarm and coverage. Report detection delay only where an onset is documented. Without onset annotations, report recording-level results. Measure inference latency and memory separately on the intended edge device.
5. Present a trace to a maintenance reviewer without the fault label. Ask which measurement would change the diagnosis. Record whether the reviewer requests inspection, repeats a measurement or continues observation. Validate the choice against independent evidence.

## 5. Distinguish diagnosis from prognosis

Detection asks whether behaviour changed. Classification asks which known pattern fits it. Prognosis estimates how much useful life remains. A fault recording alone supplies no time-to-failure label. For the prognosis exercise, use a separately documented run-to-failure benchmark and keep entire assets apart across training and evaluation. Explain a deep CNN estimate with SHAP, identify its reference data and ask how the attribution changes with operating regime. Feature contributions describe a prediction and do not establish the failure mechanism.

## 6. When should the detector adapt?

Use `machine2_k3_local.csv` from Section 2. Hide the `injected` column until you have written down your decision. Compare two increases in load, first at 1,140 s and then at 1,260 s. Inspect the preceding ten seconds each time.

| Time (s) | Load (kg) | Current (A) | Vibration (mm/s RMS) | Score | Consecutive exceedances |
|---:|---:|---:|---:|---:|---:|
| 1,140 | 13.929 | 1.910 | 0.596 | 24.97 | 0 |
| 1,252 | 7.514 | 1.810 | 0.675 | 77.74 | 3 |
| 1,260 | 13.505 | 2.048 | 0.643 | 97.00 | 1 |
| 1,262 | 13.822 | 2.022 | 0.656 | 81.41 | 3 |

At 1,140 s the extra load explains much of the higher current. At 1,252 s the motor draws less current, yet its deviation from the expected value at that load is larger. The alarm preceded the second load increase by eight seconds. That increase cannot explain the earlier alarm. The trace alone cannot identify a damaged bearing.

1. **Explain the decision to an operator.** Recalculate the score at 1,140 s and 1,252 s with the unrounded measurements. Explain why the detector waits until 1,262 s to start another alarm, even though the score at 1,260 s is higher. Which independent measurement would help you distinguish a sensor error from a change in the machine?
2. **Decide when to update.** A scheduled load change is an observed operating condition. It does not by itself establish concept drift. Sketch a comparison between a model that updates after every window and one that holds its last verified baseline while an alert is investigated. Specify what independent evidence would allow updates to resume. Test both on a separate, verified change in normal operation and on a persistent disturbance.
3. **Design a learning experiment.** Viet Hieu Tran studies deep reinforcement learning and lightweight federated learning. For an offline policy, list the observations available before each decision, the costs of a missed event, a false alert and a new measurement, and the actions available to a reviewer. Compare this policy with the three-window rule on held-out runs. For a federated experiment, specify which model updates leave each machine, count the bytes sent per round and report missed events and false alarms separately for each machine.

The final two tasks are experimental designs. The supplied simulator uses fixed thresholds and implements neither a learned policy nor federated training. The table reports only the classroom simulation.

### Research readings

- [Human-centred edge AI for smart factories](https://doi.org/10.1007/978-3-031-71495-5_5) — identify who can question a recommendation and what evidence is available at the machine.
- [Rolling-bearing diagnosis using vibration signals](https://raids.eai-conferences.org/2026/accepted-papers/) — locate the Nguyen et al. contribution and distinguish fault detection from fault classification.
- [Deep CNN for remaining useful life prediction with SHAP](https://doi.org/10.1007/978-3-032-14055-5_12) — decide which additional evidence would support an intervention.
- V. H. Tran, D. H. Nguyen, K. D. Tran, S. Thomassey and K. P. Tran (2026). [Anomaly and Novelty Detection in Non-Stationary Time Series: Deep, Hybrid, and Federated Perspectives](https://doi.org/10.1007/978-3-032-13657-2_9), Springer, pp. 177–198. Identify which changes in a production line could invalidate an earlier baseline.

**Submission.** Provide a timestamped trace, one hand calculation, a comparison table with denominators and a short maintenance note. Award two points each for signal alignment, reproducibility, separation of calibration and evaluation, interpretation of missed and false alarms, and a defensible decision with a stated uncertainty.
