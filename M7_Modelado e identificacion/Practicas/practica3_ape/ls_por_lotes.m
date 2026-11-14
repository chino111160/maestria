function theta = ls_por_lotes(Phi, y)
% Minimos cuadrados por lotes: el theta que hace minima la suma de (y - Phi*theta)^2.
% Es la solucion de las ecuaciones normales  (Phi'*Phi) theta = Phi'*y.
% Se resuelve con la barra invertida (factorizacion QR), mas estable que invertir Phi'*Phi.
    theta = Phi \ y(:);
end
