P = load('epc_p3_prbs.mat'); fs=P.fsAdq; Ts=P.Ts;
[wI,uI,dI] = p3_alinear(P.yI,P.uI,fs,P.ppr,Ts); wI=wI-mean(wI); uI=uI-mean(uI);
[Ph,y] = arx_regresores(wI,uI,1,1,1); th = ls_por_lotes(Ph,y);
fprintf('Motor real [1 1 1], ultimos 300 de %d: desv. de a1 y b1 (y rango pico a pico de b1)\n', numel(y));
for L = [1 0.99 0.9]
    [~,h] = rls_recursivo(Ph,y,L,1e4*eye(2),[0;0]);
    fprintf('  lambda=%.2f: final a1=%.3f b1=%.2f ; desv a1=%.4f b1=%.3f ; rango b1=%.2f\n', L, h(end,1), h(end,2), std(h(end-299:end,1)), std(h(end-299:end,2)), max(h(end-299:end,2))-min(h(end-299:end,2)));
end
rng(1); a1=-0.7;b1=0.5;N=400; u=prbs_lfsr(N,10,7,1); e=0.05*randn(N,1); yy=zeros(N,1); for k=2:N, yy(k)=-a1*yy(k-1)+b1*u(k-1)+e(k); end
[Ph2,y2]=arx_regresores(yy,u,1,1,1);
fprintf('Simulado estacionario, ultimos 100: desv de b1 y a1\n');
for L = [1 0.99 0.9]
    [~,h]=rls_recursivo(Ph2,y2,L,1e4*eye(2),[0;0]);
    fprintf('  lambda=%.2f: desv a1=%.4f b1=%.4f ; final a1=%.3f b1=%.3f\n', L, std(h(end-99:end,1)), std(h(end-99:end,2)), h(end,1), h(end,2));
end
