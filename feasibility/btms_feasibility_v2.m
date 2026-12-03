%% EV battery liquid cooling - feasibility check v2 (literature-based values)
% Each value is tagged [S] read in a source, [W] weak/unverified, [A] assumption.
clear; clc; s = tf('s');
%% UA from Dai & Long (2023), Table 3: Tin, flow [L/min], Tmax, Qmax [kW]
% Caveat: Tmax is not the mean temperature and Tmax/Qmax may not coincide in time.
D = [10 10 55.0 10.6; 15 10 56.0 9.7; 20 10 56.8 8.3; ...
     10 20 54.2 11.3; 15 20 56.0 9.6; 20 20 56.6 9.2];
rho = 1.071; p.cc = 3300;                     % [S] Zhu et al. 2025, 50/50 glycol
md = D(:,2)/60*rho; Gd = 1e3*D(:,4)./(D(:,3)-D(:,1));
UAd = 1./(1./Gd - 1./(2*md*p.cc));
fprintf('UA from table: '); fprintf('%.0f ',UAd);
fprintf('\nmean 10 L/min = %.0f, mean 20 L/min = %.0f W/K, exponent n = %.3f\n', ...
    mean(UAd(1:3)),mean(UAd(4:6)),log(mean(UAd(4:6))/mean(UAd(1:3)))/log(2));
p.UA0 = mean(UAd); p.m0 = 0.18; p.n = 0;      % constant UA; below 10 L/min extrapolated [A]
p.mb = 192*1.101;                             % [S] cell mass Guenter 2022; 96s2p is [A]
p.cb = 1000;                                  % [S] effective cell core, Dagnaw 2026
p.R  = 96/2*1.8e-3;                           % [W] 1.8 mOhm seen only in a search snippet
p.Ns = 96; p.dU = 2e-4;                       % [S] 0.2 mV/K at 50% SOC, Geng et al. (26 Ah cell)
p.mc = 4; p.tp = 2; p.ts = 5; p.Tt = 50;      % [A]
p.lim = [1 20]/60*rho;                        % [A] 1 to 20 L/min
Tref = 30; I0 = 100; Tin0 = 20;

%% Operating point: flow that holds Tb = Tref
UA = @(m) p.UA0*(m/p.m0).^p.n;
Geff = @(m) 1./(1./UA(m) + 1./(2*m*p.cc));
Q0 = p.R*I0^2 + I0*(Tref+273.15)*p.Ns*p.dU;
m0 = fzero(@(m) Geff(m)*(Tref-Tin0)-Q0, [1e-3 50]);
Tc0 = Tref - Q0/UA(m0);
Q200 = p.R*200^2 + 200*(Tref+273.15)*p.Ns*p.dU; disp(['Q at 200 A [W] = ' num2str(Q200)]);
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
wcDes = 0.01;  % chosen from a tuning sweep (wc, PM, Tt); 0.006 missed the settling and undershoot targets
C = pidtune(-G,'PI',wcDes,pidtuneOptions('PhaseMargin',65));   % minus: more flow -> colder
[Gm,Pm,~,wc] = margin(C*-G);
fprintf('Kp=%.4g Ki=%.4g  GM=%.1f dB PM=%.1f deg wc=%.4g rad/s\n',C.Kp,C.Ki,20*log10(Gm),Pm,wc);

%% Nonlinear closed loop: hot start 35 C, current step I0 -> 1.2*I0 at 4000 s
run = @(p,sig) simcl(p,C.Kp,C.Ki,Tref,m0,Tin0,I0,sig);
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

function [t,T,ulog] = simcl(p,Kp,Ki,Tref,m0,Tin,I0,sig)
rng(1); dt = 0.5; t = (0:dt:8000)'; N = numel(t); T = zeros(N,1); ulog = T;
x = [35;25;m0;35]; xi = 0;
for k = 1:N
    I = I0*(1 + 0.2*(t(k)>=4000));
    e = (x(4)+sig*randn) - Tref;
    v = m0 + Kp*e + xi; u = min(max(v,p.lim(1)),p.lim(2));
    xi = xi + dt*(Ki*e + (u-v)/p.Tt);             % back-calculation anti-windup
    k1 = rhs(x,u,I,Tin,p); k2 = rhs(x+dt/2*k1,u,I,Tin,p);
    k3 = rhs(x+dt/2*k2,u,I,Tin,p); k4 = rhs(x+dt*k3,u,I,Tin,p);
    T(k) = x(1); ulog(k) = u;
    x = x + dt/6*(k1+2*k2+2*k3+k4);
end
end
