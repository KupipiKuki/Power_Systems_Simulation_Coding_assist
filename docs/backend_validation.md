# Simulation skill 0.1.0 validation

Use a separate environment per backend and record the real solver, wrapper, interpreter, platform, and model assumptions. The numerical thresholds below apply to the named fixtures.

| Backend | Version | Release evidence |
| --- | --- | --- |
| Simscape | MATLAB R2026a Update 2 | Owner-run RC transient, independently checked over all 605 saved samples. [Record](../simulation_library/examples/simscape_rc/validation.json) |
| DPsim | 1.3.0 | Windows x64 EMT RC sine response, two fixed time steps. [Record](../simulation_library/examples/dpsim_rc/validation.json) |
| PySpice and ngspice | 1.5 and 45.2 | Ubuntu WSL RC transient with a finite-rise source. The tested fixture passed with ngspice startup/version warnings. [Record](../simulation_library/examples/pyspice_rc/validation.json) |
| ParaEMT | d79d735a4a587d56c5b88187d1a499195b6b2b84 | 11-bus serial EMT replay and shorter fine-step comparison. Near-trip waveform agreement remains unresolved. [Record](../simulation_library/examples/paraemt_two_area/validation.json) |
| Meep | 1.29.0 | Ubuntu WSL vacuum flux comparison at two resolutions. [Record](../simulation_library/examples/meep_vacuum/validation.json) |
| openEMS | 0.37.0 / CSXCAD 0.7.0 | Windows x64 patch input-reflection comparison. [Record](../simulation_library/examples/openems_patch/validation.json) |
| mufem | 0.8.63 | Windows x64 charged-cube case and field export. [Record](../simulation_library/examples/mufem_charged_cube/validation.json) |

## DPsim EMT

Install the fixture requirements into a clean Windows x64 Python environment. From the repository root run both step sizes in separate directories.

    python simulation_library/examples/dpsim_rc/run_rc.py --output rc-20us --step 0.00002
    python simulation_library/examples/dpsim_rc/run_rc.py --output rc-10us --step 0.00001

A 1 V peak, 50 Hz source drives 10 Ω in series with 100 µF to ground. The script checks the source polarity and compares samples after 20 ms with the first-order transfer function 1/(1+jωRC). Compare the two reported errors. This is an EMT waveform fixture. Dynamic-phasor outputs require reconstruction onto the physical carrier before comparing instantaneous waveforms. [Pinned DPsim example](https://github.com/sogno-platform/dpsim/blob/46901dd0a76e63cb864fc959d4987ac4a83de19b/examples/Python/Tutorials/05_comparing_domains.py)

## PySpice and ngspice

Use the fixture requirements in an isolated Python environment with an accessible shared ngspice library. Linux deployments that supply only a versioned library filename may need the development-package symlink or a local unversioned symlink and a library search path. The tested Ubuntu environment used libngspice0 45.2+ds-1 and libgomp1.

    python simulation_library/examples/pyspice_rc/run_rc.py

The simulation starts in its zero-input operating point, applies a 1 µs rise at 1 ms, and compares the capacitor voltage against the analytic ramp and subsequent exponential. The fixture requires a complete finite time series and 2 mV absolute agreement. [PySpice documentation](https://pyspice.fabrice-salvaire.fr/releases/v1.5/faq.html) · [ngspice shared library](https://ngspice.sourceforge.io/shared.html)

## ParaEMT

Check out the pinned upstream revision in a disposable directory and install its requirements in Python 3.11. Use its supplied solved inputs and invoke the serial LU driver from the checkout. The driver’s defaults select the two-area input, 50 µs time step, 10 s duration, and generator trip at 1 s. The observed run produced 20,001 samples on 33 bus-voltage channels. For refinement, set ts to 25e-6, Tlen to 2, and DSrate to 20 in a disposable copy of the driver. The interval between saved samples remains 0.5 ms. Both traces were finite and matched within 0.20% of peak voltage outside the trip window. The first 50 ms after the trip showed a peak difference of approximately 77.5%, so use the result for execution, initialization and settled-waveform regression only. Restrict analysis to fresh outputs produced locally by the pinned driver. [Serial driver](https://github.com/NatLabRockies/ParaEMT_public/blob/d79d735a4a587d56c5b88187d1a499195b6b2b84/main_step1_simulation.py)

## Field solver procedures

For openEMS, use the official 0.37.0 MSVC bundle and its matching CSXCAD/openEMS wheels as described in the bundle README. Set the DLL directory for your current process and run the source-verified tutorial wrapper against a fresh output directory.

    $env:CSXCAD_INSTALL_PATH = '<bundle directory containing openEMS.exe>'
    $env:MPLBACKEND = 'Agg'
    python simulation_library/examples/openems_patch/run_patch.py --bundle $env:CSXCAD_INSTALL_PATH --output openems-patch-check

The replay observed S11 dips at 2.435 and 2.445 GHz, a relative shift of 0.409%. This fixture validates the input reflection calculation and does not evaluate the tutorial's far-field stage.


For the Meep vacuum fixture, use an isolated environment with Meep 1.29.0 and run both resolutions. The same positive propagation direction is used at each monitor.

    python simulation_library/examples/meep_vacuum/run_flux.py --resolution 20
    python simulation_library/examples/meep_vacuum/run_flux.py --resolution 40

For mufem, use the Windows x64 0.8.63 wheel and the [pinned charged-cube case](https://github.com/Raiden-Numerics/mufem/tree/e4f953c5e39cb8e32a25bc8edee52884a144082a/Examples/Quick_Start_Charged_Cube) in a fresh working directory. Run its case.py beside its mesh and setup files. Check that field export completes and record the reported electric energy. The observed 4.42709e-13 J value applies to the shipped mesh and is a regression observable.

- **Meep.** The validated fixture ran on Meep 1.29.0 (see table above). For
  extension work, use a Linux environment with a pinned Meep version and
  record it in the validation record. The source inventory references
  Meep 1.36.0 (`meep-136`) as a future compatibility target — this is a
  reference target, not a validated version (N-08). Before introducing
  geometry changes, reproduce the upstream straight-waveguide reference.
  Retain the source spectrum, PML thickness, resolution, and flux traces.
  Compare two vacuum monitor planes in a separate normalization run and
  repeat at a finer mesh. [Meep tutorial](https://meep.readthedocs.io/en/latest/Python_Tutorials/Basics/)
- **openEMS.** Install a matched openEMS and CSXCAD bundle. Run the simple patch tutorial into a fresh directory. Record mesh units, boundaries, port impedance and the frequency of the deepest in-band S11 dip. Repeat with a finer mesh and quantify the dip shift. A single successful import does not validate the solver or the port data. [Patch tutorial](https://docs.openems.de/en/latest/python/openEMS/Tutorials/Simple_Patch_Antenna.html)
- **mufem.** Start with the upstream electrostatics validation case and the supported 0.8.63 wheel. Capture mesh definition, material units, boundary values, solver tolerance, and the analytic observable. Check convergence on a mesh sequence without changing the geometry or physical inputs. [Upstream validation examples](https://github.com/Raiden-Numerics/mufem)
