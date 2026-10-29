%% Leccion 6 - Frecuencia, sinusoides y transformada de Fourier
% Parte 1: la sinusoide discreta (amplitud, frecuencia, fase) y por que w y w+2*pi son lo mismo
% Parte 2: respuesta en frecuencia H(w): lo que un sistema LTI hace con cada "tono"
% Parte 3: transformada de Fourier de una senal: ventanas rectangular y de coseno realzado (Problemas 8 y 9)
% Parte 4: periodograma: encontrar la frecuencia de una sinusoide escondida en ruido
% Parte 5: tu valvula: ¿por que la sinusoide de 0.1 Hz casi no se nota en la salida?
% Solo MATLAB base.

clear; clc; close all
rng(1);

%% PARTE 1: la sinusoide discreta  x[n] = A sin(w0 n + fase)
w0 = pi/4;                                   % frecuencia en radianes por muestra
fprintf('PARTE 1: w0 = pi/4 rad/muestra\n');
fprintf('   ciclos por muestra f = w0/(2 pi) = %.3f  ->  periodo = %d muestras\n', w0/(2*pi), round(2*pi/w0));
fs = 100;
fprintf('   si se muestrea a fs = %d Hz:  f(Hz) = w0*fs/(2 pi) = %.1f Hz\n', fs, w0*fs/(2*pi));
n = 0:30;
fprintf('   w y w+2pi dan los MISMOS numeros: max|sin(w0 n) - sin((w0+2pi) n)| = %.1e\n\n', max(abs(sin(w0*n) - sin((w0+2*pi)*n))));

%% PARTE 2: respuesta en frecuencia del sistema  y[n] - 0.75 y[n-1] + 0.125 y[n-2] = 2 x[n-1]
b = [0 2];  a = [1 -0.75 0.125];
Hf = @(w) polyval(fliplr(b), exp(-1i*w)) ./ polyval(fliplr(a), exp(-1i*w));    % H(e^{jw}) con la formula
h = filter(b, a, [1 zeros(1,199)]);                                            % la huella
Hdtft = @(w) sum(h .* exp(-1i*w*(0:199)));                                     % H(e^{jw}) = suma de h[k] e^{-jwk}
fprintf('PARTE 2: H(pi/4) con la formula = %.4f %+.4fi   con la suma de la huella = %.4f %+.4fi\n', ...
        real(Hf(w0)), imag(Hf(w0)), real(Hdtft(w0)), imag(Hdtft(w0)));
fprintf('   |H| = %.4f (la sinusoide se amplifica x%.2f),  fase = %.4f rad\n', abs(Hf(w0)), abs(Hf(w0)), angle(Hf(w0)));
nn = 0:299;  ys = filter(b, a, sin(w0*nn));                                    % entra sin(w0 n)
amp = (max(ys(201:end)) - min(ys(201:end)))/2;
fprintf('   se le da sin(w0 n): amplitud medida a la salida = %.4f (teoria %.4f)\n', amp, abs(Hf(w0)));
fprintf('   |H(0)| (ganancia en continua) = %.3f = suma de h = %.3f\n\n', abs(Hf(0)), sum(h));

%% PARTE 3: transformada de Fourier de las ventanas (M = 10, 11 muestras)
M = 10;  m = 0:M;
w = linspace(1e-6, pi, 2000);
Rdir = arrayfun(@(ww) sum(exp(-1i*ww*m)), w);                                  % suma directa de e^{-jwn}, n = 0..M
Rcer = exp(-1i*w*M/2) .* sin(w*(M+1)/2) ./ sin(w/2);                           % formula cerrada (Problema 8)
fprintf('PARTE 3: ventana rectangular (M = %d): suma directa vs formula cerrada: dif = %.1e\n', M, max(abs(Rdir - Rcer)));
fprintf('   valor en w = 0: |R(0)| = %d = numero de muestras = %d\n', round(abs(Rdir(1))), M+1);
fprintf('   primer cero de R en w = 2pi/(M+1) = %.3f rad\n', 2*pi/(M+1));
hann = 0.5 - 0.5*cos(2*pi*m/M);                                                % ventana de coseno realzado (Problema 9)
Wdir = arrayfun(@(ww) sum(hann .* exp(-1i*ww*m)), w);
Rf = @(ww) exp(-1i*ww*M/2) .* sin(ww*(M+1)/2) ./ sin(ww/2);
Wcer = 0.5*Rf(w) - 0.25*Rf(w - 2*pi/M) - 0.25*Rf(w + 2*pi/M);                  % via la propiedad de desplazamiento en frecuencia
fprintf('   ventana Hann: suma directa vs formula 0.5R - 0.25R(w-2pi/M) - 0.25R(w+2pi/M): dif = %.1e\n', max(abs(Wdir - Wcer)));
lobulo = @(X) 20*log10(max(abs(X(find(diff(abs(X)) > 0, 1):end))) / abs(X(1)));
fprintf('   nivel del primer lobulo lateral respecto al principal: rectangular %.1f dB, Hann %.1f dB\n\n', lobulo(Rdir), lobulo(Wdir));

