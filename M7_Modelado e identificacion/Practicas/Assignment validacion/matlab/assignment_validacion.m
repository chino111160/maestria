%% Assignment de 07_ModelValidation.pdf (slide 20) - Validacion cruzada y analisis de residuos
% 1) Dividir valveProp (u, q, x; Ts = 1 s) en estimacion (70 %) y validacion (30 %), orden temporal.
% 2) Reajustar el ARX solo en estimacion; FIT (%) en ambos conjuntos, en simulacion y en
%    prediccion a un paso (4 numeros por modelo).
% 3) Residuos e(tau) y correlacion residuo-entrada R_eu(tau), tau = 1..20, con bandas +-1.96/sqrt(N).
% 4) Si no pasa las pruebas, proponer un cambio estructural y mostrar que mejora.
%
% ARX con constante: y_k = a1 y_{k-1}+..+ana y_{k-na} + b1 u_{k-1-d}+..+bnb u_{k-nb-d} + c
% Aqui na = nb = n. El retardo d se elige en el conjunto de estimacion (minimo de J).

clear; clc; close all;
aqui = fileparts(mfilename('fullpath'));
if ~exist(fullfile(aqui,'figs'),'dir'), mkdir(fullfile(aqui,'figs')); end

M = readmatrix(fullfile(aqui,'data','valveProp.csv'));
u = M(:,1);  Y = {M(:,2), M(:,3)};  nombres = {'Flujo q','Posicion x'};  clave = {'q','x'};
N = numel(u);  Ne = floor(0.7*N);  Nv = N - Ne;  L = 20;  chi2crit = 31.4104;   % chi2inv(0.95,20)
fprintf('N = %d: estimacion 1..%d (%d), validacion %d..%d (%d). Banda 95%% = +-%.4f. chi2(20, 0.95) = %.2f\n\n', ...
        N, Ne, Ne, Ne+1, N, Nv, 1.96/sqrt(Nv), chi2crit);

%% Barrido de estructuras n = na = nb = 1,2,3
res = cell(2,3);
for s = 1:2
    fprintf('=== %s ===\n', nombres{s});
    fprintf('n  d | FIT est (sim/pred) | FIT val (sim/pred) |   Q_LB  exc_rho |  Q_xc exc_xc\n');
    for n = 1:3
        R = evaluar(Y{s}, u, n, Ne, L);
        res{s,n} = R;
        fprintf('%d  %d |  %5.1f / %5.1f    |  %5.1f / %5.1f    | %6.1f  %3d     | %5.1f  %3d\n', ...
                n, R.d, R.fe_s, R.fe_p, R.fv_s, R.fv_p, R.Q, R.exc_r, R.Qc, R.exc_c);
    end
    fprintf('\n');
end

