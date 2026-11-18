% PROYECTO FINAL - VIDEO DE REPRODUCCION de las corridas grabadas (no usa la myDAQ).
% Genera un MP4 (< 3 min) que reproduce, muestra a muestra, lo que registro el filtro en linea el 18-nov-2026:
%   clip 1: pf_kalman_datos.mat      (60 s, tiempo real: velocidad cruda, estimacion del Kalman, carga d y voltaje; frenos suave y fuerte)
%   clip 2: pf_extensiones_datos_corrida1.mat (80 s, a velocidad x2: alarmas de carga/encoder, encoder congelado con y sin
%           reconfiguracion, actuador al 60 % con y sin compensacion)
% NO es una grabacion en vivo: cada cuadro lo dice en pantalla. No sustituye al video de respaldo que pide la guia (equipo +
% pantalla + reloj sin cortes); sirve como apoyo cuando el equipo no se puede trasladar. Salida: ../entrega_final/.
% (El codigo esta en ASCII: las marcas ~a ~e ~i ~o ~u ~n ~A ~E ~O se convierten en letras con tilde en la funcion ac.)
clear; clc; close all;
aqui = fileparts(mfilename('fullpath'));
out = fullfile(aqui, '..', 'entrega_final', 'Video_Reproduccion_Kalman_Motor.mp4');
A = load(fullfile(aqui, 'pf_kalman_datos.mat'));                ra = A.reg;  fr = A.freno;
B = load(fullfile(aqui, 'pf_extensiones_datos_corrida1.mat'));  rb = B.reg;
ev.brk = [22 27];  ev.f1 = [32 35];  ev.f2 = [40 44];  ev.l1 = [50 58];  ev.l2 = [66 74];
FPS = 20;  W = 1280;  H = 720;
azul = [0 0.45 0.74];  rojo = [0.85 0.33 0.1];  gris = [0.55 0.55 0.55];  oscuro = [0.1 0.2 0.35];  verde = [0.2 0.6 0.2];

vw = VideoWriter(out, 'MPEG-4');  vw.FrameRate = FPS;  vw.Quality = 92;  open(vw);
fig = figure('Position', [20 20 W H], 'Color', 'w', 'MenuBar', 'none', 'ToolBar', 'none', 'Resize', 'off');
toma = @() frame2im(getframe(fig));
escribe = @(n) arrayfun(@(~) writeVideo(vw, toma()), 1:n);          % repite el cuadro actual n veces
tx = @(ax, x, y, s, varargin) text(ax, x, y, ac(s), 'Interpreter', 'none', varargin{:});

%% Tarjeta de presentacion
clf(fig);  ax = axes(fig, 'Position', [0 0 1 1], 'Visible', 'off');  xlim(ax, [0 1]);  ylim(ax, [0 1]);
tx(ax, 0.5, 0.80, 'Filtro de Kalman aplicado al motor DC del EPC', 'FontSize', 30, 'FontWeight', 'bold', 'HorizontalAlignment', 'center', 'Color', oscuro);
tx(ax, 0.5, 0.71, 'Estimar la velocidad y la carga (freno) en l~inea, cada 50 ms', 'FontSize', 20, 'HorizontalAlignment', 'center', 'Color', [0.3 0.3 0.3]);
tx(ax, 0.5, 0.52, {'REPRODUCCI~ON de datos grabados en el EPC con la myDAQ el 18-nov-2026', 'NO es una grabaci~on en vivo: el equipo ya no est~a disponible'}, 'FontSize', 20, 'HorizontalAlignment', 'center', 'Color', rojo, 'FontWeight', 'bold');
tx(ax, 0.5, 0.30, {'Clip 1: velocidad y carga con dos frenos aplicados a mano (60 s, tiempo real)', 'Clip 2: detecci~on de fallas y control tolerante (80 s, a velocidad x2)'}, 'FontSize', 18, 'HorizontalAlignment', 'center');
tx(ax, 0.5, 0.10, 'Efra~in Alvarado - Modelado e Identificaci~on de Sistemas - MCIE, Cohorte IV, Universidad de Cuenca', 'FontSize', 14, 'HorizontalAlignment', 'center', 'Color', gris);
drawnow;  escribe(7*FPS);

