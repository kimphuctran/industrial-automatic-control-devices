# When the camera finds the part and the gripper misses

An overhead camera estimates the centre of a small part on a conveyor. The controller transforms this estimate into robot coordinates. Between exposure and jaw closure at the pick plane, the part moves. Which measurements would distinguish a calibration error from late jaw closure?

This one-axis simulation uses synthetic dimensions and times. It runs offline with the Python standard library. The gripper centre is assumed to follow the commanded horizontal position exactly. It is the interval from exposure midpoint to jaw closure at the pick plane that matters, including processing, transport, waiting for the task, motion and jaw closure.

![Object centre moves from 100 to 121 mm over 70 ms. At jaw closure the raw, motion-corrected and fully corrected commands are 102, 123 and 121 mm. The tolerance zone is 118 to 124 mm.](figures/vision_pick.png)

## Reconstruct the baseline

At the 80 ms exposure midpoint, the true centre is 100 mm in the robot base frame. A stationary calibration trial measured a camera offset of +2 mm along the belt. The camera therefore reports 102 mm. The observed grasp instant (jaw closure at the pick plane) is 150 ms. This timestamp exists even when the jaws close on air. At 0.30 m/s the object moves 21 mm in 70 ms, placing its centre at 121 mm. Positive error means the commanded centre lies ahead of the object.

| Command rule | Command at jaw closure | Command minus true centre | Within ±3 mm along this axis? |
|---|---:|---:|---|
| Use the raw camera coordinate | 102 mm | −19 mm | No |
| Add predicted travel | 123 mm | +2 mm | Yes |
| Add travel and subtract the measured static offset | 121 mm | 0 mm | Yes |

A centred horizontal command alone does not establish a successful grasp. Depth, part orientation, tool calibration, jaw width and actual closure remain separate observations.

From the repository root run

```sh
python extension/vision_pick.py
python -m unittest discover -s tests -p test_vision_pick.py -v
```

## Bound the remaining error

Let the estimated speed be 0.30 m/s and the estimated age be 0.070 s. Suppose the residual position uncertainty after static correction is at most 0.8 mm, object-speed error at most 0.01 m/s, and exposure-to-closure time error at most 0.003 s. Expanding the product of true speed and true age yields four contributions, all in millimetres:

- Static position error: 0.8.
- Nominal speed × timing error: 1000 × 0.30 × 0.003 = 0.90.
- Speed error × nominal age: 1000 × 0.01 × 0.070 = 0.70.
- Speed error × timing error: 1000 × 0.01 × 0.003 = 0.03.

The sum is **2.43 mm**, below the 3 mm horizontal tolerance. This sufficient condition assumes constant object speed and a synchronized clock or a verified bound on the clock mismatch. If a bound exceeds tolerance, obtain additional evidence before predicting the outcome of an individual trial.

## Change one assumption at a time

| Experiment | Arguments to add after the script name | Prediction for the bias- and motion-corrected command |
|---|---|---|
| Stationary part and predictor | `--speed 0 --estimate-speed 0` | Raw error is +2 mm; corrected error is 0. |
| Reverse the belt and predictor | `--speed -0.30 --estimate-speed -0.30` | Raw error is +23 mm; corrected error is 0. |
| Jaw closure occurs 20 ms late | `--grasp-ms 170` | Corrected error is −6 mm; the nominal 3 ms timing-error assumption is violated. |
| Object slips relative to the encoder | `--speed 0.24` | Corrected error is +4.2 mm; the encoder speed estimate exceeds object speed by 0.06 m/s. |
| Object accelerates from its initial 0.30 m/s | `--accel 2` | The extra displacement is ½ × 2 × 0.070² m = 4.9 mm; corrected error is −4.9 mm. |

## Identify a cause from measurements

1. Place stationary reference marks at several positions on the pick plane. Compare camera-to-base coordinates with independently established mark coordinates. A spatially varying or direction-dependent residual needs more than a constant offset.
2. With geometry fixed, log exposure time, sequence number, PLC acceptance time and observed closure time for each part. Compare signed error with measured age at more than one object speed. Robot-command time and jaw closure at the pick plane time are distinct events.
3. Put a second optical reference near the pick location. Estimate actual part speed between marks and compare it with roller speed. Use the same part identifier in both records. A good encoder trace can coexist with object slip.
4. If images show the tool centred at jaw closure but the part does not lift, inspect jaw closure, grasp height and independent part-present feedback. A motion correction alone cannot distinguish these failures.

For a short report, submit one stationary trace and two moving traces, identify which variable you changed, and give the signed residual for each. State the measurement that would falsify your proposed cause.
