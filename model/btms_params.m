%% Parameters for btms_model.slx - see ../parameters.md for sources and status
% [S] read in a source, [W] weak/unverified, [A] assumption, [C] calculated
rho_c    = 1.071;            % [S] coolant density [kg/L]
cc       = 3300;             % [S] coolant specific heat [J/(kg K)]
Ns       = 96;               % [A] series cells
Np       = 2;                % [A] parallel cells
m_cell   = 1.101;            % [S] cell mass [kg]
mb       = Ns*Np*m_cell;     % [C] battery mass [kg]
cb       = 1000;             % [S] battery specific heat [J/(kg K)]
R_cell   = 1.8e-3;           % [W] cell resistance [ohm]
R_pack   = Ns/Np*R_cell;     % [C] pack resistance [ohm]
dUdT     = 2e-4;             % [S] entropic coefficient per cell [V/K]
OCV_pack = Ns*3.7;           % [A] open-circuit voltage [V] (no effect on heat)
UA       = 282.8;            % [C] battery-to-coolant conductance [W/K]
mc       = 4;                % [A] coolant mass in plate [kg]
tau_p    = 2;                % [A] pump time constant [s]
tau_s    = 5;                % [A] sensor time constant [s]
mdot_min = 1/60*rho_c;       % [A] 1 L/min  [kg/s]
mdot_max = 20/60*rho_c;      % [A] 20 L/min [kg/s]

%% Scenario
T_ref   = 30;                % set point [degC]
Tb_init = 35;                % initial battery temperature [degC]
Tc_init = 25;                % initial coolant temperature [degC]
I0      = 100;               % battery current [A]
I_step  = 20;  t_I = 4000;   % current step [A], time [s]
Tin0    = 20;                % coolant inlet temperature [degC]
Tin_step = 0;  t_Tin = 6000; % inlet temperature step [degC], time [s]
noise_std = 0; noise_Ts = 0.5; % sensor noise std [degC], sample time [s]
t_end   = 8000;

%% Operating point: flow that holds T_ref at I0
Q0    = R_pack*I0^2 + I0*(T_ref+273.15)*Ns*dUdT;
Geff  = @(m) 1./(1/UA + 1./(2*m*cc));
mdot0 = fzero(@(m) Geff(m)*(T_ref-Tin0)-Q0, [1e-3 50]);

%% PI controller (tuned in ../feasibility/btms_feasibility_v2.m)
Kp = 0.1368;  Ki = 0.0002941;  % [kg/s/K], [kg/s/K/s]
Kb = 1/50;                     % back-calculation gain [1/s]

%% Measurement filter (first order, inside PI_Controller)
tau_f = 10;                    % [s] chosen in btms_analysis.m (0.05 = practically no filter)

%% Heat-domain controller (btms_model.slx); Kp, Ki, Kb above belong to btms_model_pi.slx
KpQ = 1268;  KiQ = 2.728;      % [W/K], [W/K/s] from ../feasibility/btms_controller_study.m
TtQ = 50;                      % [s] back-calculation time constant
UA_n = UA; R_n = R_pack;       % controller's nominal values (stay fixed in +-10% tests)

%% Errors of the current and inlet-temperature sensors seen by the controller
I_meas_gain = 1;  Tin_meas_bias = 0;   % 1 and 0 = ideal sensors
