function exAnalysis()
clc; clear; close all
N = 100;                                % # of samples
at = randn(1,N);                        % random variable ~ N(0,1)
t = 1 : N;

z1(1) = 10;
z2(1) = 10;
for k = 2 : N
    z1(k) = 10 + at(k) + at(k-1);
    z2(k) = 10 + at(k) - at(k-1);
end

%[acf1, lags1] = autocorr(z1);
I1 = periodograma(z1);
I2 = periodograma(z2);

subplot(3,2,1)
plot(t, z1, 'LineWidth', 2); grid on
xlabel('Tiempo'); ylabel('z_t'); title('z_t = 10 + a_t + a_{t-1}')
subplot(3,2,3)
autocorr(z1)
subplot(3,2,5)
bar((1:N/2)/N, I1, 'LineWidth',2 )

subplot(3,2,2)
plot(t, z2, 'LineWidth', 2); grid on
xlabel('Tiempo'); ylabel('z_t'); title('z_t = 10 + a_t - a_{t-1}')
subplot(3,2,4)
autocorr(z2)
subplot(3,2,6)
bar((1:N/2)/N, I2, 'LineWidth',2 )

end

function I = periodograma(zt)
    N  = length(zt);
    t = 1 : N;
    
    a0 = mean(zt);
    q = N/2;
    for i = 1 : q - 1
        fi = i/N;
        a(i) = 2/N * zt * cos(2*pi*fi*t)';
        b(i) = 2/N * zt * sin(2*pi*fi*t)';
        I(i) = N/2 * (a(i)^2 + b(i)^2);
    end
    i = i + 1;
    fi = i/N;
    a(q) = 1/N * (-1).^t * zt';
    b(q) = 0;
    I(i) = N/2 * (a(i)^2 + b(i)^2);
end