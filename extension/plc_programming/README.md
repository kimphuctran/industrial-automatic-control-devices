# Programming a cyclic inspection station in Python and C++

A parcel interrupts a photoeye at a checkweigher. One operator sees the same parcel counted twice. Another sees a parcel accepted when the weighing instrument reports bad quality. Write one inspection decision per arrival and determine which observations distinguish the two faults.

The lab has three entry points. Run the entire exercise on a laptop first. To try the controller on a bench, choose the runtime available to your class.

| Runtime | Code that executes the scan | Input and output |
|---|---|---|
| Industrial Linux on a Revolution Pi | [Python controller](inspection.py) and [RevPi entry point](program.py) | Named piCtory process-image channels read and written in a RevPiModIO2 cyclic callback |
| Arduino Opta, Arduino Mbed OS Opta core | [C++ sketch](opta_inspection/opta_inspection.ino) and [controller header](opta_inspection/inspection.hpp) | User button signals presence. Two front-panel status LEDs display the last decision. |
| IEC 61131-3 task | [Structured Text function block](FB_Inspect.st) | One non-retained instance called once per task invocation with the same four inputs |

## Run the common trace

From the repository root, on Linux, macOS or WSL with Python 3 and a C++17 compiler available as `c++`, run

```sh
cd extension/plc_programming
python3 verify.py --show
```

The Python script builds the [desktop C++ driver](replay.cpp) in a temporary directory, runs both controller implementations against the [14-row CSV fixture](trace.csv) and compares each response with the expected pair. It also checks 168 individual transitions across three initial states, eight combinations of input bits and seven masses. The fixture and these boundary checks need only the Python and C++ standard libraries. To replay your own 10 ms trace with the same columns, pass `--trace my_trace.csv`.

### Scan contract

Capture one input image, update the state once, then publish the outputs together. Use a single controller instance for the full run. Reinitialise it on program restart. Each transition of Run from false to true starts a fresh observation period.

| Channel | Type | Meaning |
|---|---|---|
| Run, Present | BOOL | Enable the inspection; photoeye covered |
| QualityOK | BOOL | The upstream acquisition confirms that this parcel has a usable mass reading |
| MassG | DINT | Signed 32-bit integer mass, in grams |
| StateCode | USINT | 0 disabled, 1 waiting for a clear photoeye, 2 armed |
| EventCode | USINT | 0 no event, 1 accept, 2 send for review |

The first enabled scan always enters state 1. A later clear scan arms the station. The next covered scan consumes the arm and returns to state 1. At that instant the station accepts a valid mass from 990 through 1010 g, inclusive. Invalid quality or an out-of-range mass generates a review. Disabling clears the armed state on the same scan.

```mermaid
stateDiagram-v2
    [*] --> Disabled
    Disabled --> WaitClear: first enabled scan
    WaitClear --> Armed: enabled and clear
    Armed --> WaitClear: enabled and covered / classify once
    Armed --> Disabled: disabled
    WaitClear --> Disabled: disabled
```

| Scan time | Observation | State, event |
|---:|---|---|
| 10 ms | First enabled scan with the photoeye already covered | 1, 0 |
| 30 ms | Clear photoeye | 2, 0 |
| 40 ms | Valid 990 g parcel arrives | 1, 1 |
| 50 ms | Parcel still covers the photoeye, mass now 1006 g | 1, 0 |
| 70 ms | Next parcel reads 1000 g with invalid quality | 1, 2 |
| 90 ms | Valid 1011 g parcel arrives | 1, 2 |
| 110 ms | First scan after re-enabling, photoeye still covered | 1, 0 |
| 130 ms | Valid 1010 g parcel arrives after the photoeye clears | 1, 1 |

A single-scan event is convenient for a local consumer in the same task. A display refreshing every 100 ms might miss a 10 ms event. For asynchronous inspection records, add a sequence number and a queue or acknowledgement. Preserve the parcel ID, capture time, quality flag and applicable mass limits so that a later statistical or AI analysis can reconstruct the decision.

## Python on a Revolution Pi

