clc; clear; close all
zt = [3.4 4.5 4.3 8.7 13.3 13.8 16.1 15.5 14.1 8.9 7.4 3.6]'; % time-series
N  = length(zt);
t = 1 : N;

a0 = mean(zt);
q = N/2;
for i = 1 : q - 1
    fi = i/N;
    a(i) = 2/N * zt' * cos(2*pi*fi*t)';
    b(i) = 2/N * zt' * sin(2*pi*fi*t)';
    I(i) = N/2 * (a(i)^2 + b(i)^2);
end
i = i + 1;
fi = i/N;
a(q) = 1/N * (-1).^t * zt;
b(q) = 0;
I(i) = N/2 * (a(i)^2 + b(i)^2);

zt_est = a0;
for i = 1 : 4 : 4
    fi = i/N;
    zt_est = zt_est + a(i) * cos(2*pi*fi*t) + b(i) * sin(2*pi*fi*t);
end

[acf, lags] = autocorr(zt);

subplot(2,1,1)
plot(t, zt, 'o-', t, zt_est, '--', 'LineWidth', 2); grid on
subplot(2,2,3)
bar((1:q)/N, I); grid on
subplot(2,2,4)
bar(lags, acf);