%% Clip 1: Kalman en linea, 60 s, tiempo real  (reg = [t u yraw yhat dhat nu S nis tcalc cnt])
t = ra(:, 1);  N = numel(t);
clf(fig);
a1 = axes(fig, 'Position', [0.07 0.57 0.90 0.30]);  hold(a1, 'on');  grid(a1, 'on');
a2 = axes(fig, 'Position', [0.07 0.30 0.90 0.20]);  hold(a2, 'on');  grid(a2, 'on');
a3 = axes(fig, 'Position', [0.07 0.09 0.90 0.14]);  hold(a3, 'on');  grid(a3, 'on');
for a = [a1 a2 a3], xlim(a, [0 60]);  set(a, 'FontSize', 12);  end
ylo = min(ra(:, 3));  yhi = max(ra(:, 3));  ylim(a1, [ylo - 15, yhi + 15]);  ylim(a2, [-0.35 0.1]);  ylim(a3, [0 1]);
ylabel(a1, ac('velocidad [rad/s]'));  ylabel(a2, ac('carga estimada d'));  ylabel(a3, 'ciclo de trabajo');  xlabel(a3, 't [s]');
for i = 1:size(fr, 1)
    for a = [a1 a2 a3]
        patch(a, [fr(i, 1) fr(i, 2) fr(i, 2) fr(i, 1)], [-1e4 -1e4 1e4 1e4], rojo, 'FaceAlpha', 0.13, 'EdgeColor', 'none', 'HandleVisibility', 'off');
    end
    nf = {'freno suave', 'freno fuerte'};
    tx(a2, mean(fr(i, :)), 0.07, nf{i}, 'HorizontalAlignment', 'center', 'FontSize', 12, 'Color', rojo, 'FontWeight', 'bold');
end
h2 = plot(a1, NaN, NaN, 'Color', azul, 'LineWidth', 2);
h1 = plot(a1, NaN, NaN, '.', 'Color', [0.35 0.35 0.35], 'MarkerSize', 6);
legend(a1, {ac('estimaci~on del filtro de Kalman'), ac('conteo del encoder (crudo)')}, 'Location', 'southeast', 'FontSize', 12);
h3 = plot(a2, NaN, NaN, 'Color', rojo, 'LineWidth', 2);  yline(a2, 0, 'k:', 'HandleVisibility', 'off');
h4 = stairs(a3, NaN, NaN, 'Color', verde, 'LineWidth', 1.5);
ah = axes(fig, 'Position', [0 0.90 1 0.10], 'Visible', 'off');  xlim(ah, [0 1]);  ylim(ah, [0 1]);
tx(ah, 0.01, 0.70, 'REPRODUCCI~ON de datos grabados el 18-nov-2026 (no es en vivo)', 'FontSize', 15, 'FontWeight', 'bold', 'Color', rojo);
tx(ah, 0.01, 0.20, 'Kalman aumentado [~angulo; velocidad; carga], Ts = 50 ms, c~alculo 0.02 ms por muestra', 'FontSize', 13, 'Color', [0.3 0.3 0.3]);
hck = tx(ah, 0.99, 0.55, '', 'FontSize', 22, 'FontWeight', 'bold', 'HorizontalAlignment', 'right', 'Color', oscuro);
hst = tx(ah, 0.63, 0.20, '', 'FontSize', 13, 'HorizontalAlignment', 'right', 'Color', rojo, 'FontWeight', 'bold');
for k = 1:N
    set(h1, 'XData', t(1:k), 'YData', ra(1:k, 3));  set(h2, 'XData', t(1:k), 'YData', ra(1:k, 4));
    set(h3, 'XData', t(1:k), 'YData', ra(1:k, 5));  set(h4, 'XData', t(1:k), 'YData', ra(1:k, 2));
    set(hck, 'String', sprintf('t = %05.2f s   d = %+.3f', t(k), ra(k, 5)));
    enf = find(t(k) >= fr(:, 1) & t(k) <= fr(:, 2), 1);
    if isempty(enf), set(hst, 'String', ''); elseif enf == 1, set(hst, 'String', ac('FRENO SUAVE aplicado a mano')); else, set(hst, 'String', ac('FRENO FUERTE aplicado a mano')); end
    drawnow limitrate;  writeVideo(vw, toma());
