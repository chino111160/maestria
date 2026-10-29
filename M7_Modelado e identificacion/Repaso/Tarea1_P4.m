%% Repaso de la Tarea 1 de ENOVA (Assignment no. 1) - Problema 4: respuesta al escalon por la suma de convolucion
% Sistema LTI con respuesta al impulso  h[n] = a^(-n) u[-n]  (0 < a < 1):  h[n] = a^(-n) para n <= 0, y 0 para n > 0.
% Pregunta: la salida cuando la entrada es el escalon u[n]  (la "respuesta al escalon" s[n]).
%   s[n] = sum_k h[k] u[n-k]      (suma de convolucion, evaluada "a mano" para cada n)
% Resultado cerrado:  s[n] = 1/(1-a)  para n >= 0   y   s[n] = a^(-n)/(1-a)  para n < 0.
% Solo MATLAB base.

clear; clc; close all
ust = @(m) double(m >= 0);                         % escalon unitario u[m]

as = [0.6 0.9];
fprintf('%-6s %-18s %-22s %-18s\n', 'a', '1/(1-a) (formula)', 'error suma vs formula', 'sum h[n] = H(1)');
for ia = 1:2
    a  = as(ia);
    kk = -400:60;                                  % rango (finito) de k donde se evalua h; a^400 es despreciable
    h  = a.^(-kk) .* (kk <= 0);                    % h[k]
    nn = -20:30;                                   % instantes n donde se calcula la salida
    s_dir = zeros(size(nn));
    for i = 1:numel(nn)
        s_dir(i) = sum(h .* ust(nn(i) - kk));      % s[n] = sum_k h[k] u[n-k]  (para cada n)
    end
    s_cer = (nn >= 0)/(1-a) + (nn < 0) .* a.^(-nn)/(1-a);
    s_cum = cumsum(h);                             % 3a forma: s[n] = suma acumulada de h hasta n
    err_cum = max(abs(s_cum(ismember(kk,nn)) - s_cer));
    fprintf('%-6.2f %-18.4f %-22.2e %-18.4f   (cumsum vs formula: %.1e)\n', a, 1/(1-a), max(abs(s_dir - s_cer)), sum(h), err_cum);
    if ia == 1, S1 = s_dir; N1 = nn; end
    if ia == 2, S2 = s_dir; N2 = nn; end
end

a = 0.6;  kk = -15:10;  h = a.^(-kk) .* (kk <= 0);
fprintf('\nCon a = 0.6:  h[0] = %g, h[-1] = %g, h[-2] = %g, h[-3] = %.3f\n', a^0, a^1, a^2, a^3);
nn = -20:30;  s_cer = (nn >= 0)/(1-a) + (nn < 0) .* a.^(-nn)/(1-a);
for n0 = [-5 -3 -1 0 3]
    fprintf('   s[%2d] = %.4f\n', n0, s_cer(nn == n0));
end
fprintf('Antes del escalon (n < 0) la salida YA es distinta de cero: el sistema NO es causal.\n');
fprintf('sum |h[n]| = 1/(1-a) = %.3f (finito) -> el sistema es estable (BIBO).\n', 1/(1-a));

%% Figura
figure('Position', [60 40 1100 780]);
subplot(2,2,1); stem(kk, h, 'filled'); grid on; xlabel('k'); ylabel('h[k]');
title('h[n] = a^{-n}u[-n]  (a = 0.6): existe solo para n <= 0');

for p = 1:2
    n0 = [-3 4];  n0 = n0(p);
    subplot(2,2,1+p); hold on; grid on
    stem(kk, h, 'filled');                                       % h[k]
    stem(kk + 0.12, ust(n0 - kk), 'r', 'Marker', 'none');        % u[n-k] como funcion de k (volteado y desplazado)
    prod_ = h .* ust(n0 - kk);
    stem(kk - 0.12, prod_, 'g', 'filled');                       % producto: lo que se suma
    legend('h[k]', sprintf('u[%d-k]', n0), 'producto h[k]u[n-k]', 'Location', 'northwest');
    title(sprintf('n = %d:  s[%d] = suma de los verdes = %.3f', n0, n0, sum(prod_ )));
    xlabel('k');
end

subplot(2,2,4); hold on; grid on
nn = -20:30;
stem(N1, S1, 'filled'); plot(nn, (nn >= 0)/(1-0.6) + (nn < 0) .* 0.6.^(-nn)/(1-0.6), 'r--', 'LineWidth', 1.4);
stem(N2, S2, 'k', 'MarkerSize', 3);
xline(0, ':');
legend('s[n], a = 0.6 (suma directa)', 'formula cerrada a = 0.6', 's[n], a = 0.9 (suma directa)', 'Location', 'northwest');
xlabel('n'); ylabel('s[n]'); title('Respuesta al escalon: ya "empieza" antes de n = 0');
print(gcf, fullfile(fileparts(mfilename('fullpath')), 'Tarea1_P4.png'), '-dpng', '-r110');
