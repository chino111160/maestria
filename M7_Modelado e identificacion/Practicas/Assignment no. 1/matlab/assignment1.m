%% Assignment no. 1 - 02_LTI_systems.pdf (Minchala, M7 - Modelado e Identificacion)
% 9 problemas: series de tiempo/autocorrelacion (P1), simulacion AR(2) y
% ACF (P2), propiedades de sistemas (P3), convolucion/respuesta al
% escalon (P4), ecuacion en diferencias (P5), periodicidad de
% exponenciales complejas (P6), respuesta en frecuencia (P7), y
% transformada de Fourier de ventanas rectangular y coseno-realzada (P8-P9).
%
% Los problemas 3 y 6, y las partes de derivacion cerrada de 4/5/7/8/9,
% son analiticos: se resuelven en los comentarios/disp() de cada seccion,
% no requieren simulacion. Donde tiene sentido, se verifica numericamente
% el resultado analitico.

clc; clear; close all
if ~exist('figs', 'dir'), mkdir('figs'); end

%% ======================== Problema 1 ========================
% Datos: temperatura z_t de un reactor quimico, medida cada minuto (39 muestras)
z = [200 202 208 204 204 207 207 204 202 199 201 198 200 ...
     202 203 205 207 211 204 206 203 203 201 198 200 206 ...
     207 206 200 203 203 200 200 195 202 204 207 206 200];
N1 = length(z);
t1 = 1:N1;

% a) graficar la serie de tiempo
figure('Name', 'P1a - Serie de tiempo')
plot(t1, z, 'o-', 'LineWidth', 1.5); grid on
xlabel('t (min)'); ylabel('z_t (temperatura)')
title('P1a: Serie de tiempo del reactor')
exportgraphics(gcf, fullfile('figs', 'P1a_serie.png'))

% b) z_{t+1} vs z_t     c) z_{t+2} vs z_t
figure('Name', 'P1b-c - Diagramas de dispersion')
subplot(1,2,1)
scatter(z(1:end-1), z(2:end), 40, 'filled'); grid on
xlabel('z_t'); ylabel('z_{t+1}')
title('P1b: z_{t+1} vs z_t')
subplot(1,2,2)
scatter(z(1:end-2), z(3:end), 40, 'filled'); grid on
xlabel('z_t'); ylabel('z_{t+2}')
title('P1c: z_{t+2} vs z_t')
exportgraphics(gcf, fullfile('figs', 'P1bc_dispersion.png'))

% d) inspeccion visual: en el scatter z_{t+1} vs z_t se ve una tendencia
% positiva clara (nube alargada en diagonal) -> sugiere autocorrelacion
% positiva en el rezago 1; en z_{t+2} vs z_t la nube es mas dispersa/menos
% alineada -> la correlacion decae con el rezago. Se confirma numericamente
% en e).

% e) c0, c1, c2, c3 (autocovarianzas, estimador clasico /N) y r1, r2, r3
mu1 = mean(z);
maxlag = 3;
c = zeros(1, maxlag+1);
for k = 0:maxlag
    c(k+1) = sum((z(1:N1-k) - mu1) .* (z(1+k:N1) - mu1)) / N1;
end
r = c(2:end) / c(1);   % r1, r2, r3

fprintf('--- Problema 1 ---\n')
fprintf('c0 = %.4f, c1 = %.4f, c2 = %.4f, c3 = %.4f\n', c(1), c(2), c(3), c(4))
fprintf('r1 = %.4f, r2 = %.4f, r3 = %.4f\n', r(1), r(2), r(3))
if abs(r(1)) > 2/sqrt(N1)
    fprintf('r1 excede aprox. +-2/sqrt(N)=%.3f -> serie SI autocorrelacionada en el rezago 1\n', 2/sqrt(N1))
else
    fprintf('r1 no excede +-2/sqrt(N)=%.3f -> sin evidencia fuerte de autocorrelacion en el rezago 1\n', 2/sqrt(N1))
end

% f) graficar r_k, k=0,1,2,3  (r0 = 1 por definicion)
figure('Name', 'P1f - ACF')
stem(0:maxlag, [1 r], 'LineWidth', 2); grid on
xlabel('Rezago k'); ylabel('r_k')
title('P1f: Funcion de autocorrelacion muestral (k=0..3)')
exportgraphics(gcf, fullfile('figs', 'P1f_acf.png'))