end
fprintf('clip 1 listo (%d cuadros)\n', N);

%% Clip 2: extensiones, 80 s a velocidad x2  (reg: 1 t, 2 voltaje, 4 conteo, 5 estimacion, 6 d, 12 alarma encoder, 13 alarma carga, 15 ref)
t = rb(:, 1);  N = numel(t);  paso = 2;
clf(fig);
a1 = axes(fig, 'Position', [0.07 0.57 0.90 0.30]);  hold(a1, 'on');  grid(a1, 'on');
a2 = axes(fig, 'Position', [0.07 0.30 0.90 0.20]);  hold(a2, 'on');  grid(a2, 'on');
a3 = axes(fig, 'Position', [0.07 0.09 0.90 0.14]);  hold(a3, 'on');  grid(a3, 'on');
for a = [a1 a2 a3], xlim(a, [0 80]);  set(a, 'FontSize', 12);  end
ylim(a1, [100 400]);  ylim(a2, [-0.7 0.45]);  ylim(a3, [0 1]);
ylabel(a1, ac('velocidad [rad/s]'));  ylabel(a2, ac('carga estimada d'));  ylabel(a3, 'ciclo de trabajo');  xlabel(a3, 't [s]');
nom = {'brk', 'f1', 'f2', 'l1', 'l2'};  col = {rojo, [0 0 0], [0 0 0], [0 0.4 1], [0 0.8 0.2]};
tit = {'freno', 'falla encoder', 'falla encoder', 'actuador 60 %', 'actuador 60 %'};
sub = {'', ac('sin reconfig.'), ac('con reconfig.'), 'sin comp.', 'con comp.'};
for i = 1:5
    w = ev.(nom{i});
    for a = [a1 a2 a3]
        patch(a, [w(1) w(2) w(2) w(1)], [-1e4 -1e4 1e4 1e4], col{i}, 'FaceAlpha', 0.12, 'EdgeColor', 'none', 'HandleVisibility', 'off');
    end
    tx(a1, mean(w), 385, tit{i}, 'HorizontalAlignment', 'center', 'FontSize', 10, 'VerticalAlignment', 'top', 'FontWeight', 'bold');
    tx(a1, mean(w), 365, sub{i}, 'HorizontalAlignment', 'center', 'FontSize', 10, 'VerticalAlignment', 'top');
