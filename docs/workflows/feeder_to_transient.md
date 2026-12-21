# Map a feeder operating point to a transient model

Use the companion skill’s balanced two-bus case as an operating-point reference. Preserve bus identifiers, branch endpoints, service status, and the external-grid angle reference when preparing an EMT model. Convert total three-phase P and Q to per-phase values for a balanced single-phase equivalent. For line-to-line RMS voltage, use Vphase,RMS = Vline,RMS/√3, then use √2 times phase RMS for the peak of a phase waveform. Keep the voltage and current reference directions with each mapped quantity.

With the 20 kV, 60 Hz companion feeder, the nominal phase voltage is approximately 11.547 kV RMS. The 2 km line gives 0.8 Ω series resistance and 0.6 Ω reactance per phase. At 60 Hz, a series inductance X/(2πf) is approximately 1.592 mH. This conversion preserves the line impedance at the operating frequency. It does not define distributed-line, frequency-dependent, protection, or machine states. [Pinned feeder input](https://github.com/KupipiKuki/Power_Systems_Coding_Assist/blob/7072c3177aaf11c7a4a77498709abb70345000db/power_systems_library/examples/pandapower/two_bus_acpf.py)

Use the [simulation I/O guide](simulation_io_evidence.md) when preparing
the handoff. Check the selected solve status, labels, shapes, and the
availability of the operating point before translating it. The companion
Power Systems Coding Assistant can identify the exact package result
fields and their scoped I/O contracts.

Record whether the transient load is constant impedance or a dynamic model. A constant-impedance load sized to reproduce the operating point has different off-nominal behavior from a constant-power load. Initialize voltages, angles and energy-storage states, then compare steady-state RMS readback and active/reactive power before inserting a disturbance. The accompanying RC runs check solver and time-series conventions independently. Transfer of the full feeder to an EMT engine remains pending.
