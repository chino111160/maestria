P = load('epc_p3_prbs.mat'); E = load('epc_p3_escalon.mat');
u = P.uI - mean(P.uI); w = P.wI - mean(P.wI);
fprintf('Correlacion cruzada u(k) con w(k+L):\n');
for L = -8:8
    if L>=0, a=u(1:end-L); b=w(1+L:end); else, a=u(1-L:end); b=w(1:end+L); end
    r = sum(a.*b)/sqrt(sum(a.^2)*sum(b.^2));
    fprintf('  L=%+d  %.3f\n', L, r);
end
% instante del escalon en el registro de escalon
we = E.wE; ue = E.uE;
lo = mean(we(60:95)); hi = mean(we(end-200:end));
k50 = find(we(90:end) > lo + 0.5*(hi-lo), 1) + 89;
fprintf('Escalon: nivel bajo %.1f, alto %.1f rad/s ; u sube en ventana %d ; w cruza 50 %% en ventana %d (retardo %d ventanas)\n', lo, hi, find(ue>2,1), k50, k50 - find(ue>2,1));
disp(round(we(96:112)'));
fprintf('autocorr de w (retardos 1-5): '); w0=w; for j=1:5, fprintf('%.2f ', sum(w0(1:end-j).*w0(1+j:end))/sum(w0.^2)); end; fprintf('\n');
fprintf('desv de w %.1f ; promedio u alto %.1f / bajo %.1f ; w medio cuando u(k)=alto %.1f, bajo %.1f\n', std(P.wI), 3, 1, mean(P.wI(P.uI>2)), mean(P.wI(P.uI<2)));