%% PARTE 4: periodograma: una sinusoide de f = 0.15 cuadro/muestra escondida en ruido (N = 100)
N = 100;  k = 0:N-1;
x = sin(2*pi*0.15*k) + 1.0*randn(1,N);
X = fft(x - mean(x));
S = abs(X).^2 / N;                           % periodograma
fr = (0:N-1)/N;
[smax, i] = max(S(1:N/2));
fprintf('PARTE 4: sinusoide de f = 0.150 (amplitud 1) con ruido de desviacion 1:\n');
fprintf('   el periodograma tiene su pico en f = %.2f (resolucion 1/N = %.2f)\n\n', fr(i), 1/N);

%% PARTE 5: la valvula (posicion, ARX de 1er orden): su ganancia a 0.1 Hz
a1 = 0.93522;  b1 = 0.07328;  d = 1;  Ts = 1;
wv = 2*pi*0.1*Ts;                                                              % 0.1 Hz -> rad/muestra
Hv = b1*exp(-1i*wv*(1+d)) / (1 - a1*exp(-1i*wv));
Hv0 = b1 / (1 - a1);
fprintf('PARTE 5: valvula (posicion): ganancia en continua = %.3f rad/V\n', Hv0);
fprintf('   a 0.1 Hz (w = %.3f rad/muestra): |H| = %.4f  -> una sinusoide de 2.5 V sale con amplitud %.3f rad\n', wv, abs(Hv), 2.5*abs(Hv));
uu = 2.5*sin(wv*(0:399));  yy = zeros(1,400);
for kk = (2+d):400, yy(kk) = a1*yy(kk-1) + b1*uu(kk-1-d); end
fprintf('   simulado con la receta: amplitud medida = %.3f rad  (la de la sintesis del Assignment: ~0.3)\n', (max(yy(201:end)) - min(yy(201:end)))/2);

%% Figura
figure('Position', [100 100 1000 700]);
subplot(2,2,1); ww = linspace(0, pi, 500); plot(ww, abs(Hf(ww)), 'LineWidth', 1.5); hold on; plot(w0, abs(Hf(w0)), 'ro'); grid on
xlabel('w [rad/muestra]'); ylabel('|H(e^{jw})|'); title('2: ganancia del sistema segun la frecuencia');
subplot(2,2,2); plot(w, 20*log10(abs(Rdir)/abs(Rdir(1))), w, 20*log10(abs(Wdir)/abs(Wdir(1))), 'LineWidth', 1.3); grid on
ylim([-60 5]); legend('rectangular', 'Hann'); xlabel('w'); ylabel('dB'); title('3: espectro de las ventanas (M = 10)');
subplot(2,2,3); stem(fr(1:N/2), S(1:N/2), 'filled', 'MarkerSize', 3); grid on; xlabel('f [ciclos/muestra]'); title('4: periodograma (pico en 0.15)');
subplot(2,2,4); ff = linspace(0, 0.5, 500); Hh = b1*exp(-1i*2*pi*ff*(1+d)) ./ (1 - a1*exp(-1i*2*pi*ff));
semilogx(ff, abs(Hh), 'LineWidth', 1.5); hold on; plot(0.1, abs(Hv), 'ro'); grid on
xlabel('f [Hz] (Ts = 1 s)'); ylabel('|H|'); title('5: valvula: casi no deja pasar las frecuencias altas');
