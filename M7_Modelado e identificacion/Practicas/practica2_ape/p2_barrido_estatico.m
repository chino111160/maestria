% Practica 2 APE - Parte B, paso 2: caracterizacion estatica del motor DC (voltaje vs. velocidad)
% Barrido 0-5 V en pasos de 0.25 V; velocidad en regimen = flancos del encoder contados en 1 s.

fsAdq = 10000;  ppr = 36;
Vs = 0:0.25:5;                   % pasos del manual
tAsent = 1.5;  tMed = 1;         % s de asentamiento y de medicion
Vlin = 0.6;                      % inicio supuesto de la region lineal (ajustar mirando la curva)
VlinSup = 3.25;                  % fin de la region lineal: por encima, w cae (calentamiento del
                                  % bobinado o saturacion del driver a alta corriente) - ajustar
                                  % mirando la curva, no asumir linealidad hasta 5 V

if exist('d', 'var'), clear d; end     % liberar hardware de una corrida anterior interrumpida

d = daq("ni");  d.Rate = fsAdq;
addoutput(d, "myDAQ1", "ao0", "Voltage");
addinput(d,  "myDAQ1", "ai1", "Voltage");   % ctr0 no sirve: no admite lectura con reloj junto a ao0
nA = round(tAsent*fsAdq);  nM = round(tMed*fsAdq);
wss = zeros(size(Vs));

try
    for k = 1:numel(Vs)
        y = readwrite(d, Vs(k)*ones(nA+nM,1), "OutputFormat", "Matrix");
        wss(k) = velocidad_encoder(y(nA+1:end), fsAdq, ppr);
        fprintf('V = %.2f V -> w = %.2f rad/s\n', Vs(k), wss(k));
    end
catch ME
    try, readwrite(d, zeros(round(0.2*fsAdq),1)); catch, end
    rethrow(ME)
end
readwrite(d, zeros(round(0.2*fsAdq),1));         % motor a 0 V

idx  = Vs >= Vlin & Vs <= VlinSup;
p    = polyfit(Vs(idx), wss(idx), 1);            % w = p(1)*V + p(2) en la region lineal
Varr = -p(2)/p(1);                               % voltaje de arranque extrapolado
kArr = find(wss > 0.05*max(wss), 1);
fprintf('\nPendiente = %.2f rad/s/V ; V de arranque extrapolado = %.2f V\n', p(1), Varr);
fprintf('Primer voltaje con w > 5%% del maximo: %.2f V (zona muerta por debajo)\n', Vs(kArr));
fprintf('Region lineal usada para el ajuste: %.2f - %.2f V\n', Vlin, VlinSup);

figure; plot(Vs, wss, 'o-'); grid on; hold on
plot(Vs(idx), polyval(p, Vs(idx)), 'r--', 'LineWidth', 1.5)
xlabel('Voltaje de accionamiento (V)'); ylabel('Velocidad estacionaria (rad/s)')
title('Curva estatica del motor DC del EPC'); legend('medida', 'ajuste lineal', 'Location', 'northwest')
save('epc_p2_estatico.mat', 'Vs', 'wss', 'p', 'Vlin', 'VlinSup');
