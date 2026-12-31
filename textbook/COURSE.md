# Industrial Automatic Control Devices

**Kim Phuc Tran**

This English learning guide follows a carton from the first sensor transition to a verified sorting decision. A second case follows water through a rinse tank, control valve and spray bar. The two processes pose a recurring engineering question: which independently observed signal would establish that a requested action actually occurred?

Kim Phuc Tran wrote the first draft in 2012 and taught the course in 2013. He revised and completed the core teaching materials between 2014 and 2018. In 2026, he updated the examples and references, edited the English text and published this edition. The survey of connected devices and the industrial AI exercises are new to the 2026 edition. The English manuscript is typeset in the Springer Nature monograph LaTeX style. Its 13 chapters and four appendices include 31 figures, a 35-family device atlas, and student investigations in connected instrumentation, maintenance, PLC deployment and industrial AI. [Author’s teaching profile](https://sites.google.com/view/kim-phuc-tran#h.4tq8yq7n190f)

[Read the English textbook online](https://cdn.jsdelivr.net/gh/kimphuctran/industrial-automatic-control-devices@4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Download the PDF](https://raw.githubusercontent.com/kimphuctran/industrial-automatic-control-devices/4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Run the Python practicals](../README.md)

Work through each question before opening the checkpoint. Diagrams in the device chapters describe the example stated in their captions. The laboratory traces are deterministic records of separate, identified simulations. Typical deliverables are a marked-up signal path, a short calculation with units and an observation that could overturn the proposed diagnosis.

## 1. Reading a machine through its devices

**Learning question.** Where must the centre of a carton be when the pusher reaches it?

The entry beam timestamps a leading edge. The pusher acts on the side of the carton, and its centre starts upstream of the beam. Even a perfectly repeatable cylinder can miss if the controller measures from the wrong feature. Follow three quantities on the drawings: belt travel, delay from sensing to motion, and the distance remaining after motion starts.

![Plan view of the transfer station at first entry detection](figures/conveyor_device_map.png)

*Figure 1.1. Plan view of the transfer station at first entry detection. The entry beam senses the leading edge, while the pusher is aligned to the desired carton centre.*

![Carton position during an assumed command-to-motion sequence](figures/field_timing.png)

*Figure 1.2. Carton position during an assumed command-to-motion sequence.*

**Exercise.** A 120 mm carton moves at 0.60 m/s. Its leading edge breaks the beam 300 mm upstream of the desired centre position. Command-to-contact time is 50 ms. Draw the centre at detection, find the command time and repeat for an 80 mm carton. State one condition that makes a timed command unreliable.

<details>
<summary>Check your reasoning</summary>

The initial carton needs 360 mm of travel and a command at 0.550 s. The shorter carton needs 340 mm and a command at about 0.517 s. An independently observed change in belt speed or carton slip would invalidate a simple fixed-time assumption.

</details>

## 2. Industrial position, speed and presence sensors

**Learning question.** Can the detector distinguish a short clear gap between adjacent products?

The duration of an optical pulse depends on target length and speed. Sensor electronics and input qualification further affect the interval the task can observe. Electrical compatibility is a separate question. Trace conventional current through a sourcing sensor and its sinking input before deciding what voltage the PLC sees. For an encoder, distinguish channel cycles from decoded increments.

![Equivalent circuit of a PNP sensor and a sinking digital input, shown with the switch open](figures/sourcing_input_concept.png)

*Figure 2.1. Equivalent circuit of a PNP sensor and a sinking digital input, shown with the switch open. The arrow gives the conventional load-current direction when the switch closes.*

![Ideal quadrature signals and four successive counted transitions](figures/field_encoder.png)

*Figure 2.2. Ideal quadrature signals and four successive counted transitions.*

**Exercise.** A roller has a circumference of 200 mm. An encoder produces 500 A-channel cycles per revolution with ×4 decoding. A count rises by 245 in 50 ms. Derive the displacement, mean speed and count rate. State what measurement would reveal slip.

<details>
<summary>Check your reasoning</summary>

There are 2,000 increments per revolution, or 0.10 mm per increment. The belt estimate is 24.5 mm in 50 ms, 490 mm/s and 4,900 increments/s. A separate observation of product travel is needed to detect a carton sliding relative to the roller.

</details>

**Measurement exercise.** Two 0.8 Ω leads introduce about 4.16 °C of apparent temperature in the linearized two-wire Pt100 example. Compare three- and four-wire connections, then distinguish a reference bath check, current injection and a software replay. [Trace the measurement chain](../extension/SENSOR_TO_CPU.md).

## 3. Industrial measurement and current loops

**Learning question.** Could a beautifully linear PLC trend still be wrong in engineering units?

A current-loop audit has an electrical part and a metrological part. Sum the required voltage drops at the worst current and compare with the available supply. Then convert the observed current to engineering units and challenge the conversion at independent reference points. Keep the underlying calibration readings, residuals and subsequent adjustment as separate records.

![Series-loop budget](figures/loop_voltage_budget.png)

*Figure 3.1. Series-loop budget. The transmitter, receiver, cable resistance and fixed-drop interface share the same loop current.*

![Measured current residual at five simulated calibration pressures](figures/field_calibration.png)

*Figure 3.2. Measured current residual at five simulated calibration pressures.*

**Exercise.** A 0–20 kg transmitter produces 12 mA. Calculate the nominal mass. Run the calibration experiment, compute the largest absolute validation error over four held-out masses, then introduce a 1% span shift after calibration. Which check detects the change?

<details>
<summary>Check your reasoning</summary>

The nominal mass is 10 kg. In the baseline, the largest corrected validation error is about 0.01011 kg, within the exercise limit of 0.05 kg. The shifted transmitter reaches about 0.16989 kg and fails. A new measurement at a check mass distinguishes drift from a stored arithmetic error.

</details>

## 4. Contactors, valves and pneumatic actuators

**Learning question.** If a contactor closes or a valve changes state, what evidence shows that the load moved?

Draw a line through the energy path from supply to load, and a separate line through the command and feedback path. An auxiliary contact can indicate the position of a switching mechanism; a belt sensor can indicate belt motion. On a cylinder, pressure acts on two unequal effective areas. Force and speed calculations require different operating quantities.

![Functional paths in a contactor starter](figures/contactor_paths.png)

*Figure 4.1. Functional paths in a contactor starter. The auxiliary contact reports the switching mechanism’s state. A separate belt sensor observes motion. Only the principal energy and signal paths are shown.*

![Calculated cylinder forces against driving pressure for the specified bore, rod, friction and backpressure](figures/field_force.png)

*Figure 4.2. Calculated cylinder forces against driving pressure for the specified bore, rod, friction and backpressure.*

![Section through the double-acting cylinder and projections of its two working areas](figures/cylinder_force_sections.png)

*Figure 4.3. Section through the double-acting cylinder and projections of its two working areas. Gauge pressure acts in opposing directions on unequal areas.*

**Exercise.** A conveyor resists motion with 100 N. Its effective translated mass is 80 kg and its roller radius is 0.060 m. Find the roller torque at steady speed and while the belt accelerates at 0.80 m/s². Explain why a contactor's auxiliary contact cannot verify either value.

<details>
<summary>Check your reasoning</summary>

The steady torque is 6.00 N·m. The ramp adds 64 N, giving 9.84 N·m at the roller. An auxiliary contact observes the switching mechanism. To check motion, measure the belt or shaft; to verify torque, use independent mechanical evidence appropriate to that quantity.

</details>

## 5. PLC inputs, scan timing and control logic

**Learning question.** What information survives between two PLC input snapshots?

A normal cyclic task only sees the states that reach its input image when it samples. A latch can remember that at least one event occurred, while a counter can preserve multiplicity. Ladder logic must then make clear which permissive or stop acts on each branch and whether feedback confirms a physical result.

![Two qualified input waveforms seen by the same 10 ms PLC task](figures/plc_input_snapshots.png)

*Figure 5.1. Two qualified input waveforms seen by the same 10 ms PLC task. The first waveform rises and falls between two snapshots.*

![Two short pulses produce different records in a sampled input, a one-bit latch and a cumulative hardware counter](figures/plc_capture_memory.png)

*Figure 5.2. Two short pulses produce different records in a sampled input, a one-bit latch and a cumulative hardware counter. The latch clears immediately after its 20 ms read in this example.*

![Fan run request in ladder diagram](figures/plc_fan_rung.png)

*Figure 5.3. Fan run request in ladder diagram. A true permissive and an inactive stop are required on both branches.*

**Exercise.** Assume immediate input qualification and a task sampling at 0, 10 and 20 ms. Two high pulses occupy [2, 4) and [6, 8) ms. Predict the register content at 10 ms for a sampled bit, an initially cleared one-bit latch and an initially zero hardware counter that can handle both pulses.

<details>
<summary>Check your reasoning</summary>

The sampled bit is low, the latch is set, and the counter reads two. Now move one pulse across the 10 ms boundary and repeat. Declare when a latch is read and cleared so that each prediction is testable.

</details>

**Computer architecture exercise.** Decode the bytes B3 33 as an unsigned big-endian word. Follow the frame through the interface, DMA buffer, input image and CPU registers. Move its arrival from 16 to 21 ms and determine whether the 20 ms task can use it. [Run the experiment](../extension/SENSOR_TO_CPU.md).

### A camera locates the part. Why does the gripper miss?

A flat textile swatch moves 21 mm between exposure and jaw closure. A camera with a +2 mm static offset reports 102 mm at exposure. At closure the part is at 121 mm. First calculate the signed error for an uncompensated pick. Then compare a timing-only prediction with one that also uses the static calibration. Use a stationary trial and two belt speeds to test which explanations survive.

![Positions relative to the exposure position for three command strategies](figures/camera_pick.png)

*Figure 5.4. The shaded band marks the simulated longitudinal pick tolerance. A hit within this band still requires checks on tool orientation, depth and closure.*

[Run the Python replay, change speed or acceleration, and test the error bound](../extension/VISION_PICK.md).

### Program a PLC with Python and C++

A carton marked 1 kg reaches a checkweigher. Its photoeye can stay high for several scans. Program the station to issue a single accept or review decision, keep the same carton from being counted twice, and rearm after a stop. The acceptance interval is 990–1010 g, inclusive. A 1000 g reading with invalid measurement quality sends the carton to review.

![The package-inspection station accepts at 40 and 130 ms and flags cartons for review at 70 and 90 ms.](figures/plc_scan_paths.png)

*Figure 5.5. Input samples, retained state and decision pulses for fourteen consecutive scans.*

The Python and C++ implementations replay the same CSV and check the state and output of every scan. The Revolution Pi adapter maps Python variables to the local I/O process image. The Arduino Opta sketch uses a debounced button and two LEDs. The IEC Structured Text function block provides a third implementation for a cyclic PLC task. [Instructions, code and test trace](../extension/plc_programming/README.md).

## 6. Sequencing a pneumatic diverter

**Learning question.** When can a machine resume after a cylinder fails to reach its expected position?

Read each transition as a claim about a command, a physical confirmation and a deadline. An interrupted cycle also leaves a product record to reconcile. The chapter's stationary-carton sequence includes a dwell. The faster companion simulation retracts as soon as the extended position is confirmed.

![Diverter command, independent end-position feedback and resulting state over a successful cycle](figures/diverter_trace.png)

*Figure 6.1. Diverter command, independent end-position feedback and resulting state over a successful cycle. The return command is issued at 310 ms. The Extended indication clears at 360 ms.*

![Recovery decision for the simulated diverter](figures/diverter_restart_decisions.png)

*Figure 6.2. Recovery decision for the simulated diverter. After a fault, restoration of the permissive and an admissible position are checked together with the interrupted product record. Reset and enable are separate events.*

**Exercise.** In the companion run the nominal and jam scenarios. Inspect the part request at 40 ms and label the first scan at which the expected feedback differs. Identify the first scan at which the controller can declare a timeout. Predict the outcome if confirmation is first observed exactly on the deadline.

<details>
<summary>Check your reasoning</summary>

The nominal extended switch is observed at 60 ms while the jammed trace still awaits feedback. The 80 ms deadline after a 40 ms command expires at 120 ms. A confirmation observed exactly on the deadline is accepted. A later first confirmation is late. Fresh inputs, a separate reset and a subsequent start are relevant to recovery.

</details>

## 7. Drives, encoders and speed regulation

**Learning question.** Why might a controller integrate while the drive is already limited?

The PLC can clamp its own request while the drive enforces a tighter downstream limit. Keep the computed request, transmitted command, drive-admitted demand and independent speed in distinct channels. An encoder attached to the motor measures a different shaft from the roller unless the transmission ratio is accounted for.

![PI demand, the PLC clamp and a downstream limit in the teaching model](figures/drive_limit_feedback.png)

*Figure 7.1. PI demand, the PLC clamp and a downstream limit in the teaching model. The teal return path uses the unconstrained request for the local antiwindup check. The separate drive feedback can reveal a tighter limit.*

**Exercise.** With a 100 mm roller, a 10:1 motor-to-roller ratio and 1,500 motor rpm, compute nominal belt speed. Then compare a PLC request of 85% with a drive ceiling of 75%. Identify the measurement needed to decide whether the load actually accelerated.

<details>
<summary>Check your reasoning</summary>

Nominal speed is π × 0.100 × 150/60 ≈ 0.785 m/s under the no-slip assumption. A PLC with a local 0–100% limit considers 85% admissible. A drive report of its applied reference and an independent belt-speed observation can distinguish a tighter drive limit from mechanical slip.

</details>

## 8. Operator displays, alarms and maintenance evidence

**Learning question.** Will the operator and equipment finish responding before the tank reaches its consequence level?

An HMI alarm must describe an actionable condition, its origin and time, and the response the operating team can actually complete. Evaluate the full timing path. Acknowledgement records an interaction with the HMI; it does not demonstrate that the process condition disappeared.

![Alarm-response time budget for a tank rising at one percentage point per second](figures/alarm_response_window.png)

*Figure 8.1. Alarm-response time budget for a tank rising at one percentage point per second. The vertical marker is the time the level reaches 90%, while the end of the bar is the proposed response completion.*

**Exercise.** The tank rises from 82% toward 90% at one percentage point per second. Detection can take 1.5 s, the on-delay 2 s and display delivery 0.5 s. The operator and equipment require another 6 s. Compare the available time with the required response, then recalculate if the on-delay is removed.

<details>
<summary>Check your reasoning</summary>

The initial path takes 10 s against an 8 s window, finishing 2 s late. Removing the on-delay gives 8 s with no nominal margin for measurement error or a faster rise. A trace should identify the time of alarm generation, its delivery and the actual process response.

</details>

## 9. Field instrumentation and the Industrial Internet of Things

**Learning question.** How old is a measurement whose value has not changed?

A reading can remain unchanged while the sensor continues sampling normally. A historian may timestamp changes, a gateway may record receipt, and a controller may use data later still. State what the timestamp means and identify the physical speed, clock bound and downstream delay that set the admissible age.

![Acquisition, receipt and decision on a common time axis](figures/field_timestamps.png)

*Figure 9.1. Acquisition, receipt and decision on a common time axis. The final 30.0 mm acquisition occurs at 40 ms, reaches the consumer at 44 ms and is used at 48 ms. The last value change occurred at 10 ms.*

**Exercise.** The last change is timestamped 10 ms. A new acquisition of the same value occurs at 40 ms, reaches the consumer at 44 ms and is used at 48 ms. Calculate acquisition age, transport time and waiting time at the consumer. Would the reading pass a 29 ms observed-age rule?

<details>
<summary>Check your reasoning</summary>

Acquisition age is 8 ms, composed of 4 ms transport and 4 ms waiting. It passes. Using the last-change timestamp would give 38 ms and an erroneous stale result. If no further acquisition arrives, observed age reaches 30 ms at 70 ms and the evidence is then too old.

</details>

**Protocol reading.** Revisit the 29 ms budget with two consumers. An HMI can subscribe to filtered changes, while an event recorder needs a record of every qualified edge. Check how a monitored item's sampling interval, filter and queue interact with the subscription's publishing interval. For a scheduled network, check the industrial profile separately from the end-to-end delay of the equipment. [OPC UA Part 4, Services, v1.05.07, 15 April 2026](https://reference.opcfoundation.org/specs/OPC-10000-4) · [IEC/IEEE 60802:2026, industrial TSN profile, 29 June 2026](https://webstore.iec.ch/en/publication/60188)

A controller-to-device specification under review may describe a promising interface before conforming equipment is available. When selecting teaching examples, record which released revision a device supports. The December 2026 UAFX announcement identifies the new controller-to-device material as release candidates for member review. [OPC Foundation, December 2026](https://opcconnect.opcfoundation.org/2026/12/opc-ua-fx-extends-from-controllers-to-field-devices/)

## 10. Model-based monitoring and AI at the machine edge

**Learning question.** Does a current residual indicate a change in the machine or a problem with the observation?

A model predicts current at a specified load and speed. Evaluate the residual only when its input frame is eligible. A persistence rule needs memory, and that memory must have a defined response to stale data. Report detector performance alongside the fraction of opportunities at which it could evaluate a reading.

![Motor-current residuals and alarm memory over ten arrivals](figures/residual_persistence.png)

*Figure 10.1. Motor-current residuals and alarm memory over ten arrivals. Crosses denote ineligible frames. The consecutive count clears at 54 s and resumes at one when fresh evidence returns at 56 s.*

**Exercise.** Run the monitor experiment. Trace arrivals from 50 to 57 s and explain the alarm at 51 s, its absence at 56 s and its return at 57 s. Report the fractions of all observations evaluated, eligible fault readings flagged and eligible healthy readings falsely flagged.

<details>
<summary>Check your reasoning</summary>

The two old frames at 54 and 55 s clear the persistence count. The fresh high reading at 56 s starts it again; a second high reading at 57 s triggers the condition alarm. Coverage is 64/70, conditional fault detection is 14/17, and the false-positive count is 0/47. All fault samples belong to one synthetic episode.

</details>

### From PLC signals to a maintenance decision

In [Which conveyor needs an inspection?](../extension/EDGE.md), students extend the motor-current experiment to three machines and ask whether an alarm threshold survives a change of equipment. They trace the alert to current and vibration, distinguish operating conditions from data faults and justify the next measurement. The case draws on Le Hoang Nguyen’s ongoing doctorate on human-centred edge AI for predictive maintenance. It includes a [Python simulation](../extension/edge_conveyors.py) and a separate protocol for the [published conveyor recordings](https://doi.org/10.57745/OHCU8G) by Le Hoang Nguyen, Kim Duc Tran, Sebastien Thomassey and Kim Phuc Tran.

A [second exercise](../extension/EDGE.md#6-when-should-the-detector-adapt) draws on Viet Hieu Tran’s doctoral research on explainable anomaly detection in manufacturing. Students examine two load changes on the same conveyor, decide when to keep the current reference model and identify what could be shared across machines in a lightweight federated learning system.

## 11. A process-control application: the rinse-water station

**Learning question.** Can a stable tank level establish that the spray bar receives the required flow?

Level measures stored inventory and changes according to the difference between inflow and outflow. A pressure-based level instrument requires a density assumption. Flow through a restriction instead depends on differential pressure and the flow characteristic. Locate both sensing points on the process diagram before interpreting a trend.

![Illustrative rinse-water circuit](figures/rinse_station.png)

*Figure 11.1. Illustrative rinse-water circuit. Feed enters the vented tank. Its bottom pressure indicates level, while a separate pressure difference across the discharge flow element indicates flow to the spray bar.*

![Two ideal pump cycles](figures/rinse_switching_cycle.png)

*Figure 11.2. Two ideal pump cycles. With a 0.10 m threshold gap the pump runs for three minutes and stops for six minutes per cycle. The upper and lower dashed lines denote the switching levels.*

**Exercise.** The tank area is 2.0 m² and the controller switches between 1.00 and 1.10 m. Pump flow is 6 m³/h, and the spray bar continuously consumes 2 m³/h. Compute fill and drain durations, starts per hour and pump duty. Increase consumption to 2.4 m³/h and predict the direction of change in starts per hour.

<details>
<summary>Check your reasoning</summary>

The 0.20 m³ working volume fills in 3 min and drains in 6 min. That gives about 6.67 starts per hour and a duty of one third. At higher consumption the fill lasts 3 min 20 s and the drain 5 min, giving 7.2 starts per hour. Verifying actual discharge still requires independent process evidence.

</details>

## 12. Virtual commissioning of a weighing and sorting conveyor

**Learning question.** Which acceptance test detects an interrupted diversion, and what remains unknown about the product?

The integrated case combines the calibrated scale, speed loop and gate state machine. Distinguish the arrival decision from a completed mechanical stroke. A negative challenge is informative when its inputs actually exercise the specified boundary. The requirement for this process simulation permits frames up to and including age 30 ms.

![Speed response after an unreachable request](figures/speed_recovery.png)

*Figure 12.1. Speed response after an unreachable request. The measured pre-step speeds are plotted against the reference from the companion simulation.*

![Gate command and home feedback for the third arrival](figures/capstone_interruption.png)

*Figure 12.2. Gate command and home feedback for the third arrival. The vertical dotted line marks the challenged scan, 10 ms after the arrival. Within each lane, a high trace means the corresponding bit is one.*

**Exercise.** Run the default capstone. At 4,200 and 4,210 ms compare command, home feedback and state in the two cases. Explain the three nominal versus two challenged completed cycles. Repeat with a 30 ms fault age and identify the acceptance predicate that changes. Propose a way to confirm the package's destination.

<details>
<summary>Check your reasoning</summary>

In the 40 ms age challenge the third item's extension is interrupted at 4,210 ms. Reset at 4,500 ms and start at 4,600 ms restore operation. At exactly 30 ms the frame remains eligible, so the challenge fails to demonstrate the stale trip. A downstream passage detector with a unique time or identity association would supply additional disposition evidence.

</details>

## 13. From a field measurement to an industrial AI decision

**Learning question.** A pressure transmitter observed a high pressure drop before an operator reviewed the filter. Had that observation actually reached the operator by the review time?

The filter, installed instruments, observation and review have separate identities. A pressure reading acquires meaning only with the flow, calibration and source time against which the rule evaluates it. A historian viewed the next morning also contains messages that were still in transit during the decision. Reconstruct the consumer's information at each review time.

![Changes in the admissible pressure-residual interval across three filter reviews](figures/decision_review.png)

*Figure 13.1. At 1,000 ms the complete pressure residual interval lies below the 5 kPa inspection threshold. At 1,040 ms a later-arriving observation places the interval above the threshold. At 1,100 ms evidence is too old for this rule.*

**Exercise.** Run `python atlas/replay.py` from the repository root. Read each line of the output together with the original event record. Record the two pressure intervals, then explain the third verdict. In a separate copy of the JSONL, change the availability time of the high-pressure observation and test whether the same sequence of reviews results. Use the script's `--events` option for the copy. [Replay script](../atlas/replay.py) · [Original event records](../atlas/filter_events.jsonl)

<details>
<summary>Check the review sequence</summary>

The original trace first gives 0.192–2.792 kPa and continues monitoring. The next interval, 6.692–9.292 kPa, triggers a request to schedule inspection. The third review requests fresh evidence. The first operator did not have the high reading when the initial decision was made. A request to inspect still needs an independent finding before it can count as a confirmed physical restriction.
</details>

## Appendix A. Engineering reference and teaching plan

Use the glossary and formula sheet to check signal meanings and units. The twelve-week plan pairs field-device selection with trace analysis and ends with a commissioning dossier. In the dossier, give every acceptance requirement an observable outcome, a time origin and an independent means of checking the result.

## Appendix B. The deployment of a PLC

**Learning question.** A compact PLC and a virtual PLC execute the same sequence. Which observations establish that the replacement meets the same physical deadline?

A migration can preserve programme logic while changing the input acquisition phase, task scheduling and delivery of outputs. Compare corresponding event identities and order, then compare their timestamps. If reference transitions occur at 42, 105 and 170 ms and the replacement gives 46, 111 and 173 ms, the largest timing displacement is 6 ms. At 0.8 m/s this represents 4.8 mm of belt travel. Adding a possible 1.0 mm mounting error gives 5.8 mm against a 5 mm integrated tolerance. A language or exchange specification supplies the scope for a software comparison; the installed I/O and timing complete the physical argument. [IEC 61131-3:2025, programming languages, edition 4](https://webstore.iec.ch/en/publication/68533)

![Timeline of standby transfer from last applied output to the standby controller's first validated output](figures/standby_gap.png)

*Figure B.1. The last accepted command precedes controller failure by 3 ms. Detection, transfer, validation and delivery occupy another 19 ms.*

**Exercise 1.** A standby installation permits at most 20 ms between applied output updates. Detection takes 8 ms, ownership transfer 4 ms, validation 5 ms and delivery 2 ms. Use the timeline to issue a verdict. Identify an unresolved process question that even a successful transfer cannot answer.

<details>
<summary>Check the transfer verdict</summary>

The next command is applied 19 ms after failure and 22 ms after the preceding output update. The 20 ms inter-update requirement is exceeded by 2 ms. The controller's role change cannot by itself establish where a product already in the diverter ended up.
</details>

![Boundary between local PLC control, supervisory requests and stored historian telemetry](figures/plc_service_boundary.png)

*Figure B.2. The PLC owns local control actions. Requests have a defined owner and revision. Buffered telemetry returns to the history service after reconnection.*

**Exercise 2.** An edge historian stores 16 channels at 10 records per second per channel. Each record occupies 64 bytes. Size its payload buffer for a 15 min outage, add a 25% capacity reserve, then calculate the backlog clearance time at 30,720 bytes/s total drain capacity while new records continue to arrive. Explain why a recovered historical sample can be useful for auditing but too old for sorting.

<details>
<summary>Check the buffer and recovery time</summary>

Live generation is 10,240 bytes/s. The outage creates 9,216,000 bytes and the reserved buffer is 11,520,000 bytes before filesystem and protocol overhead. The net clearance rate is 20,480 bytes/s, so clearance takes 450 s. The sample's acquisition time remains relevant to its original batch, while the current decision must respect its own much shorter freshness limit.
</details>

## Appendix C. A device atlas for industrial automation

**Learning question.** Which instrument makes the quantity needed for a decision observable, and which change could make its reading misleading? The atlas covers 35 device families. For each, the accompanying inventory lists the quantity or action, feedback, interface, a confounding factor, an independent check and an industrial AI question. [Search the device atlas in four languages](../atlas/index.html) · [Device inventory (CSV)](../atlas/devices.csv)

![Line-scan imaging across a moving textile web and encoder-controlled sampling along its travel](figures/atlas_web_geometry.png)

*Figure C.1. The sensor samples across the cloth width. Encoder travel sets the along-web row spacing; speed and exposure determine motion blur.*

![Transverse tool force and its moment about a robot-wrist sensor](figures/atlas_tool_wrench.png)

*Figure C.2. Applying the same force at a different distance from the sensor changes the reported moment. Record the tool frame and contact location before comparing fixtures.*

![A third-order vibration component and a fixed 60 Hz component at different shaft speeds](figures/atlas_orders.png)

*Figure C.3. A speed-dependent third-order component coincides with a fixed 60 Hz tone at 1,200 rpm. A second speed separates these explanations.*

**Exercise.** Select an encoder and a line camera for a web moving at 1.2 m/s. Specify the row rate for 0.20 mm pitch and the maximum exposure for 0.10 mm motion blur. Next choose a second speed observation to distinguish the two explanations for the 60 Hz peak. Explain why readings at a single speed are insufficient.

<details>
<summary>Check the two measurement designs</summary>

The line camera needs 6,000 rows/s. The exposure must be at most about 83 µs, even though the row period is about 167 µs. At 1,500 rpm a third-order component moves to 75 Hz, while a fixed external tone stays at 60 Hz. In the optical case test contrast on the darkest fabric; in the vibration case check the shaft reference and the sensor mounting.
</details>

## Appendix D. Industrial AI at the edge

**Learning question.** A new roll-classification procedure reduces errors across two sites combined. Should both sites use it?

The binary threshold is 200 g/m². The optical incumbent and the mass-based candidate face the same eligible rolls. A third advisory rule propagates uncertainty in mass and cut area; ambiguous cases consume a finite review budget or remain pending. A precise measurement of a small swatch still leaves open whether the swatch represents the full roll.

![Three textile measurement intervals and counts of paired decisions improved or newly wrong at each site](figures/industrial_ai_textile.png)

*Figure D.1. Swatch A03 crosses the decision threshold. In the full paired audit the candidate corrects four earlier errors but introduces three new ones, including two at site B.*

**Exercise.** Run `python extension/industrial_ai.py --out results/industrial_ai`. Recompute the interval for 2.02 ± 0.02 g on 100 ± 1 cm². Compare site A and site B on their eligible rolls, then set the per-site `--review-budget` to zero in a separate run. Distinguish fewer requested reviews from fewer classification errors. [Python experiment](../extension/industrial_ai.py) · [Walkthrough in four languages](../extension/INDUSTRIAL_AI.md)

<details>
<summary>Check the textile audit</summary>

The interval is about 198.02–206.06 g/m². The point candidate changes old error counts from 4/10 to 1/10 at A and from 0/5 to 2/5 at B. With the default one review slot per site the guarded adviser makes ten automatic recommendations, requests two reviews, leaves three pending and marks two unavailable. Removing both slots leaves five pending. The programme assigns no outcome to a review it has merely requested.
</details>

Transfer the question to monitoring equipment. In the three-conveyor study, compare a locally calibrated threshold with one transferred from two other machines on the same target replay. A smaller pooled false-alarm count cannot establish improvement at every machine. Identify one acquisition or operating difference that a technician can check before changing the local baseline. [Three-conveyor study, simulator and research dataset](../extension/EDGE.md)

## Software credits

These credits clarify four references on page 153 of the December 2026 textbook (PDF page 162).

| Reference | Project | Credit |
|---|---|---|
| 73 | [TEX-KNOW](https://github.com/kimphuctran/TEX-KNOW/blob/master/CITATION.cff) | Kim Duc Tran and Kim Phuc Tran |
| 75 | [MIPST-KNOW](https://github.com/kimphuctran/MIPST-KNOW/blob/master/CITATION.cff) | Kim Phuc Tran |
| 77 | [MESA-SSL](https://github.com/kimphuctran/MESA_SSL#contributors) | Kim Phuc Tran maintains the benchmarks and dashboard. Kim Duc Tran contributed the [reproducibility package](https://github.com/KDucTran/MESA-SSL). |
| 78 | [Directional MPC](https://github.com/kimphuctran/directional-mpc) | Kim Phuc Tran |
