function r = ajustar_ar_arma(y, Ts, na, nc)
% Ajusta AR(na) por Yule-Walker y ARMA(na,nc) por armax sobre la serie y (sin entrada).
% Devuelve modelos, FIT (%) de prediccion a 1 paso y a 10 pasos, y los polos en z.
    y = detrend(y(:));
    z = iddata(y, [], Ts);
    r.z     = z;
    r.mAR   = ar(z, na, 'yw');
    r.mARMA = armax(z, [na nc]);
    [~, r.fitAR1]    = compare(z, r.mAR,   1);
    [~, r.fitARMA1]  = compare(z, r.mARMA, 1);
    [~, r.fitAR10]   = compare(z, r.mAR,   10);
    [~, r.fitARMA10] = compare(z, r.mARMA, 10);
    r.polosAR   = roots(r.mAR.A);
    r.polosARMA = roots(r.mARMA.A);
end
