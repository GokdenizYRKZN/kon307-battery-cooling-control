%% Controller study (RK4). A: PI on flow. B: PI on heat + flow inversion. C: B + current feedforward
clear; addpath(fullfile(fileparts(mfilename('fullpath')),'..','model')); btms_params;
p = struct('R',R_pack,'mb',mb,'UA',UA,'cb',cb,'mc',mc,'cc',cc,'Ns',Ns,'dUdT',dUdT,'tp',tau_p,'ts',tau_s, ...
    'tf',tau_f,'lo',mdot_min,'hi',mdot_max,'Tref',T_ref,'m0',mdot0,'Q0',Q0,'UAn',UA,'Rn',R_pack);
J = {};
for wc = [0.006 0.008 0.01 0.015 0.02], for Ti = [300 465 800 1500 3000], for Tt = [10 50 200]
    kA = 0.1368*wc/0.01; J(end+1,:) = {'A',kA,kA/Ti,Tt}; %#ok<*SAGROW>
    kB = mb*cb*wc;       J(end+1,:) = {'B',kB,kB/Ti,Tt}; J(end+1,:) = {'C',kB,kB/Ti,Tt};
end,end,end
res = zeros(size(J,1),5);
for j = 1:size(J,1)
    W = [];
    for c = {{'none',1},{'R',.9},{'R',1.1},{'mb',.9},{'mb',1.1},{'UA',.9},{'UA',1.1}}
        q = p; if ~strcmp(c{1}{1},'none'), q.(c{1}{1}) = q.(c{1}{1})*c{1}{2}; end
        W(end+1,:) = score(q,J(j,:),0,0);
    end
    res(j,:) = [max(W(:,1)) max(W(:,2)) max(W(:,3)) max(W(:,4)) W(1,1)];
end
ok = res(:,1)<=900 & res(:,2)<=1 & res(:,3)<=1 & res(:,4)<=0.1;
for t = 'ABC', k = strcmp(J(:,1),t); fprintf('%s: %d of %d settings meet all targets in nominal and all +-10%% cases\n',t,sum(ok&k),sum(k)); end
fprintf('\nBest per type (worst-case settling among +-10%% cases, then noise and Tin tests)\n');
for t = 'ABC'
    k = find(ok & strcmp(J(:,1),t)); if isempty(k), k = find(strcmp(J(:,1),t)); end
    r = zeros(numel(k),7);
    for n = 1:numel(k)
        [~,su] = score(p,J(k(n),:),0.2,0);
        [~,~,tin] = score(p,J(k(n),:),0,2); r(n,:) = [k(n) res(k(n),1:3) su tin];
    end
    [~,o] = sort(r(:,5)); % lowest noise on flow command first
    for n = o(1:min(4,numel(o)))'
        fprintf('%s Kp=%.4g Ki=%.4g Tt=%g | worst settle %.0f under %.2f dist %.2f | std(u) %.4f | Tin+2: peak %.2f end err %.3f\n', ...
            t,J{r(n,1),2:4},r(n,2:4),r(n,5),r(n,6),r(n,7));
    end
end

function [w,su,tin] = score(q,s,sig,dTin)
rng(1); dt = 0.5; t = (0:dt:8000)'; N = numel(t); T = zeros(N,1); u = T;
ty = s{1}; Kp = s{2}; Ki = s{3}; Tt = s{4};
x = [35;25;q.m0;35;35]; xi = q.m0; if ty~='A', xi = q.Q0; end
if ty=='C', xi = 0; end
G = @(m) 1/(1/q.UAn+1/(2*m*q.cc)); Glo = G(q.lo); Ghi = G(q.hi);
f = @(x,u,I,Ti) [(q.R*I^2+I*(x(1)+273.15)*q.Ns*q.dUdT-q.UA*(x(1)-x(2)))/(q.mb*q.cb); ...
    (q.UA*(x(1)-x(2))-2*x(3)*q.cc*(x(2)-Ti))/(q.mc*q.cc); (u-x(3))/q.tp; (x(1)-x(4))/q.ts; 0];
nz = 0;
for k = 1:N
    I = 100+20*(t(k)>=4000); Ti = 20+dTin*(t(k)>=6000);
    if sig>0, nz = sig*randn; end
    e = x(5)-q.Tref;
    if ty=='A'
        v = Kp*e+xi; uu = min(max(v,q.lo),q.hi); xi = xi+dt*(Ki*e+(uu-v)/Tt);
    else
        ff = 0; if ty=='C', ff = q.Rn*I^2+I*(q.Tref+273.15)*q.Ns*q.dUdT; end
        v = ff+Kp*e+xi; d = max(x(5)-Ti,1); g = min(max(v/d,Glo),Ghi);
        uu = 1/(2*q.cc*(1/g-1/q.UAn)); xi = xi+dt*(Ki*e+(g*d-v)/Tt);
    end
    T(k) = x(1); u(k) = uu;
    k1=f(x,uu,I,Ti); k2=f(x+dt/2*k1,uu,I,Ti); k3=f(x+dt/2*k2,uu,I,Ti); k4=f(x+dt*k3,uu,I,Ti);
    x = x+dt/6*(k1+2*k2+2*k3+k4);
    x(5) = x(5)+dt/q.tf*(x(4)+nz-x(5));
end
a = t<4000; b = t>=4000 & t<6000; k = find(a&abs(T-q.Tref)>0.5,1,'last');
w = [t(k) q.Tref-min(T(a)) max(T(b))-q.Tref abs(T(find(t<6000,1,'last'))-q.Tref)];
su = std(u(t>3500&t<4000)); tin = [max(T(t>=6000))-q.Tref abs(T(end)-q.Tref)];
end
