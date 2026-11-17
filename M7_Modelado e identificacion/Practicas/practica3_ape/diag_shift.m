P = load('epc_p3_prbs.mat');
fprintf(' d  | [1 1 0] libre/1p | [1 2 0] libre/1p | [2 2 0] libre/1p | [1 1 1] libre/1p |  DC gain [1 1 0] | polo\n');
for d = 0:5
    uI = P.uI(1+d:end); wI = P.wI(1:end-d); uV = P.uV(1+d:end); wV = P.wV(1:end-d);
    uI = uI - mean(uI); wI = wI - mean(wI); uV = uV - mean(uV); wV = wV - mean(wV);
    out = '';
    gdc = NaN; pol = NaN;
    for c = [1 1 0; 1 2 0; 2 2 0; 1 1 1]'
        a=c(1); b=c(2); k=c(3);
        [Ph, y, k0] = arx_regresores(wI, uI, a, b, k); th = ls_por_lotes(Ph, y);
        yf = simular_arx(th, uV, wV(1:k0-1), a, b, k);
        [Pv, yv] = arx_regresores(wV, uV, a, b, k);
        out = [out sprintf(' %6.1f/%5.1f |', ajuste_fit(wV(k0:end), yf(k0:end)), ajuste_fit(yv, Pv*th))];
        if isequal(c', [1 1 0]), gdc = th(2)/(1+th(1)); pol = -th(1); end
    end
    fprintf(' %d |%s %7.1f | %.3f\n', d, out, gdc, pol);
end