%% ======================== Problema 2 ========================
% z_t + 0.35 z_{t-1} - 0.20 z_{t-2} = a_t  ->  z_t = -0.35 z_{t-1} + 0.20 z_{t-2} + a_t
% Nota: el enunciado simula N=300 en (a) pero pide comparar con N=200 en
% (b) sin haberlo generado antes -- discrepancia del enunciado. Se generan
% N=70 y N=200 (ademas de N=300) para que la comparacion de (b) tenga sentido
% tal como esta escrita.
rng(2)
phi1 = -0.35; phi2 = 0.20;

z300 = simulateAR2(phi1, phi2, 300, 100);
z200 = simulateAR2(phi1, phi2, 200, 100);
z70  = simulateAR2(phi1, phi2, 70, 100);

pmax2 = 15;
r300 = acfEst(z300, pmax2);
r200 = acfEst(z200, pmax2);
r70  = acfEst(z70, pmax2);

figure('Name', 'P2a - ACF N=300')
ci300 = 1.96/sqrt(300);
stem(0:pmax2, r300, 'LineWidth', 1.5); grid on; hold on
plot([0 pmax2], [ci300 ci300], 'r--', [0 pmax2], [-ci300 -ci300], 'r--')
xlabel('Rezago k'); ylabel('r_k')
title('P2a: ACF de la serie AR(2) simulada, N=300')
exportgraphics(gcf, fullfile('figs', 'P2a_acf_N300.png'))

figure('Name', 'P2b - ACF N=70 vs N=200')
ci70 = 1.96/sqrt(70); ci200 = 1.96/sqrt(200);
subplot(2,1,1)
stem(0:pmax2, r70, 'LineWidth', 1.5); grid on; hold on
plot([0 pmax2], [ci70 ci70], 'r--', [0 pmax2], [-ci70 -ci70], 'r--')
title('P2b: ACF con N=70'); xlabel('Rezago k'); ylabel('r_k')
subplot(2,1,2)
stem(0:pmax2, r200, 'LineWidth', 1.5); grid on; hold on
plot([0 pmax2], [ci200 ci200], 'r--', [0 pmax2], [-ci200 -ci200], 'r--')
title('P2b: ACF con N=200'); xlabel('Rezago k'); ylabel('r_k')
exportgraphics(gcf, fullfile('figs', 'P2b_acf_N70_N200.png'))

fprintf('\n--- Problema 2 ---\n')
fprintf('r1,r2 (N=300) = %.3f, %.3f\n', r300(2), r300(3))
fprintf('r1,r2 (N=200) = %.3f, %.3f\n', r200(2), r200(3))
fprintf('r1,r2 (N=70)  = %.3f, %.3f\n', r70(2), r70(3))
fprintf('Banda de confianza 95%%: N=70 -> +-%.3f, N=200 -> +-%.3f, N=300 -> +-%.3f\n', ci70, ci200, ci300)
fprintf('Con N=70 la ACF estimada es visiblemente mas ruidosa (banda de confianza mas ancha,\n')
fprintf('mas rezagos "significativos" por azar) que con N=200; ambas deberian oscilar en torno\n')
fprintf('a la ACF teorica del AR(2) con phi1=-0.35, phi2=0.20, pero N=200 la aproxima mejor.\n')

%% ======================== Problema 3 ========================
% Analisis de propiedades (estabilidad, causalidad, linealidad,
% invarianza en el tiempo, memoria) -- puramente analitico, sin datos que
% graficar. Ver justificacion completa en el informe / comentarios.
fprintf('\n--- Problema 3 ---\n')
fprintf('a) T(x[n]) = g[n]*x[n], g[n] dado:\n')
fprintf('   Lineal: SI (T(a*x1+b*x2)=g[n](a*x1+b*x2)=a*T(x1)+b*T(x2))\n')
fprintf('   Invariante en el tiempo: NO en general (solo si g[n] es constante)\n')
fprintf('   Causal: SI (y[n] depende solo de x[n])\n')
fprintf('   Sin memoria: SI (y[n] depende solo de x[n], mismo instante)\n')
fprintf('   Estable (BIBO): SI si y solo si g[n] esta acotada (sup|g[n]|<Inf)\n')
fprintf('b) T(x[n]) = x[n] + 3*u[n+1]:\n')
fprintf('   Lineal: NO (T(0)[n]=3*u[n+1]~=0 para n>=-1, viola T(0)=0 -> es afin, no lineal)\n')
fprintf('   Invariante en el tiempo: NO (el termino 3*u[n+1] no se desplaza junto con x[n])\n')
fprintf('   Causal: SI (y[n] depende solo de x[n])\n')
fprintf('   Sin memoria: SI (y[n] depende solo de x[n], mismo instante)\n')
fprintf('   Estable (BIBO): SI (si x[n] acotada, x[n]+3*u[n+1] tambien lo esta, acotado por |x|max+3)\n')

