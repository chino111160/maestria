%% Simulacion del cuarto de vehiculo: suspension PASIVA contra suspension con ACTUADOR (f_a)
% Se pasa un bache de 5 cm de altura y 0.5 s de duracion. El actuador aplica una fuerza que se opone a la
% velocidad de la carroceria:  f_a = -c_s * dXA/dt   (c_s = "amortiguamiento virtual").
% Parametros de EJEMPLO. Solo MATLAB base (la simulacion es exacta con expm).

clear; clc; close all
MA = 250;  MB = 40;  K1 = 16000;  K2 = 160000;  b = 1000;       % kg, kg, N/m, N/m, N*s/m
cs = 3000;                                                       % N*s/m del actuador (pruebe 0, 1500, 3000, 6000)

% modelo de estado: x = [XA; dXA; XB; dXB],  entradas u = [r; fa]
A  = [ 0 1 0 0; -K1/MA -b/MA K1/MA b/MA; 0 0 0 1; K1/MB b/MB -(K1+K2)/MB -b/MB];
Br = [0; 0; 0; K2/MB];   Bf = [0; 1/MA; 0; -1/MB];   B = [Br Bf];
K  = [0 cs 0 0];                                                 % realimentacion: fa = -K x

Ts = 0.001;  t = (0:Ts:4)';  N = numel(t);
r = 0.05/2 * (1 - cos(2*pi*t/0.5)) .* (t <= 0.5);                % bache suave de 5 cm

Ad = expm(A*Ts);  Bd = A \ (Ad - eye(4)) * B;
xp = zeros(4,1);  xa = zeros(4,1);                               % pasivo y con actuador
XAp = zeros(N,1); XBp = zeros(N,1); XAa = zeros(N,1); XBa = zeros(N,1); fa = zeros(N,1);
for k = 1:N
    XAp(k) = xp(1);  XBp(k) = xp(3);
    XAa(k) = xa(1);  XBa(k) = xa(3);
    fa(k)  = -K * xa;                                            % fuerza del actuador (ley de control)
    xp = Ad*xp + Bd*[r(k); 0];                                   % pasivo: fa = 0
    xa = Ad*xa + Bd*[r(k); fa(k)];                               % con actuador
end

% resultados
t_asent = @(X) t(find(abs(X) > 0.005, 1, 'last'));               % ultimo instante con |XA| > 5 mm
fprintf('Bache de 5 cm:\n');
fprintf('   pico de la carroceria XA:  pasiva = %.4f m,   con actuador = %.4f m   (%.0f %% menos)\n', max(XAp), max(XAa), 100*(1 - max(XAa)/max(XAp)));
fprintf('   tiempo hasta quedar dentro de +-5 mm:  pasiva = %.2f s,   con actuador = %.2f s\n', t_asent(XAp), t_asent(XAa));
fprintf('   fuerza maxima del actuador = %.0f N\n', max(abs(fa)));

%% Grafico
figure('Position', [100 100 950 780]);
subplot(3,1,1); plot(t, r, 'k', 'LineWidth', 1.8); hold on; plot(t, XBp, '--', 'Color', [0.85 0.4 0.1], 'LineWidth', 1.6); grid on; xlim([0 4]);
legend('camino r(t)', 'rueda X_B (pasiva)'); ylabel('[m]'); title('Entrada: bache de 5 cm y respuesta de la rueda');
subplot(3,1,2); plot(t, XAp, 'b', t, XAa, 'r', 'LineWidth', 1.5); grid on; xlim([0 4]); yline(0.005, ':'); yline(-0.005, ':');
legend('carroceria X_A pasiva', sprintf('carroceria X_A con actuador (c_s = %g)', cs)); ylabel('[m]'); title('La carroceria: pasiva contra con actuador');
subplot(3,1,3); plot(t, fa, 'm', 'LineWidth', 1.3); grid on; xlim([0 4]); xlabel('t [s]'); ylabel('f_a [N]'); title('Fuerza que aplica el actuador');
