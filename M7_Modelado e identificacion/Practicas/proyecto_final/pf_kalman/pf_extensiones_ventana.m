% PROYECTO FINAL - E7: REPRODUCE LA VENTANA EN VIVO con los datos registrados (pf_extensiones_datos_gui.mat), sin equipo.
% Es la misma ventana (mismas funciones) que muestra pf_extensiones_en_linea con usar_gui = true. Guarda figs_ext/e7_ventana.png.
if ~exist('figs_ext', 'dir'), mkdir('figs_ext'); end
G = load('pf_extensiones_datos_gui.mat');  reg = G.reg;
fprintf('Corrida con ventana: falsas alarmas de encoder fuera de las fallas emuladas: %d muestras ; durante las fallas emuladas: %d\n', ...
    sum(reg(:, 12) > 0 & ~(G.frz' > 0)), sum(reg(:, 12) > 0 & (G.frz' > 0)));
h = gui_crear(80);
k = find(reg(:, 1) > 75, 1);  gui_actualizar(h, reg, k, G.hd, G.hs);
exportgraphics(h.fig, 'figs_ext/e7_ventana.png', 'Resolution', 200);
function h = gui_crear(Tfin)
    % E7: ventana en vivo (medicion, estimacion, bandas +-3 sigma, alarmas)
    h.fig = figure('Name', 'Sombra del motor: estimacion en vivo', 'NumberTitle', 'off');
    h.a1 = subplot(3, 1, 1);  hold on;  grid on;
    h.raw = plot(nan, nan, '.', 'Color', [0.65 0.65 0.65]);  h.ref = plot(nan, nan, 'k--');
    h.ban1 = plot(nan, nan, ':', 'Color', [0.2 0.6 0.2]);  h.ban1b = plot(nan, nan, ':', 'Color', [0.2 0.6 0.2]);
    h.yh = plot(nan, nan, 'Color', [0 0.45 0.74], 'LineWidth', 1.4);
    ylabel('velocidad [rad/s]');  legend([h.raw h.ref h.yh h.ban1], {'medicion (conteo)', 'referencia', 'estimacion', '\pm3\sigma'}, 'Location', 'southwest');
    h.a2 = subplot(3, 1, 2);  hold on;  grid on;
    h.dh = plot(nan, nan, 'Color', [0.85 0.33 0.1], 'LineWidth', 1.4);
    h.ban2 = plot(nan, nan, ':', 'Color', [0.85 0.33 0.1]);  h.ban2b = plot(nan, nan, ':', 'Color', [0.85 0.33 0.1]);
    h.al = plot(nan, nan, 'rs', 'MarkerFaceColor', 'r', 'MarkerSize', 4);
    ylabel('carga estimada d');  ylim([-0.7 0.3]);
    h.a3 = subplot(3, 1, 3);  hold on;  grid on;
    h.cd = plot(nan, nan, 'Color', [0.49 0.18 0.56]);  h.cs = plot(nan, nan, 'Color', [0.47 0.67 0.19]);
    ylabel('CUSUM / umbral');  xlabel('t [s]');  ylim([0 3]);  legend([h.cd h.cs], {'carga (d)', 'encoder (innovacion)'}, 'Location', 'northwest');
    h.txt = annotation('textbox', [0.60 0.935 0.38 0.05], 'String', 'ESTADO: normal', 'FitBoxToText', 'off', 'BackgroundColor', [0.8 1 0.8], 'EdgeColor', 'none', 'FontWeight', 'bold');
    h.Tfin = Tfin;  drawnow;
end

function gui_actualizar(h, reg, k, hd, hs)
    i = max(1, k-399):k;  t = reg(i, 1);
    set(h.raw, 'XData', t, 'YData', reg(i, 4));  set(h.ref, 'XData', t, 'YData', reg(i, 15));
    set(h.yh, 'XData', t, 'YData', reg(i, 5));
    sg = 3*reg(i, 24);                                  % +-3 sigma de d
    set(h.dh, 'XData', t, 'YData', reg(i, 6));  set(h.ban2, 'XData', t, 'YData', reg(i, 6) + sg);  set(h.ban2b, 'XData', t, 'YData', reg(i, 6) - sg);
    set(h.ban1, 'XData', t, 'YData', reg(i, 5) + 3*reg(i, 25));  set(h.ban1b, 'XData', t, 'YData', reg(i, 5) - 3*reg(i, 25));
    ia = i(reg(i, 13) > 0 | reg(i, 12) > 0);
    set(h.al, 'XData', reg(ia, 1), 'YData', 0.25*ones(size(ia)));
    set(h.cd, 'XData', t, 'YData', reg(i, 11)/hd);  set(h.cs, 'XData', t, 'YData', reg(i, 10)/hs);
    xl = [max(0, t(end)-20), max(20, t(end))];
    set([h.a1 h.a2 h.a3], 'XLim', xl);
    if reg(k, 12) > 0
        set(h.txt, 'String', 'ALARMA: FALLA DEL ENCODER', 'BackgroundColor', [1 0.6 0.6]);
    elseif reg(k, 13) > 0
        set(h.txt, 'String', 'ALARMA: AUMENTO DE CARGA', 'BackgroundColor', [1 0.85 0.5]);
    else
        set(h.txt, 'String', 'ESTADO: normal', 'BackgroundColor', [0.8 1 0.8]);
    end
    drawnow limitrate;
end