end
h5 = plot(a1, NaN, NaN, 'k--', 'LineWidth', 1);
h2 = plot(a1, NaN, NaN, 'Color', azul, 'LineWidth', 2);
h1 = plot(a1, NaN, NaN, '.', 'Color', [0.35 0.35 0.35], 'MarkerSize', 5);
legend(a1, {ac('referencia'), ac('estimaci~on usada por el control'), 'conteo (crudo)'}, 'Location', 'southeast', 'FontSize', 11);
h3 = plot(a2, NaN, NaN, 'Color', rojo, 'LineWidth', 2);
hA = plot(a2, NaN, NaN, 'rs', 'MarkerFaceColor', 'r', 'MarkerSize', 4);
hB = plot(a2, NaN, NaN, 'ks', 'MarkerFaceColor', 'k', 'MarkerSize', 4);
legend(a2, {'d estimada', ac('alarma de carga'), ac('alarma de encoder')}, 'Location', 'southeast', 'FontSize', 11);
h4 = stairs(a3, NaN, NaN, 'Color', verde, 'LineWidth', 1.5);
ah = axes(fig, 'Position', [0 0.90 1 0.10], 'Visible', 'off');  xlim(ah, [0 1]);  ylim(ah, [0 1]);
tx(ah, 0.01, 0.70, 'REPRODUCCI~ON de datos grabados el 18-nov-2026 (no es en vivo) - velocidad x2', 'FontSize', 15, 'FontWeight', 'bold', 'Color', rojo);
tx(ah, 0.01, 0.20, 'Detecci~on CUSUM de carga y de falla del encoder; reconfiguraci~on y compensaci~on en l~inea', 'FontSize', 13, 'Color', [0.3 0.3 0.3]);
hck = tx(ah, 0.99, 0.55, '', 'FontSize', 22, 'FontWeight', 'bold', 'HorizontalAlignment', 'right', 'Color', oscuro);
al_e = rb(:, 12) > 0;  al_c = rb(:, 13) > 0;
for k = paso:paso:N
    ii = 1:k;
    set(h1, 'XData', t(ii), 'YData', min(max(rb(ii, 4), 100), 400));  set(h5, 'XData', t(ii), 'YData', rb(ii, 15));
    set(h2, 'XData', t(ii), 'YData', min(max(rb(ii, 5), 100), 400));  set(h3, 'XData', t(ii), 'YData', rb(ii, 6));
    set(hA, 'XData', t(ii(al_c(ii))), 'YData', 0.25*ones(1, nnz(al_c(ii))));
    set(hB, 'XData', t(ii(al_e(ii))), 'YData', 0.35*ones(1, nnz(al_e(ii))));
    set(h4, 'XData', t(ii), 'YData', rb(ii, 2));
    set(hck, 'String', sprintf('t = %05.2f s   (x2)', t(k)));
    drawnow limitrate;  writeVideo(vw, toma());
end
fprintf('clip 2 listo\n');

%% Tarjeta final con las cifras
clf(fig);  ax = axes(fig, 'Position', [0 0 1 1], 'Visible', 'off');  xlim(ax, [0 1]);  ylim(ax, [0 1]);
tx(ax, 0.5, 0.88, 'Lo que muestran estas corridas', 'FontSize', 30, 'FontWeight', 'bold', 'HorizontalAlignment', 'center', 'Color', oscuro);
L = {'Lazo de 50 ms (0.0500 +- 0.0004 s) con un c~alculo de 0.02 ms por muestra', ...
     'La carga estimada pasa de ~0 a -0.17 (freno suave) y -0.23 (freno fuerte)', ...
     'Encoder congelado: se detecta en 1 muestra (0.05 s); el error baja de 62.8 a 14.3 rad/s con reconfiguraci~on', ...
     'Aumento de carga: se detecta en 0.10 - 0.15 s, sin falsas alarmas en 29 s', ...
     'Actuador al 60 %: el tiempo en recuperar la velocidad baja de 8.0 a 1.2 s con compensaci~on', ...
     'La velocidad estimada NO mejora a la medici~on cruda (RMSE 2.17 contra 1.93 rad/s): su valor es estimar la carga'};
for i = 1:numel(L), tx(ax, 0.06, 0.74 - 0.105*(i - 1), ['- ' L{i}], 'FontSize', 17); end
tx(ax, 0.5, 0.08, 'Datos grabados el 18-nov-2026 en el EPC con la myDAQ - reproducci~on, no en vivo', 'FontSize', 15, 'HorizontalAlignment', 'center', 'Color', rojo, 'FontWeight', 'bold');
drawnow;  escribe(9*FPS);
close(vw);  close(fig);
d = dir(out);  fprintf('Video: %s (%.1f MB)\n', out, d.bytes/1e6);

function s = ac(s)   % marcas ASCII -> letras con tilde (el codigo fuente queda en ASCII)
    if iscell(s), s = cellfun(@ac, s, 'UniformOutput', false); return; end
    m = {'~a', 225; '~e', 233; '~i', 237; '~o', 243; '~u', 250; '~n', 241; '~A', 193; '~E', 201; '~O', 211};
    for j = 1:size(m, 1), s = strrep(s, m{j, 1}, char(m{j, 2})); end
end
