P = load('epc_p3_prbs.mat'); E = load('epc_p3_escalon.mat'); Ts = P.Ts; fs = P.fsAdq;
[wI,uI,dI] = p3_alinear(P.yI,P.uI,fs,P.ppr,Ts); [wV,uV] = p3_alinear(P.yV,P.uV,fs,P.ppr,Ts,dI); [wE,uE] = p3_alinear(E.yE,E.uE,fs,P.ppr,Ts,dI);
M = min([numel(wI) numel(wV) numel(wE)]); wI=wI(1:M);uI=uI(1:M);wV=wV(1:M);uV=uV(1:M);wE=wE(1:M);uE=uE(1:M);
mu = mean(uI); mw = mean(wI); uI0 = uI-mu; wI0 = wI-mw; uV0 = uV-mean(uV); wV0 = wV-mean(wV);
fprintf('delta = %d muestras\n', dI);
for c = [1 1 1; 1 1 0; 1 2 0; 2 2 0; 2 2 1; 3 3 0]'
    a=c(1);b=c(2);k=c(3);
    [Ph,y,k0]=arx_regresores(wI0,uI0,a,b,k); th=ls_por_lotes(Ph,y);
    A=[1 th(1:a)']; B=[zeros(1,k) th(a+1:end)']; g=sum(B)/sum(A); p=roots(A);
    yf=simular_arx(th,uV0,wV0(1:k0-1),a,b,k);
    fprintf('[%d %d %d] DC=%7.2f rad/s/V  polos: %s  FIT libre %.1f\n',a,b,k,g,mat2str(round(p',3)),ajuste_fit(wV0(k0:end),yf(k0:end)));
end
% tau del escalon (transitorio de subida) por ajuste exponencial
i0 = find(uE>2,1); seg = wE(i0:i0+40); lo = mean(wE(i0-30:i0-1)); hi = mean(wE(end-200:end));
f = @(q) sum((seg - (hi + (lo-hi)*exp(-((0:40)'*Ts - q(2))/q(1)).*((0:40)'*Ts>=q(2)) + (lo-hi)*0.*(0:40)')).^2);
q = fminsearch(@(q) sum((seg - (lo + (hi-lo)*(1-exp(-max((0:40)'*Ts-q(2),0)/q(1))))).^2), [0.05 0.0]);
fprintf('Escalon: w bajo %.1f, alto %.1f (ganancia %.1f rad/s/V) ; tau = %.3f s con retardo %.3f s\n', lo, hi, (hi-lo)/2, q(1), q(2));
fprintf('Promedio w en PRBS %.1f (u medio %.2f V). Estatica da %.1f a esa u.\n', mean(wI), mean(uI), 138.51*(mean(uI)-0.42));