%% ======================== Problema 4 ========================
% h[n] = a^(-n) * u[-n], 0<a<1  (anti-causal, decae para n->-infinito)
% Respuesta al escalon: s[n] = sum_{k=-inf}^{n} h[k]
% Derivacion cerrada (ver informe):
%   s[n] = 1/(1-a)            para n >= 0
%   s[n] = a^(-n) / (1-a)     para n <  0
% Verificacion numerica: truncar la suma anticausal en un rango finito
% pero grande, y comparar contra la formula cerrada.
a4 = 0.6;
nmin = -60; nmax = 20;
n4 = nmin:nmax;
h4 = zeros(size(n4));
h4(n4 <= 0) = a4 .^ (-n4(n4 <= 0));   % h[n] = a^-n para n<=0, 0 en otro caso

s4_numeric = cumsum(h4);              % convolucion con el escalon = suma acumulada de h
s4_analytic = zeros(size(n4));
s4_analytic(n4 >= 0) = 1/(1-a4);
neg = n4 < 0;
s4_analytic(neg) = a4 .^ (-n4(neg)) / (1-a4);

fprintf('\n--- Problema 4 (a=%.2f) ---\n', a4)
fprintf('Formula cerrada: s[n] = 1/(1-a) para n>=0 ; s[n] = a^(-n)/(1-a) para n<0\n')
fprintf('1/(1-a) = %.4f\n', 1/(1-a4))
fprintf('Maxima diferencia numerico vs. analitico (rango truncado): %.2e\n', max(abs(s4_numeric - s4_analytic)))

figure('Name', 'P4 - Respuesta al escalon')
subplot(2,1,1)
stem(n4, h4, 'LineWidth', 1); grid on
xlabel('n'); ylabel('h[n]')
title(sprintf('P4: h[n] = a^{-n}u[-n], a=%.2f', a4))
subplot(2,1,2)
stem(n4, s4_numeric, 'LineWidth', 1); grid on; hold on
plot(n4, s4_analytic, 'r--', 'LineWidth', 1.5)
xlabel('n'); ylabel('s[n]')
legend('numerico (suma truncada)', 'formula cerrada', 'Location', 'southeast')
title('P4: Respuesta al escalon (s[n] = h[n]*u[n])')
exportgraphics(gcf, fullfile('figs', 'P4_step_response.png'))

%% ======================== Problema 5 ========================
% y[n] - 0.75 y[n-1] + 0.125 y[n-2] = 2 x[n-1], x[n]=delta[n], y[n]=0 para n<0
% Formula cerrada (fracciones parciales, raices z=0.5 y z=0.25):
%   y[n] = 8*(0.5^n - 0.25^n) * u[n]
N5 = 20;
n5 = 0:N5;
offset5 = 2;  % arr(i) <-> n = i-1-offset5 ; arr(1)=n=-2, arr(2)=n=-1, arr(3)=n=0, ...
y_arr = zeros(1, N5+1+offset5);
x_arr = zeros(1, N5+1+offset5);
x_arr(offset5+1) = 1;   % x[0]=1 (delta[n]); x[n]=0 para n~=0 (incluye condiciones iniciales n<0)
for i = offset5+1 : length(y_arr)
    y_arr(i) = 0.75*y_arr(i-1) - 0.125*y_arr(i-2) + 2*x_arr(i-1);
end
y5 = y_arr(offset5+1:end);   % n = 0..N5
y5_closed = 8 * (0.5.^n5 - 0.25.^n5);

fprintf('\n--- Problema 5 ---\n')
fprintf('Formula cerrada: y[n] = 8*(0.5^n - 0.25^n), n>=0\n')
fprintf('Primeros valores (recursion):     '); fprintf('%.4f ', y5(1:8)); fprintf('\n')
fprintf('Primeros valores (formula cerrada): '); fprintf('%.4f ', y5_closed(1:8)); fprintf('\n')
fprintf('Maxima diferencia recursion vs. formula cerrada: %.2e\n', max(abs(y5-y5_closed)))

