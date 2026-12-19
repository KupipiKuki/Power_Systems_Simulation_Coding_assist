function result = run_simscape_rc(outputDir)
%RUN_SIMSCAPE_RC Build and simulate a source-driven Simscape RC transient.
% Requires MATLAB R2025a or later, Simulink, and Simscape. Foundation
% Electrical blocks are used; no Specialized Power Systems blocks are used.
% This script has source-review evidence only until run in the target release.
arguments
    outputDir (1,1) string = ""
end

% Model: 1 V step -> R=1 kohm -> C=1 uF to ground. Expected tau=1 ms.
% Step is delayed by 1 ms so the zero-initial-voltage equilibrium is
% consistent before excitation. Compare Vc(t) with Vin*(1-exp(-(t-ts)/(R*C))).
if strlength(outputDir) == 0
    outputDir = string(tempname);
end

R = 1e3; C = 1e-6; Vin = 1; tStep = 1e-3; tau = R*C;
stopTime = tStep + 5*tau; maxStep = tau/100; tolerance = 2e-2; % 2% of Vin max absolute voltage error

% Detect required products and licenses before touching model files.
installed = ver;
productNames = string({installed.Name});
missing = strings(0,1);
if ~any(contains(lower(productNames), "simulink")), missing(end+1) = "Simulink"; end
if ~any(contains(lower(productNames), "simscape")), missing(end+1) = "Simscape"; end
if ~isempty(missing)
    error("SimscapeRC:MissingProducts", "Required products not detected by ver: %s", strjoin(missing, ", "));
end
if ~license("test", "Simulink")
    error("SimscapeRC:MissingLicense", "A usable Simulink license was not detected.");
end
if ~license("test", "Simscape")
    error("SimscapeRC:MissingLicense", "A usable Simscape license was not detected.");
end
if isempty(which("simscape.addConnection"))
    error("SimscapeRC:MissingConnectionAPI", "MATLAB %s did not resolve simscape.addConnection on its path. Confirm the installed Simscape release and path.", version);
end

if ~isfolder(outputDir), mkdir(outputDir); end
modelName = "simscape_rc_pilot";
modelFile = fullfile(outputDir, modelName + ".slx");
if isfile(modelFile)
    error("SimscapeRC:RefusingOverwrite", "Model already exists; refusing to overwrite: %s", modelFile);
end
if isfile(fullfile(outputDir, "simscape_rc_results.mat"))
    error("SimscapeRC:RefusingOverwrite", "Results already exist; refusing to overwrite.");
end

mdl = char(modelName);
new_system(mdl);
cleanup = onCleanup(@() close_system(mdl, 0));
try
    add_block("fl_lib/Electrical/Electrical Sources/Controlled Voltage Source", mdl + "/Source", Position=[40 120 95 170]);
    add_block("fl_lib/Electrical/Electrical Elements/Resistor", mdl + "/R", Position=[180 125 230 165]);
    add_block("fl_lib/Electrical/Electrical Elements/Capacitor", mdl + "/C", Position=[320 180 370 220]);
    add_block("fl_lib/Electrical/Electrical Sensors/Voltage Sensor", mdl + "/VcSensor", Position=[320 70 370 120]);
    add_block("fl_lib/Electrical/Electrical Elements/Electrical Reference", mdl + "/Ground", Position=[160 260 190 290]);
    add_block("nesl_utility/Solver Configuration", mdl + "/Solver Configuration", Position=[55 270 105 305]);
    add_block("simulink/Sources/Step", mdl + "/InputStep", Position=[35 25 65 55]);
    add_block("nesl_utility/Simulink-PS Converter", mdl + "/InputConverter", Position=[110 20 155 60]);
    add_block("nesl_utility/PS-Simulink Converter", mdl + "/OutputConverter", Position=[420 80 465 115]);
    add_block("simulink/Sinks/To Workspace", mdl + "/LogVc", Position=[510 80 570 115]);

    set_param(mdl + "/R", "R", string(R));
    set_param(mdl + "/C", "c", string(C), "r", "0", "g", "0");
    set_param(mdl + "/InputStep", "Time", string(tStep), "Before", "0", "After", string(Vin));
    set_param(mdl + "/InputConverter", "Unit", "V", "FilteringAndDerivatives", "zero");
    set_param(mdl + "/OutputConverter", "Unit", "V");
    set_param(mdl + "/LogVc", "VariableName", "vc", "SaveFormat", "Timeseries");
    set_param(mdl, "StopTime", string(stopTime), "Solver", "ode15s", "MaxStep", string(maxStep), ...
        "ReturnWorkspaceOutputs", "on");

    % Physical connections: source + -> R -> C+; source -, C-, sensor- -> ground.
    simscape.addConnection(mdl + "/Source", "p", mdl + "/R", "p");
    simscape.addConnection(mdl + "/R", "n", mdl + "/C", "p");
    simscape.addConnection(mdl + "/C", "n", mdl + "/Ground", "V");
    simscape.addConnection(mdl + "/Source", "n", mdl + "/Ground", "V");
    simscape.addConnection(mdl + "/VcSensor", "p", mdl + "/C", "p");
    simscape.addConnection(mdl + "/VcSensor", "n", mdl + "/Ground", "V");
    simscape.addConnection(mdl + "/Solver Configuration", "port", mdl + "/Ground", "V");

    % Use documented Simulink connectors for ordinary signals and the
    % R2025a+ physical-port API for physical-signal connections.
    Simulink.connectBlocks(mdl + "/InputStep", mdl + "/InputConverter");
    simscape.addConnection(mdl + "/InputConverter", "output", mdl + "/Source", "vT");
    simscape.addConnection(mdl + "/VcSensor", "V", mdl + "/OutputConverter", "input");
    Simulink.connectBlocks(mdl + "/OutputConverter", mdl + "/LogVc");
    save_system(mdl, modelFile);
    simOut = sim(mdl);
    vc = simOut.get("vc");
    t = vc.Time(:); measured = squeeze(vc.Data); measured = measured(:);
    analytic = zeros(size(t)); active = t >= tStep;
    analytic(active) = Vin * (1 - exp(-(t(active)-tStep)/tau));
    maxAbsError = max(abs(measured-analytic));
    passed = maxAbsError <= tolerance;
    result = struct("status", "executed", "pass", passed, "model", modelFile, ...
        "matlabVersion", version, "R_ohm", R, "C_F", C, "Vin_V", Vin, ...
        "stepTime_s", tStep, "tau_s", tau, "stopTime_s", stopTime, ...
        "solver", "ode15s", "maxStep_s", maxStep, "tolerance_V", tolerance, ...
        "maxAbsError_V", maxAbsError, "samples", numel(t));
    save(fullfile(outputDir, "simscape_rc_results.mat"), "result", "t", "measured", "analytic");
    if ~passed
        error("SimscapeRC:AnalyticCheckFailed", "Max |Vc-Vanalytic| %.6g V exceeds %.6g V.", maxAbsError, tolerance);
    end
catch cause
    rethrow(cause);
end
end