%% Modelo base (n = 1) y modelo propuesto (n = 2): parametros
nimp = 2;
for s = 1:2
    for n = [1 nimp]
        R = res{s,n};
        fprintf('%s n=%d d=%d: theta = %s\n', clave{s}, n, R.d, mat2str(R.th', 5));
    end
end

%% Figuras de residuos: fila 1 = modelo base, fila 2 = modelo propuesto
for s = 1:2
    figure('Position',[100 100 1000 650]);
    for m = 1:2
        n = [1 nimp];  R = res{s,n(m)};  band = 1.96/sqrt(Nv);
        subplot(2,2,(m-1)*2+1); stem(1:L,R.r,'filled'); hold on; yline(band,'r--'); yline(-band,'r--');
        grid on; title(sprintf('%s, n=%d: autocorrelacion de e (Q=%.1f)',clave{s},n(m),R.Q));
        xlabel('\tau'); ylim([-1 1]);
        subplot(2,2,(m-1)*2+2); stem(1:L,R.c,'filled'); hold on; yline(band,'r--'); yline(-band,'r--');
        grid on; title(sprintf('%s, n=%d: correlacion e-u (Q=%.1f)',clave{s},n(m),R.Qc));
        xlabel('\tau'); ylim([-1 1]);
    end
    exportgraphics(gcf, fullfile(aqui,'figs',sprintf('v_residuos_%s_matlab.png',clave{s})),'Resolution',150);
end

%% Figura: conjunto de validacion, datos vs. simulacion libre vs. prediccion a un paso
rv = Ne+1:N;
figure('Position',[100 100 1000 650]);
for s = 1:2
    for m = 1:2
        n = [1 nimp];  R = res{s,n(m)};
        subplot(2,2,(s-1)*2+m); hold on; plot(rv,Y{s}(rv),'k','LineWidth',1);
        plot(rv,R.ysim_v,'b--','LineWidth',1.3); plot(rv,R.ypred_v,'r','LineWidth',1);
        grid on; legend('datos','simulacion libre','prediccion 1 paso','Location','best');
        title(sprintf('%s, n=%d: FIT sim %.1f%%, pred %.1f%%',clave{s},n(m),R.fv_s,R.fv_p));
        xlabel('k [muestras]');
    end
end
exportgraphics(gcf, fullfile(aqui,'figs','v_validacion_matlab.png'),'Resolution',150);

save(fullfile(aqui,'validacion_resultados_matlab.mat'),'res');

%% ---------------------- funciones locales ------------------------------
function Phi = regs(y,u,na,nb,d,rows)
Phi = zeros(numel(rows), na+nb+1);
for j = 1:na, Phi(:,j)    = y(rows-j); end
for j = 1:nb, Phi(:,na+j) = u(rows-j-d); end
Phi(:,end) = 1;
end

function yh = simfree(th,y,u,na,nb,d,rows)
% Simulacion libre: dentro de 'rows' la salida es la simulada; antes, la medida.
yy = y;
for k = rows(:)'
    s = th(end);
    for j = 1:na, s = s + th(j)*yy(k-j); end
    for j = 1:nb, s = s + th(na+j)*u(k-j-d); end
    yy(k) = s;
end
yh = yy(rows);
end

function r = acfn(e,L)
e = e - mean(e);  r0 = sum(e.^2);  r = zeros(L,1);
for k = 1:L, r(k) = sum(e(1+k:end).*e(1:end-k))/r0; end
end

function c = xcfn(e,u,rows,L)
e = e - mean(e);  ut = u - mean(u);  n = numel(e);
se = sqrt(sum(e.^2)/n);  su = sqrt(mean(ut.^2));  c = zeros(L,1);
for k = 1:L, c(k) = sum(e(:).*ut(rows(:)-k))/(n*se*su); end
end

function R = evaluar(y,u,n,Ne,L)
N = numel(y);  best = inf;  bd = 0;
for d = 0:8                                   % d se elige solo con el conjunto de estimacion
    km = n+d+1;  re = km:Ne;  Phi = regs(y,u,n,n,d,re);  th = Phi\y(re);
    J = sum((y(re)-Phi*th).^2);  if J < best, best = J; bd = d; end
end
d = bd;  km = n+d+1;  re = km:Ne;  rv = Ne+1:N;
th = regs(y,u,n,n,d,re)\y(re);
fit = @(yy,yh) 100*(1 - norm(yy-yh)/norm(yy-mean(yy)));
Pe = regs(y,u,n,n,d,re)*th;   Pv = regs(y,u,n,n,d,rv)*th;
Se = simfree(th,y,u,n,n,d,re); Sv = simfree(th,y,u,n,n,d,rv);
e = y(rv) - Pv;  Nv = numel(e);  band = 1.96/sqrt(Nv);
r = acfn(e,L);  c = xcfn(e,u,rv,L);
R = struct('n',n,'d',d,'th',th,'fe_s',fit(y(re),Se),'fe_p',fit(y(re),Pe), ...
           'fv_s',fit(y(rv),Sv),'fv_p',fit(y(rv),Pv),'r',r,'c',c, ...
           'Q',Nv*(Nv+2)*sum(r.^2./(Nv-(1:L)')),'Qc',Nv*sum(c.^2), ...
           'exc_r',sum(abs(r)>band),'exc_c',sum(abs(c)>band),'ysim_v',Sv,'ypred_v',Pv);
end
