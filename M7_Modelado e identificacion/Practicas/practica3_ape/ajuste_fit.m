function f = ajuste_fit(y, yhat)
% Porcentaje de ajuste (FIT) igual al de MATLAB compare:  100*(1 - ||y - yhat|| / ||y - mean(y)||)
% 100 % = perfecto; 0 % = igual que predecir siempre el promedio; negativo = peor que el promedio.
    y = y(:);  yhat = yhat(:);
    f = 100*(1 - norm(y - yhat)/norm(y - mean(y)));
end
