%% Stability margins over operating points and combined +-10% cases for btms_model.slx
clear; btms_params; mdl = 'btms_model'; load_system(mdl);
io = linio([mdl '/PI_Controller'],1,'looptransfer');
for I = [70 100 120 130]
    btms_params; I0 = I; I_step = 0; Tb_init = T_ref;
    Q0 = R_pack*I0^2 + I0*(T_ref+273.15)*Ns*dUdT;
    mdot0 = fzero(@(m) Geff(m)*(T_ref-Tin0)-Q0,[1e-3 50]); Tc_init = T_ref-Q0/UA;
    evalc('L = -linearize(mdl,io);'); [g,p,~,w] = margin(L);
    fprintf('I=%3d A flow %.3f: GM %.1f dB, PM %.1f deg, crossover %.4f rad/s, stable=%d\n',I,mdot0,20*log10(g),p,w,isstable(feedback(L,1)));
end
btms_params; base = Simulink.SimulationInput(mdl); bad = 0;
for a = [.9 1.1], for b = [.9 1.1], for c = [.9 1.1]
    q = base.setVariable('R_pack',a*R_pack).setVariable('mb',b*mb).setVariable('UA',c*UA);
    evalc('o = sim(q);'); y = o.yout{1}.Values; i1 = y.Time<t_I;
    k = find(i1 & abs(y.Data-T_ref)>0.5,1,'last'); d = [y.Time(k) T_ref-min(y.Data(i1)) max(y.Data(~i1))-T_ref abs(y.Data(end)-T_ref)];
    bad = bad + ~(d(1)<=900 && d(2)<=1 && d(3)<=1 && d(4)<=0.1);
    fprintf('R x%.1f mb x%.1f UA x%.1f: settle %.0f s, undershoot %.2f, dist %.2f, end err %.3f\n',a,b,c,d);
end,end,end
fprintf('Combined cases missing a target: %d of 8\n',bad);
