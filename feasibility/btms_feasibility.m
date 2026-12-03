%% SUPERSEDED by btms_feasibility_v2.m: every value here is an assumption
%% EV battery liquid cooling - feasibility check (NOT the final project model)
% States : Tb (battery), Tc (mean coolant in plate), md (actual flow), Tm (sensor)
% Input  : commanded coolant flow [kg/s];  Disturbances: I [A], Tin [degC]
% ALL NUMERIC VALUES BELOW ARE ASSUMPTIONS. Replace them with sourced values.
clear; clc; s = tf('s');
p.mb = 350;   p.cb = 1000;      % battery mass [kg], specific heat [J/kgK]
p.R  = 0.08;  p.Ns = 96;        % pack resistance [ohm], series cells [-]
p.dU = 1e-4;                    % entropic coefficient per cell [V/K]
p.mc = 4;     p.cc = 3400;      % coolant mass in plate [kg], specific heat [J/kgK]
p.UA0 = 1000; p.m0 = 0.30;      % UA [W/K] at flow m0 [kg/s]
p.n  = 0.8;                     % UA = UA0*(m/m0)^n
p.tp = 2;     p.ts = 5;         % pump and sensor time constants [s]
p.lim = [0.02 0.40];            % flow limits [kg/s]
Tref = 30; I0 = 200; Tin0 = 20;

%% Operating point: flow that holds Tb = Tref
UA = @(m) p.UA0*(m/p.m0).^p.n;
Geff = @(m) 1./(1./UA(m) + 1./(2*m*p.cc));
Q0 = p.R*I0^2 + I0*(Tref+273.15)*p.Ns*p.dU;
m0 = fzero(@(m) Geff(m)*(Tref-Tin0)-Q0, [1e-3 5]);
Tc0 = Tref - Q0/UA(m0);
fprintf('Q0=%.0f W, flow=%.3f kg/s, Tc=%.2f C, Q capacity at max flow=%.0f W\n', ...
    Q0, m0, Tc0, Geff(p.lim(2))*(Tref-Tin0));

%% Numerical linearization  (input: flow command, output: measured Tb)
f = @(x,u,I,Tin) rhs(x,u,I,Tin,p);
x0 = [Tref;Tc0;m0;Tref]; A = zeros(4); B = zeros(4,1);
for k = 1:4
    d = zeros(4,1); d(k) = 1e-5;
    A(:,k) = (f(x0+d,m0,I0,Tin0)-f(x0-d,m0,I0,Tin0))/2e-5;
end
B(:) = (f(x0,m0+1e-5,I0,Tin0)-f(x0,m0-1e-5,I0,Tin0))/2e-5;
fprintf('rhs residual at op. point: %.2e\n', norm(f(x0,m0,I0,Tin0)));
G = ss(A,B,[0 0 0 1],0);
fprintf('Plant: gain %.4g, zeros %s, poles %s\n',zpk(G).K,mat2str(zero(G)',4),mat2str(pole(G)',4));
wcDes = 0.006;  % faster than the pidtune default (0.0021 rad/s)
C = pidtune(-G,'PI',wcDes,pidtuneOptions('PhaseMargin',65));   % minus: more flow -> colder
[Gm,Pm,~,wc] = margin(C*-G);
fprintf('Kp=%.4g Ki=%.4g  GM=%.1f dB PM=%.1f deg wc=%.4g rad/s\n',C.Kp,C.Ki,20*log10(Gm),Pm,wc);

%% Nonlinear closed loop: hot start 35 C, current step 200->240 A at 4000 s
run = @(p,sig) simcl(p,C.Kp,C.Ki,Tref,m0,Tin0,sig);
[t,T,u] = run(p,0); report('nominal',t,T,u);
names = {'R','mb','UA0'};
for k = 1:3
    for g = [0.9 1.1]
        q = p; q.(names{k}) = g*q.(names{k});
        [t,T,u] = run(q,0); report(sprintf('%s x%.1f',names{k},g),t,T,u);
    end
end
[t,T,u] = run(p,0.2); report('noise std 0.2 C',t,T,u);

function report(nm,t,T,u)
a = t<4000; b = t>=4000;
out = find(a & abs(T-30)>0.5,1,'last'); if isempty(out), ts=0; else, ts=t(out); end
fprintf(['%-16s settle(+-0.5C)=%5.0f s undershoot=%.2f C | dist. peak=%+.2f C ' ...
    'end err=%+.3f C | u range %.3f-%.3f, std(u,last 500 s before step)=%.4f\n'], nm, ts, ...
    30-min(T(a)), max(T(b))-30, T(end)-30, min(u), max(u), std(u(t>3500 & t<4000)));
end

function dx = rhs(x,u,I,Tin,p)
UA = p.UA0*(x(3)/p.m0)^p.n;
Qg = p.R*I^2 + I*(x(1)+273.15)*p.Ns*p.dU;
Qc = UA*(x(1)-x(2));
dx = [(Qg-Qc)/(p.mb*p.cb);
      (Qc-2*x(3)*p.cc*(x(2)-Tin))/(p.mc*p.cc);
      (u-x(3))/p.tp;
      (x(1)-x(4))/p.ts];
end

function [t,T,ulog] = simcl(p,Kp,Ki,Tref,m0,Tin,sig)
rng(1); dt = 0.5; t = (0:dt:8000)'; N = numel(t); T = zeros(N,1); ulog = T;
x = [35;25;m0;35]; xi = 0;
for k = 1:N
    I = 200 + 40*(t(k)>=4000);
    e = (x(4)+sig*randn) - Tref;
    v = m0 + Kp*e + xi; u = min(max(v,p.lim(1)),p.lim(2));
    xi = xi + dt*(Ki*e + (u-v)/50);             % back-calculation anti-windup
    k1 = rhs(x,u,I,Tin,p); k2 = rhs(x+dt/2*k1,u,I,Tin,p);
    k3 = rhs(x+dt/2*k2,u,I,Tin,p); k4 = rhs(x+dt*k3,u,I,Tin,p);
    T(k) = x(1); ulog(k) = u;
    x = x + dt/6*(k1+2*k2+2*k3+k4);
end
end
