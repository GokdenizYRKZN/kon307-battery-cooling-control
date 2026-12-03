%% Validate btms_model.slx against an independent RK4 integration, then run the test cases
clear; btms_params; mdl = 'btms_model'; load_system(mdl);

%% 1) Same scenario with RK4 (equations typed independently of the Simulink model)
base = Simulink.SimulationInput(mdl);  % RK4 below includes the filter state
r = getResults(sim(base));
dt = 0.5; t = (0:dt:t_end)'; x = [Tb_init;Tc_init;mdot0;Tb_init;Tb_init]; xi = 0; Tr = zeros(size(t));
rhs = @(x,u,I) [(R_pack*I^2+I*(x(1)+273.15)*Ns*dUdT-UA*(x(1)-x(2)))/(mb*cb); ...
    (UA*(x(1)-x(2))-2*x(3)*cc*(x(2)-Tin0))/(mc*cc); (u-x(3))/tau_p; (x(1)-x(4))/tau_s; (x(4)-x(5))/tau_f];
for k = 1:numel(t)
    I = I0 + I_step*(t(k)>=t_I); e = x(5)-T_ref; dT = max(x(5)-Tin0,1);
    v = R_n*I^2 + I*(T_ref+273.15)*Ns*dUdT + KpQ*e + xi; g = min(max(v/dT,1/(1/UA_n+1/(2*mdot_min*cc))),1/(1/UA_n+1/(2*mdot_max*cc)));
    u = 1/(2*cc*(1/g-1/UA_n)); xi = xi + dt*(KiQ*e + (g*dT-v)/TtQ);
    Tr(k) = x(1);
    k1=rhs(x,u,I); k2=rhs(x+dt/2*k1,u,I); k3=rhs(x+dt/2*k2,u,I); k4=rhs(x+dt*k3,u,I);
    x = x + dt/6*(k1+2*k2+2*k3+k4);
end
[tu,ia] = unique(r.t);
fprintf('Simscape vs RK4: max |dT| = %.4f C\n', max(abs(interp1(tu,r.Tb(ia),t)-Tr)));
i3 = find(r.t<t_I,1,'last');
fprintf('Energy check before step: Qgen=%.2f W vs %.2f W expected at measured Tb\n', ...
    r.Q(i3), R_pack*I0^2+I0*(r.Tb(i3)+273.15)*Ns*dUdT);

%% 2) Test cases
show('nominal',r,t_I,T_ref);
for nm = {'R_pack','mb','UA'}
    for g = [0.9 1.1]
        in = base.setVariable(nm{1}, g*eval(nm{1}));
        show(sprintf('%s x%.1f',nm{1},g), getResults(sim(in)), t_I, T_ref);
    end
end
show('noise 0.2 C', getResults(sim(base.setVariable('noise_std',0.2))), t_I, T_ref);
for d = [2 5]
    q = getResults(sim(base.setVariable('Tin_step',d)));
    w = q.t>=t_Tin;
    fprintf('Tin +%d C at %g s: peak %+.2f C, final error %+.3f C, flow %.3f -> %.3f kg/s (limit %.3f)\n', ...
        d, t_Tin, max(q.Tb(w))-T_ref, q.Tb(end)-T_ref, q.u(find(q.t<t_Tin,1,'last')), q.u(end), mdot_max);
end

function r = getResults(o)
y = o.yout;
r.t = y{1}.Values.Time; r.Tb = y{1}.Values.Data;
r.Q = interp1q_(y{3}.Values,r.t); r.u = interp1q_(y{4}.Values,r.t);
end
function v = interp1q_(ts,t)
if numel(ts.Time)==numel(t), v = ts.Data; else, [a,i]=unique(ts.Time,'last'); v = interp1(a,ts.Data(i),t,'previous','extrap'); end
end
function show(nm,r,tI,Tref)
a = r.t<tI; b = r.t>=tI;
k = find(a & abs(r.Tb-Tref)>0.5,1,'last');
fprintf('%-14s settle=%5.0f s  undershoot=%.2f C  dist.peak=%+.2f C  end err=%+.3f C  std(u)=%.4f\n', ...
    nm, r.t(k), Tref-min(r.Tb(a)), max(r.Tb(b))-Tref, r.Tb(end)-Tref, std(r.u(r.t>3500&r.t<4000)));
end