figure('Name', 'P5 - Respuesta al impulso')
stem(n5, y5, 'LineWidth', 1.5); grid on; hold on
plot(n5, y5_closed, 'r--', 'LineWidth', 1)
xlabel('n'); ylabel('y[n]')
legend('recursion', 'formula cerrada')
title('P5: y[n] - 0.75y[n-1] + 0.125y[n-2] = 2x[n-1], x[n]=\delta[n]')
exportgraphics(gcf, fullfile('figs', 'P5_lccde.png'))

%% ======================== Problema 6 ========================
% Periodicidad de exponenciales complejas: x[n]=e^(j*w0*n) es periodica
% sii w0/(2*pi) es racional p/q (en minimos terminos); el periodo minimo
% es N=q.
fprintf('\n--- Problema 6 ---\n')
fprintf('a) x[n]=e^{j*pi*n/6}: w0=pi/6, w0/(2pi)=1/12 (racional) -> periodica, N=12\n')
fprintf('b) x[n]=e^{j*3*pi*n/4}: w0=3pi/4, w0/(2pi)=3/8 (racional, ya en minimos terminos) -> periodica, N=8\n')

n6a = 0:23; x6a = exp(1i*pi*n6a/6);
n6b = 0:15; x6b = exp(1i*3*pi*n6b/4);
figure('Name', 'P6 - Periodicidad')
subplot(2,1,1)
stem(n6a, real(x6a), 'LineWidth', 1); hold on; stem(n6a, imag(x6a), 'LineWidth', 1); grid on
legend('Re', 'Im'); xlabel('n')
title('P6a: x[n]=e^{j\pi n/6}, periodo N=12 (se repite en 12, 24, ...)')
subplot(2,1,2)
stem(n6b, real(x6b), 'LineWidth', 1); hold on; stem(n6b, imag(x6b), 'LineWidth', 1); grid on
legend('Re', 'Im'); xlabel('n')
title('P6b: x[n]=e^{j3\pi n/4}, periodo N=8 (se repite en 8, 16, ...)')
exportgraphics(gcf, fullfile('figs', 'P6_periodicidad.png'))

fprintf('Verificacion numerica: |x[n+12]-x[n]| (caso a) max = %.2e\n', max(abs(x6a(13:end)-x6a(1:end-12))))
fprintf('Verificacion numerica: |x[n+8]-x[n]| (caso b) max = %.2e\n', max(abs(x6b(9:end)-x6b(1:end-8))))

%% ======================== Problema 7 ========================
% H(e^jw) = (1-e^{-j2w}) / (1 + 0.5*e^{-j4w}), x[n]=sin(pi*n/4)
w0_7 = pi/4;
H7 = (1 - exp(-1i*2*w0_7)) / (1 + 0.5*exp(-1i*4*w0_7));
magH7 = abs(H7); phH7 = angle(H7);

fprintf('\n--- Problema 7 ---\n')
fprintf('H(e^{j*pi/4}) = %.4f %+.4fi\n', real(H7), imag(H7))
fprintf('|H| = %.4f (= 2*sqrt(2) = %.4f), fase = %.4f rad (= pi/4 = %.4f)\n', magH7, 2*sqrt(2), phH7, pi/4)
fprintf('y[n] = %.4f * sin(pi*n/4 + %.4f)\n', magH7, phH7)

n7 = 0:20;
x7 = sin(w0_7*n7);
y7 = magH7 * sin(w0_7*n7 + phH7);

figure('Name', 'P7 - Respuesta en frecuencia')
plot(n7, x7, 'o-', n7, y7, 's-', 'LineWidth', 1.5); grid on
xlabel('n'); ylabel('amplitud')
legend('x[n]=sin(\pi n/4)', 'y[n] = |H|sin(\pi n/4 + \angle H)')
title('P7: Entrada y salida del sistema LTI')
exportgraphics(gcf, fullfile('figs', 'P7_respuesta_frecuencia.png'))

%% ======================== Problema 8 ========================
% r[n] = 1 para 0<=n<=M, 0 en otro caso (ventana rectangular)
% R(e^jw) = sum_{n=0}^{M} e^{-jwn} = e^{-jwM/2} * sin(w(M+1)/2)/sin(w/2)
M8 = 10;
w8 = linspace(-pi, pi, 1000);
R8_direct = zeros(size(w8));
for n = 0:M8
    R8_direct = R8_direct + exp(-1i*w8*n);
end
R8_closed = zeros(size(w8));
for k = 1:length(w8)
    if abs(sin(w8(k)/2)) < 1e-12
        R8_closed(k) = M8 + 1;  % limite en w=0
    else
        R8_closed(k) = exp(-1i*w8(k)*M8/2) * sin(w8(k)*(M8+1)/2) / sin(w8(k)/2);
    end
