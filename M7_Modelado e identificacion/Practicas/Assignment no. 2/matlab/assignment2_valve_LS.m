%% Assignment no. 2 (item 3) - Minimos cuadrados (ARX) sobre el dataset de la valvula
% Fuente: 03_parametricModeling.pdf, slide 55/56
%   "Deploy the LS algorithm for the valve data set. Report the estimated
%    parameters and the time-series synthesis for: (a) step input of 5 V,
%    (b) sinusoidal input (amplitud 2.5 V, offset 5 V, f = 0.1 Hz)."
%
% Datos: u = voltaje de control [V], q = flujo [l/min], x = posicion [rad], Ts = 1 s.
% Modelo ARX (slides 15-18):  y_k = a1 y_{k-1} + ... + b1 u_{k-1-d} + ... [+ c]
%   Modelo A: ARX estricto (sin termino constante), condiciones iniciales cero.
%   Modelo B: ARX con termino constante c (absorbe el offset de la valvula),
%             condicion inicial = estado estacionario a u = 2 V (inicio del registro).

clear; clc; close all;
aqui = fileparts(mfilename('fullpath'));
if ~exist(fullfile(aqui,'figs'),'dir'), mkdir(fullfile(aqui,'figs')); end

M  = readmatrix(fullfile(aqui,'data','valveProp.csv'));
u  = M(:,1);  q = M(:,2);  x = M(:,3);  Ts = 1;  N = numel(u);
na = 1; nb = 1;

%% 1) Seleccion del retardo d (na = nb = 1, con constante): minimo J
fprintf('Barrido del retardo d (na=nb=1, modelo B): costo J = sum(e^2)\n');
dgrid = 0:8;  Jq = zeros(size(dgrid));  Jx = Jq;
for i = 1:numel(dgrid)
    [~,Jq(i)] = fitARX(q,u,na,nb,dgrid(i),true);
    [~,Jx(i)] = fitARX(x,u,na,nb,dgrid(i),true);
    fprintf('  d = %d:  J_q = %9.4f   J_x = %9.4f\n', dgrid(i), Jq(i), Jx(i));
end
[~,iq] = min(Jq);  [~,ix] = min(Jx);
d_q = dgrid(iq);  d_x = dgrid(ix);
fprintf('Retardo elegido: d_q = %d, d_x = %d\n\n', d_q, d_x);

%% 2) Estimacion final (modelos A y B) para flujo y posicion
sal = struct('nombre',{'Flujo q [l/min]','Posicion x [rad]'}, ...
             'y',{q,x}, 'd',{d_q,d_x});
for s = 1:2
    y = sal(s).y;  d = sal(s).d;
    [sal(s).thA,sal(s).JA] = fitARX(y,u,na,nb,d,false);
    [sal(s).thB,sal(s).JB] = fitARX(y,u,na,nb,d,true);
    thA = sal(s).thA;  thB = sal(s).thB;
    fprintf('=== %s  (d = %d) ===\n', sal(s).nombre, d);
    fprintf('Modelo A: a1 = %.5f  b1 = %.5f            J = %.4f  Kdc = %.4f\n', ...
            thA(1), thA(2), sal(s).JA, thA(2)/(1-thA(1)));
    fprintf('Modelo B: a1 = %.5f  b1 = %.5f  c = %.5f  J = %.4f  Kdc = %.4f\n', ...
            thB(1), thB(2), thB(3), sal(s).JB, thB(2)/(1-thB(1)));
    % ajuste en simulacion libre sobre todo el registro
    yA = simARX(thA,na,nb,d,false,u,0,0);
    yB = simARX(thB,na,nb,d,true ,u,u(1),y(1));
    fit = @(yh) 100*(1 - norm(y-yh)/norm(y-mean(y)));
    sal(s).fitA = fit(yA);  sal(s).fitB = fit(yB);
    sal(s).yA = yA;  sal(s).yB = yB;
    fprintf('FIT (simulacion libre, registro completo): A = %.1f %%   B = %.1f %%\n\n', ...
            sal(s).fitA, sal(s).fitB);
end