1. On a dedicated training image, configure the three bit inputs, a 32-bit integer input and two writable output bytes with the names in the table. Map the two output bytes to virtual observation channels. The supplied program selects signed mass interpretation. Make the simulated input producer the sole writer of the input record. Change all fields for one parcel together.
2. Place [program.py](program.py) and [inspection.py](inspection.py) in the same program directory on the RevPi. Select `program.py` as the entry point in RevPiPyLoad or start it with the controller's Python 3 interpreter and RevPiModIO2 installed. The controller reads the process image for a cycle, runs the Python callback and then publishes the output bytes. [Manufacturer's Python tutorial](https://revolutionpi.com/en/tutorial/python) · [RevPiModIO2 cycleloop API](https://revpimodio2.readthedocs.io/en/latest/api/revpimodio.html)
3. Hold Run low for a scan, enable it, clear Present and then present a valid 990 g item. Capture the virtual output bytes on successive scans. Repeat with QualityOK low. The requested task period is 10 ms. For a real installation, measure the maximum interval between useful input updates and output publication under the intended load.

The optional Linux process-image test exercises the actual Python entry point and RevPiModIO2 scheduler with a temporary file as its process image. In a virtual environment run

```sh
python3 -m pip install revpimodio2==2.9.0
python3 verify_revpi.py
```

The test checks all 14 input snapshots, callback results and published output pairs. It requires no network connection to a controller.

## C++ on an Arduino Opta

Open [opta_inspection.ino](opta_inspection/opta_inspection.ino) in the Arduino IDE and select the Arduino Opta board. The common controller header is already in the sketch directory. For an equivalent target build using Arduino CLI, run these commands from this lab directory. [Arduino Opta user manual](https://docs.arduino.cc/tutorials/opta/user-manual/)

```sh
arduino-cli core update-index
arduino-cli core install arduino:mbed_opta@4.6.0
arduino-cli compile --fqbn arduino:mbed_opta:opta opta_inspection
```

On an available training board, load the sketch using the IDE. Release the user button, then press and release it four times. Each press substitutes for a part covering the photoeye. The four synthetic readings are 990 g valid, 1000 g invalid, 1011 g valid and 1010 g valid. Expect **STATUS 1, STATUS 2, STATUS 2, STATUS 1**. The lamps latch the last nonzero event for observation. The inspection event itself lasts one scan. Holding the button at startup requires a release before the first parcel can be registered.

The sketch samples the active-low user button at a nominal 10 ms interval, accepts a changed level after 30 ms of stability, and writes only the front-panel status LEDs. A late loop performs one scan using the current inputs. It cannot reconstruct a short pulse missed between scans. The full sketch was cross-compiled for Opta with Arduino CLI 1.6.1 and core 4.6.0. Physical button timing and LEDs remain bench observations.

## Structured Text counterpart

Add [FB_Inspect.st](FB_Inspect.st) as a function block in an IEC environment and give the cyclic task one instance. A cold or warm restart must initialize the instance or present Run false for a full scan before enabling. The following call belongs in the body of the cyclic program, with `Station` declared as `FB_Inspect` and the input/output variables mapped to the corresponding teaching tags.

```iecst
Station(Run := LineEnabled, Present := Photoeye, QualityOK := WeightValid,
        MassG := WeightGrams);
InspectionState := Station.StateCode;
InspectionEvent := Station.EventCode;
```

With `ironplcc` and `ironplcvm` on your path, run `python3 verify_st.py`. The test generates a task from the CSV, builds it with the actual function block and compares both output values after each invocation. All 14 rows were reproduced on IronPLC 0.266.0. [IronPLC releases](https://github.com/ironplc/ironplc/releases)

## Questions for the laboratory report

1. Start a fresh controller with the held parcel from the 10 ms row as its first input. Omit the 0 ms disabled row for this thought experiment. What would be published if the programmer initially set the state to Armed? Compare it with the correct first output.
2. Set the 40 ms reading to 989 g and then to 990 g. Predict both outcomes. Restore 990 g and change only QualityOK. Which observation establishes why each parcel was sent for review?
3. Between two scans, the photoeye briefly clears for 3 ms. Sketch two different physical histories with the same acquired input images. What signal capture or change to the sensor geometry would distinguish them?
4. The operating dashboard reports two accepts and two reviews. Specify the additional data needed to tell an out-of-limit mass from an invalid measurement and to count decisions across a restart. Explain how you would keep those two causes separate when evaluating a quality-prediction model.
