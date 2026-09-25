function r = metricas(y, yhat)
%METRICAS  RMSE, MAE, FIT (%) y R2 entre la senal medida y la simulada.
%
%   FIT es el indice porcentual de MATLAB (compare):
%       100 * ( 1 - norm(y - yhat) / norm(y - mean(y)) )

    y = y(:);  yhat = yhat(:);
    e = y - yhat;

    r.rmse = sqrt(mean(e.^2));
    r.mae  = mean(abs(e));
    r.fit  = 100 * (1 - norm(e) / norm(y - mean(y)));
    r.r2   = 1 - sum(e.^2) / sum((y - mean(y)).^2);
end