end

fprintf('\n--- Problema 8 (M=%d) ---\n', M8)
fprintf('R(e^jw) = exp(-j*w*M/2) * sin(w(M+1)/2)/sin(w/2)\n')
fprintf('Maxima diferencia |suma directa - formula cerrada|: %.2e\n', max(abs(R8_direct - R8_closed)))

figure('Name', 'P8 - Ventana rectangular')
subplot(2,1,1)
stem(0:M8, ones(1,M8+1), 'LineWidth', 1.5); grid on; xlim([-1 M8+2])
xlabel('n'); ylabel('r[n]')
title(sprintf('P8: ventana rectangular, M=%d', M8))
subplot(2,1,2)
plot(w8, abs(R8_direct), 'LineWidth', 2); hold on
plot(w8, abs(R8_closed), 'r--', 'LineWidth', 1)
grid on; xlabel('\omega'); ylabel('|R(e^{j\omega})|')
legend('suma directa', 'formula cerrada (Dirichlet)')
title('P8: |R(e^{j\omega})|')
exportgraphics(gcf, fullfile('figs', 'P8_ventana_rectangular.png'))

%% ======================== Problema 9 ========================
% w[n] = 0.5*(1-cos(2*pi*n/M)) para 0<=n<=M, 0 en otro caso (ventana coseno-realzada/Hann)
% Usando Euler: w[n] = 0.5*r[n] - 0.25*r[n]*e^{j2pi n/M} - 0.25*r[n]*e^{-j2pi n/M}
% => W(e^jw) = 0.5*R(e^jw) - 0.25*R(e^{j(w-2pi/M)}) - 0.25*R(e^{j(w+2pi/M)})
M9 = M8; % misma longitud que P8 para poder reusar R(.)
w9n = 0:M9;
w9 = 0.5*(1 - cos(2*pi*w9n/M9));

w9freq = linspace(-pi, pi, 1000);
W9_direct = zeros(size(w9freq));
for k = 1:length(w9n)
    W9_direct = W9_direct + w9(k)*exp(-1i*w9freq*w9n(k));
end

Rfun = @(w) arrayfun(@(wi) evalR(wi, M9), w);
shift = 2*pi/M9;
W9_fromR = 0.5*Rfun(w9freq) - 0.25*Rfun(w9freq - shift) - 0.25*Rfun(w9freq + shift);

fprintf('\n--- Problema 9 (M=%d) ---\n', M9)
fprintf('W(e^jw) = 0.5 R(e^jw) - 0.25 R(e^{j(w-2pi/M)}) - 0.25 R(e^{j(w+2pi/M)})\n')
fprintf('Maxima diferencia |DTFT directa - formula via R|: %.2e\n', max(abs(W9_direct - W9_fromR)))

figure('Name', 'P9 - Ventana coseno-realzada')
subplot(2,1,1)
stem(w9n, w9, 'LineWidth', 1.5); grid on
xlabel('n'); ylabel('w[n]')
title(sprintf('P9: ventana coseno-realzada (Hann), M=%d', M9))
subplot(2,1,2)
plot(w9freq, abs(W9_direct), 'LineWidth', 2); hold on
plot(w9freq, abs(W9_fromR), 'r--', 'LineWidth', 1)
grid on; xlabel('\omega'); ylabel('|W(e^{j\omega})|')
legend('DTFT directa', 'via R(e^{j\omega}) desplazada')
title('P9: |W(e^{j\omega})|')
exportgraphics(gcf, fullfile('figs', 'P9_ventana_coseno.png'))

%% ======================== Funciones auxiliares ========================
function zs = simulateAR2(phi1, phi2, N, burn)
    Nt = N + burn;
    a = randn(1, Nt);
    z = zeros(1, Nt);
    for k = 3:Nt
        z(k) = phi1*z(k-1) + phi2*z(k-2) + a(k);
    end
    zs = z(burn+1:end);
end

function r = acfEst(x, pmax)
    N = length(x); mu = mean(x);
    c = zeros(1, pmax+1);
    for k = 0:pmax
        c(k+1) = sum((x(1:N-k)-mu).*(x(1+k:N)-mu)) / N;
    end
    r = c / c(1);
end

function Rv = evalR(w, M)
    if abs(sin(w/2)) < 1e-12
        Rv = M + 1;
    else
        Rv = exp(-1i*w*M/2) * sin(w*(M+1)/2) / sin(w/2);
    end
end
