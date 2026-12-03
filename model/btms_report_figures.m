%% Figures and extra tests for the report (new controller vs plain PI)
clear; close all; btms_params; figdir = fullfile(fileparts(mfilename('fullpath')),'..','figures');
set(groot,'defaultFigureVisible','off','defaultAxesFontSize',10,'defaultLineLineWidth',1.4);
nw = 'btms_model'; pi_ = 'btms_model_pi'; load_system(nw); load_system(pi_);
N = run1(nw); P = run1(pi_);
f = fig(760,640); tiledlayout(3,1,'TileSpacing','compact');
nexttile; plot(P.t,P.Tb,N.t,N.Tb); yline(30,'k:'); grid on; ylabel('T_b [°C]'); legend('plain PI','new controller'); title('Nominal response: start at 35 °C, current step at 4000 s');
nexttile; plot(P.t,P.u,N.t,N.u); yline(mdot_max,'k:'); grid on; ylabel('flow command [kg/s]');
nexttile; plot(N.t,N.Q); grid on; ylabel('Q_{gen} [W]'); xlabel('t [s]'); save_(f,figdir,'r_nominal');
%% +-10 % cases
f = fig(760,560); tiledlayout(2,1,'TileSpacing','compact'); M = {pi_,nw}; tt = {'Plain PI','New controller'};
for m = 1:2, nexttile; hold on; grid on; lg = {};
  for nm = {'R_pack','mb','UA'}, for g = [.9 1.1]
    r = run1(M{m},nm{1},g*eval(nm{1})); plot(r.t,r.Tb); lg{end+1} = sprintf('%s x%.1f',strrep(nm{1},'_pack',''),g); %#ok<*SAGROW>
  end, end
  yline([29.5 30.5],'k:'); xline(900,'k--'); xlim([0 2500]); ylim([29.2 32]); ylabel('T_b [°C]'); title([tt{m} ': each parameter changed by ±10 %']); if m==1, legend(lg,'NumColumns',2); end
end, xlabel('t [s]'); save_(f,figdir,'r_uncertainty');
%% inlet temperature
f = fig(760,560); tiledlayout(2,1,'TileSpacing','compact'); ax1 = nexttile; hold on; grid on; ax2 = nexttile; hold on; grid on;
for m = 1:2, for d = [2 5], r = run1(M{m},'Tin_step',d); plot(ax1,r.t,r.Tb,'DisplayName',sprintf('%s, +%d °C',tt{m},d)); plot(ax2,r.t,r.u); end, end
xlim(ax1,[5800 8000]); xlim(ax2,[5800 8000]); legend(ax1,'Location','northwest'); ylabel(ax1,'T_b [°C]'); ylabel(ax2,'flow command [kg/s]'); xlabel(ax2,'t [s]'); yline(ax2,mdot_max,'k:','pump limit'); title(ax1,'Coolant inlet temperature step at 6000 s'); save_(f,figdir,'r_inlet');
%% noise
a = run1(pi_,'noise_std',.2); b = run1(nw,'noise_std',.2); f = fig(760,380); plot(a.t,a.u,b.t,b.u); xlim([3500 3990]); ylim([0.03 0.06]); grid on; legend('plain PI','new controller'); ylabel('flow command [kg/s]'); xlabel('t [s]'); title('Measurement noise 0.2 °C, both with 10 s filter'); save_(f,figdir,'r_noise');
k = a.t>3500&a.t<4000; k2 = b.t>3500&b.t<4000; fprintf('noise: std(u) PI %.4f new %.4f | std(Tb) PI %.4f new %.4f\n',std(a.u(k)),std(b.u(k2)),std(a.Tb(k)),std(b.Tb(k2)));
%% sensor errors
f = fig(760,420); hold on; grid on; lg = {};
for c = {{'I_meas_gain',1.05},{'I_meas_gain',.95},{'I_meas_gain',1.1},{'I_meas_gain',.9},{'Tin_meas_bias',1},{'Tin_meas_bias',-1},{'Tin_meas_bias',2},{'Tin_meas_bias',-2}}
  r = run1(nw,c{1}{1},c{1}{2}); i1 = r.t<t_I; k = find(i1&abs(r.Tb-30)>.5,1,'last');
  fprintf('%s=%.2f: settle %.0f under %.2f dist %.2f end err %+.3f\n',c{1}{1},c{1}{2},r.t(k),30-min(r.Tb(i1)),max(r.Tb(~i1))-30,r.Tb(end)-30);
  if any(c{1}{2}==[1.1 .9 2 -2]), plot(r.t,r.Tb);
    if c{1}{1}(1)=='I', lg{end+1} = sprintf('current reading x%g',c{1}{2}); else, lg{end+1} = sprintf('inlet reading %+d °C',c{1}{2}); end, end
end, xlim([0 6000]); ylim([29 31.5]); yline([29.5 30.5],'k:'); legend(lg,'NumColumns',2); ylabel('T_b [°C]'); xlabel('t [s]'); title('New controller with sensor errors'); save_(f,figdir,'r_sensor_error');
%% loop of the new controller over operating points
io = linio([nw '/PI_Controller'],1,'looptransfer'); f = fig(760,560); hold on;
for I = [100 120 130]
  btms_params; I0 = I; I_step = 0; Tb_init = T_ref; Q0 = R_pack*I^2+I*(T_ref+273.15)*Ns*dUdT; mdot0 = fzero(@(m) Geff(m)*(T_ref-Tin0)-Q0,[1e-3 50]); Tc_init = T_ref-Q0/UA;
  evalc('L = -linearize(nw,io);'); L.InputName = ''; L.OutputName = ''; bode(L,{1e-4,1}); hold on; [g,p] = margin(L); fprintf('I=%d GM %.1f PM %.1f\n',I,20*log10(g),p);
end, grid on; legend('100 A','120 A','130 A'); title('Loop of the new controller'); save_(f,figdir,'r_bode_new');
d = fullfile(figdir); print(['-s' nw],'-dpng','-r130',fullfile(d,'m_root.png')); print(['-s' nw '/Battery_Cooling_Plant'],'-dpng','-r110',fullfile(d,'m_plant.png')); print(['-s' nw '/PI_Controller'],'-dpng','-r130',fullfile(d,'m_controller.png'));
set(groot,'defaultFigureVisible','remove'); close all
function r = run1(m,varargin)
q = Simulink.SimulationInput(m); if ~isempty(varargin), q = q.setVariable(varargin{:}); end
evalc('o = sim(q);'); y = o.yout; r.t = y{1}.Values.Time; r.Tb = y{1}.Values.Data;
g = @(v) interp1u(v.Values,r.t); r.Q = g(y{3}); r.u = g(y{4});
end
function v = interp1u(ts,t), if numel(ts.Time)==numel(t), v = ts.Data; else, [a,i] = unique(ts.Time,'last'); v = interp1(a,ts.Data(i),t,'previous','extrap'); end, end
function f = fig(w,h), f = figure('Position',[50 50 w h]); theme(f,'light'); end
function save_(f,d,n), exportgraphics(f,fullfile(d,[n '.png']),'Resolution',160); end