%% 3) Figura 1: datos vs. simulacion libre
t = (0:N-1)'*Ts;
figure('Position',[100 100 1100 600]);
for s = 1:2
    subplot(3,2,[s s+2]); hold on; plot(t,sal(s).y,'k','LineWidth',1);
    plot(t,sal(s).yA,'b--','LineWidth',1.3); plot(t,sal(s).yB,'r','LineWidth',1.3);
    legend('datos','Modelo A','Modelo B','Location','best'); grid on;
    title(sprintf('%s: FIT A = %.1f %%, B = %.1f %%',sal(s).nombre,sal(s).fitA,sal(s).fitB));
    ylabel(sal(s).nombre);
end
subplot(3,2,[5 6]); stairs(t,u,'k'); grid on; xlabel('t [s]'); ylabel('u [V]');
exportgraphics(gcf, fullfile(aqui,'figs','a2_ajuste_datos_matlab.png'),'Resolution',150);

%% 4) Sintesis: escalon de 5 V y senoidal 5 + 2.5 sin(2*pi*0.1*t)
Nsim = 150;  ts = (0:Nsim-1)'*Ts;
casos = {'Escalon 5 V', 5*ones(Nsim,1); ...
         'Senoidal 5 + 2.5 sin(2\pi 0.1 t)', 5 + 2.5*sin(2*pi*0.1*ts)};
sint = struct();
figure('Position',[100 100 1100 700]);
for s = 1:2
    for c = 1:2
        uc = casos{c,2};
        yA = simARX(sal(s).thA,na,nb,sal(s).d,false,uc,0,0);
        thB = sal(s).thB;  yss2 = (thB(2)*2 + thB(3))/(1 - thB(1));   % estacionario del modelo a 2 V
        yB = simARX(thB,na,nb,sal(s).d,true ,uc,2,yss2);
        sint(s,c).yA = yA;  sint(s,c).yB = yB;
        subplot(2,2,(s-1)*2+c); hold on;
        plot(ts,yA,'b--','LineWidth',1.4); plot(ts,yB,'r','LineWidth',1.4);
        yyaxis right; plot(ts,uc,'Color',[.6 .6 .6]); ylabel('u [V]'); yyaxis left;
        grid on; title([sal(s).nombre ' - ' casos{c,1}]); xlabel('t [s]');
        legend('Modelo A (IC=0)','Modelo B (IC=2 V)','u','Location','best');
        fprintf('%s | %s: A final=%.3f  B final=%.3f\n', sal(s).nombre, casos{c,1}, yA(end), yB(end));
    end
end
exportgraphics(gcf, fullfile(aqui,'figs','a2_sintesis_matlab.png'),'Resolution',150);

save(fullfile(aqui,'assignment2_resultados_matlab.mat'),'sal','sint','dgrid','Jq','Jx');

%% ---------------------- funciones locales ------------------------------
function [theta,J] = fitARX(y,u,na,nb,d,bias)
% y_k = a1 y_{k-1}+..+ana y_{k-na} + b1 u_{k-1-d}+..+bnb u_{k-nb-d} [+ c]
km = max(na, nb+d) + 1;  N = numel(y);
rows = km:N;  Phi = zeros(numel(rows), na+nb+bias);
for j = 1:na, Phi(:,j)    = y(rows-j); end
for j = 1:nb, Phi(:,na+j) = u(rows-j-d); end
if bias, Phi(:,end) = 1; end
Y = y(rows);  theta = Phi\Y;  e = Y - Phi*theta;  J = sum(e.^2);
end

function y = simARX(theta,na,nb,d,bias,u,u0,y0)
% Simulacion libre con u0 (entrada previa) y y0 (salida inicial) como pasado.
km = max(na,nb+d) + 1;  N = numel(u);
up = [u0*ones(km,1); u(:)];  yp = zeros(km+N,1);  yp(1:km) = y0;
for k = km+1:km+N
    acc = 0;
    for j = 1:na, acc = acc + theta(j)*yp(k-j); end
    for j = 1:nb, acc = acc + theta(na+j)*up(k-j-d); end
    if bias, acc = acc + theta(end); end
    yp(k) = acc;
end
y = yp(km+1:end);
end
