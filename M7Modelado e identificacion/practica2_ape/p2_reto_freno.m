% Practica 2 APE - Reto: efecto del freno de friccion sobre los modelos AR/ARMA
% Compara el ajuste y los polos entre el registro sin perturbacion y el registro con freno.

na = 4;  nc = 2;                           % usar los ordenes elegidos en p2_modelos_ar_arma
s = load('epc_p2_sinFreno.mat', 'w', 'ventana');
c = load('epc_p2_conFreno.mat', 'w', 'ventana');

rs = ajustar_ar_arma(s.w, s.ventana, na, nc);
rc = ajustar_ar_arma(c.w, c.ventana, na, nc);

fprintf('%-14s %9s %9s %10s %10s\n', 'Registro', 'AR k=1', 'ARMA k=1', 'AR k=10', 'ARMA k=10');
fprintf('%-14s %8.1f%% %8.1f%% %9.1f%% %9.1f%%\n', 'sin freno', rs.fitAR1, rs.fitARMA1, rs.fitAR10, rs.fitARMA10);
fprintf('%-14s %8.1f%% %8.1f%% %9.1f%% %9.1f%%\n', 'con freno', rc.fitAR1, rc.fitARMA1, rc.fitAR10, rc.fitARMA10);
disp('Polos AR sin freno:'); disp(rs.polosAR.');
disp('Polos AR con freno:'); disp(rc.polosAR.');

th = linspace(0, 2*pi, 200);
figure; plot(cos(th), sin(th), 'k-'); hold on; axis equal; grid on
plot(real(rs.polosAR), imag(rs.polosAR), 'bx', 'MarkerSize', 10, 'LineWidth', 1.5)
plot(real(rc.polosAR), imag(rc.polosAR), 'ro', 'MarkerSize', 8, 'LineWidth', 1.5)
legend('circulo unitario', 'sin freno', 'con freno'); title('Polos AR: efecto de la perturbacion')
figure; compare(rc.z, rc.mAR, rc.mARMA, 1); title('Registro con freno: prediccion a 1 paso')
