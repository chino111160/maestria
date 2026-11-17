suf = '_SIM'; P = load(['epc_p3_prbs' suf '.mat']);
fprintf('delta(muestras)  err[1 1 0]  FIT_val[1 1 0]  FIT_val[1 2 0]  FIT_val[2 2 0]\n');
for d = 600:50:1400
    [wI,uI] = p3_alinear(P.yI,P.uI,P.fsAdq,P.ppr,P.Ts,d); [wV,uV] = p3_alinear(P.yV,P.uV,P.fsAdq,P.ppr,P.Ts,d);
    M = min(numel(wI),numel(wV)); wI=wI(1:M)-mean(wI(1:M)); uI=uI(1:M)-mean(uI(1:M)); wV=wV(1:M)-mean(wV(1:M)); uV=uV(1:M)-mean(uV(1:M));
    out = zeros(1,4);
    q = 0;
    for c = [1 1 0; 1 2 0; 2 2 0]'
        q = q+1;
        [Ph,y,k0] = arx_regresores(wI,uI,c(1),c(2),c(3)); th = ls_por_lotes(Ph,y);
        if q==1, out(1) = sum((y-Ph*th).^2)/sum(wI.^2); end
        yf = simular_arx(th,uV,wV(1:k0-1),c(1),c(2),c(3)); out(q+1) = ajuste_fit(wV(k0:end), yf(k0:end));
    end
    fprintf('  %5d       %.4f      %6.1f        %6.1f        %6.1f\n', d, out);
end
