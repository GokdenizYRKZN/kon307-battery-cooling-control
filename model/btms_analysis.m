%% Linear analysis of btms_model_pi.slx (plain PI baseline): transfer function, open/closed loop, filter comparison
clear; close all; btms_params; mdl = 'btms_model_pi'; load_system(mdl);
figdir = fullfile(fileparts(mfilename('fullpath')),'..','figures'); if ~exist(figdir,'dir'), mkdir(figdir); end
set(groot,'defaultFigureVisible','off','defaultAxesFontSize',10,'defaultLineLineWidth',1.3);

%% 1) Linearize the Simscape model at the operating point (I0, T_ref)
Tb_init = T_ref; Tc_init = T_ref - Q0/UA; I_step = 0;      % model ICs = equilibrium
io = [linio([mdl '/PI_Controller'],1,'openinput'); linio([mdl '/Battery_Cooling_Plant'],1,'output'); ...
      linio([mdl '/Temp_Sensor'],1,'output')];
evalc('Gs = linearize(mdl,io);');
Gsim = minreal(zpk(Gs),1e-6);                     % outputs: Tb, T_meas
% Analytic Jacobian, states [Tb Tc mdot Tm]
A = [(I0*Ns*dUdT-UA)/(mb*cb) UA/(mb*cb) 0 0; UA/(mc*cc) -(UA+2*mdot0*cc)/(mc*cc) -2*cc*(Tc_init-Tin0)/(mc*cc) 0; ...
     0 0 -1/tau_p 0; 1/tau_s 0 0 -1/tau_s];
B = [0;0;1/tau_p;0];
G = zpk(ss(A,B,[0 0 0 1],0)); Gb = zpk(ss(A,B,[1 0 0 0],0));
w = logspace(-5,0,200);
d = max(abs(squeeze(freqresp(Gsim(2),w))./squeeze(freqresp(G,w))-1));
fprintf('G(s) analytic: gain %.6g, poles %s\n',G.K,mat2str(sort(pole(G))',5));
fprintf('Model vs analytic, max relative difference 1e-5..1 rad/s: %.2e\n',d);
fprintf('DC gain %.2f K/(kg/s), dominant time constant %.0f s\n',dcgain(G),-1/max(pole(G)));

%% 2) Open loop: the controller acts on (Tm - Tref), so the loop is L = C*(-G)
s = tf('s'); C = Kp + Ki/s; P = -G; L = C*P; T = feedback(L,1);
[GM,PM,wg,wc] = margin(L);
fprintf('Loop: GM=%.1f dB at %.3g rad/s, PM=%.1f deg at %.3g rad/s\n',20*log10(GM),wg,PM,wc);
cp = pole(T); fprintf('Closed-loop poles: '); fprintf('%s  ',num2str(cp,4).'); fprintf('\n');
for k = 1:numel(cp), fprintf('  %s\n',num2str(cp(k),5)); end
Lk = @(g) feedback(g*L,1); fprintf('Gain where the loop becomes unstable: x%.1f\n',GM);
S = stepinfo(T); fprintf('Linear reference step: rise %.0f s, settle(2%%) %.0f s, overshoot %.1f %%\n',S.RiseTime,S.SettlingTime,S.Overshoot);
f=lightFig(); step(0.01*G,8000); grid on; title('Open loop: response of T_{meas} to +0.01 kg/s flow'); ylabel('\DeltaT [K]'); exportgraphics(f,fullfile(figdir,'openloop_step.png'));
f=lightFig(); margin(P); grid on; exportgraphics(f,fullfile(figdir,'bode_plant.png'));
f=lightFig(); margin(L); grid on; exportgraphics(f,fullfile(figdir,'bode_loop.png'));
f=lightFig(); rlocus(L); hold on; plot(real(cp),imag(cp),'rs','MarkerSize',8); title('Root locus of C(s)(-G(s)), squares: design gain'); exportgraphics(f,fullfile(figdir,'rlocus.png'));
f=lightFig(); rlocus(L); hold on; plot(real(cp),imag(cp),'rs','MarkerSize',8); axis([-0.06 0.02 -0.05 0.05]); title('Root locus (zoom near origin)'); exportgraphics(f,fullfile(figdir,'rlocus_zoom.png'));
f=lightFig(); nyquist(L); axis([-3 1 -3 3]); title('Nyquist of C(s)(-G(s))'); exportgraphics(f,fullfile(figdir,'nyquist.png'));
f=lightFig(); bodemag(feedback(1,L),T,{1e-4,10}); grid on; legend('S','T'); title('Sensitivity functions'); exportgraphics(f,fullfile(figdir,'sensitivity.png'));
nP = sum(real(pole(L))>0); fprintf('Nyquist: open-loop RHP poles=%d, closed-loop RHP poles=%d\n',nP,sum(real(cp)>0));

%% 3) Filter comparison on the nonlinear Simscape model (noise 0.2 C)
btms_params; base = Simulink.SimulationInput(mdl); R = [];
for tf_ = [0.05 5 10 20 40]
    q = base.setVariable('tau_f',tf_);
    evalc('a = sim(q); b = sim(q.setVariable(''noise_std'',0.2));');
    ya = a.yout{1}.Values; u = b.yout{4}.Values; yb = b.yout{1}.Values;
    ia = ya.Time<t_I; k = find(ia & abs(ya.Data-T_ref)>0.5,1,'last');
    Lf = L/(tf_*s+1); [g,pm] = margin(Lf);
    R(end+1,:) = [tf_ pm 20*log10(g) ya.Time(k) T_ref-min(ya.Data(ia)) max(ya.Data(~ia))-T_ref std(u.Data(u.Time>3500&u.Time<4000)) std(yb.Data(yb.Time>3500&yb.Time<4000))];
    fprintf('tau_f=%5.2f PM=%.1f GM=%.1f settle=%.0f under=%.2f dist=%.2f | noise: std(u)=%.4f std(Tb)=%.4f\n',R(end,:));
    if tf_==0.05, u0=u; end; if tf_==10, u1=u; end
end
f=lightFig(); plot(u0.Time,u0.Data,u1.Time,u1.Data); xlim([3500 4000]); grid on; legend('no filter','\tau_f = 10 s'); xlabel('t [s]'); ylabel('flow command [kg/s]'); title('Noise 0.2 C'); exportgraphics(f,fullfile(figdir,'noise_filter.png'));
set(groot,'defaultFigureVisible','remove'); close all

%% 4) How the plant changes with the operating point
for I = [60 100 120 130]
    Q = R_pack*I^2 + I*(T_ref+273.15)*Ns*dUdT; m = fzero(@(m) Geff(m)*(T_ref-Tin0)-Q,[1e-4 50]); Tc = T_ref-Q/UA;
    A2 = A; A2(1,1) = (I*Ns*dUdT-UA)/(mb*cb); A2(2,2) = -(UA+2*m*cc)/(mc*cc); A2(2,3) = -2*cc*(Tc-Tin0)/(mc*cc);
    G2 = ss(A2,B,[0 0 0 1],0); [~,p2,~,w2] = margin(C*-G2);
    fprintf('I=%3d A: flow %.3f kg/s, DC gain %.1f, dominant pole %.5f, loop crossover %.4f rad/s, PM %.1f\n',I,m,dcgain(G2),max(real(pole(G2))),w2,p2);
end

function f = lightFig()
f = figure('Visible','off'); theme(f,'light');
end
