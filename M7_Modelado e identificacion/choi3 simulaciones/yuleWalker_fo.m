clc; clear; close all
N = 100;                                % Data length
a = randn(1, N) * .1;
z1(1) = randn;
z2(1) = randn;

% ******************** + Time-series simulation loop + ********************
for k = 2 : N
    z1(k) = .8 * z1(k-1) + a(k);        % Low frequency process
    z2(k) = -.8*z2(k-1) + a(k);         % High frequency process
end
% *************************************************************************

% **************** + Autocorrelation function estimation + ****************
p = 10;
c1 = zeros(1, p+1);
c2 = zeros(1, p+1);
mu1 = mean(z1);
mu2 = mean(z2);

for j = 0 : p
    for k = 1 : N - p
        c1(j+1)= (c1(j+1) + (z1(k) - mu1) * (z1(k+j) - mu1));
        c2(j+1)= (c2(j+1) + (z2(k) - mu2) * (z2(k+j) - mu2));
    end
end
c1 = 1/N * c1;
c2 = 1/N * c2;

for i = 1 : p + 1
    r1(i) = c1(i) / c1(1);
    r2(i) = c2(i) / c2(1);
end

var1 = var(z1) / (1 - r1(2)^2);
var2 = var(z2) / (1 - r2(2)^2);

f = 0 : 0.01 : 0.5;
pf1 = (2 * var1) ./ ( 1 + r1(2)^2 - 2*r1(2) * cos(2*pi*f) );
pf2 = (2 * var2) ./ ( 1 + r2(2)^2 - 2*r2(2) * cos(2*pi*f) );
% *************************************************************************

% *************** + Time-series for the estimated system + ****************
%a = randn(1, N) * .1;
z1e(1) = z1(1);
z2e(1) = z2(1);
for k = 2 : N
    z1e(k) = r1(2) * z1e(k-1) + a(k);        % Low frequency process
    z2e(k) = r2(2) * z2e(k-1) + a(k);        % High frequency process
end
% *************************************************************************

% ***************** + Graphical representation of data + ******************
t = 1 : N;                              % Time vector
subplot(3,2,1)
plot(t, z1, t, z1e, 'LineWidth', 1.0); grid on
axis([0 t(end), min(z1)-1.2 max(z1)*1.05])
legend('z_1', 'ze_1', 'Location', 'southwest')
xlabel('Sample (k)'); title('Low-frequency process')
axes('Position', [.277 .762 .175 .075]); box on
%axes('Position', [.277 .22 .175 .25]); box on
plot(t(5:20), z1(5:20), t(5:20), z1e(5:20), 'LineWidth', 1.2); grid on

subplot(3,2,2)
plot(t, z2, t, z2e, 'LineWidth', 1.0); grid on
axis([0 t(end), min(z2)-1.2 max(z2)*1.05])
legend('z_2', 'ze_2', 'Location', 'southwest')
xlabel('Sample (k)'); title('High-frequency process')
axes('Position', [.72 .762 .175 .075]); box on
%axes('Position', [.72 .22 .175 .25]); box on
plot(t(5:20), z2(5:20), t(5:20), z2e(5:20), 'LineWidth', 1.2); grid on

subplot(3,2,3)
stem(0:p, r1, 'LineWidth', 2); grid on
hold on; plot([0 11], 3*[std(z1) std(z1)], 'r')
xlabel('Sample (k)'); title('Autocorrelation function for z_1')

subplot(3,2,4)
stem(0:p, r2, 'LineWidth', 2); grid on
hold on; plot([0 11], 3*[std(z2) std(z2)], 'r', [0 11], -3*[std(z2) std(z2)], 'r')
xlabel('Sample (k)'); title('Autocorrelation function for z_2')

subplot(3,2,5)
xlabel('Sample (k)'); title('Frequency spectrum for z_1')
semilogy(f, pf1, 'LineWidth', 2); grid on

subplot(3,2,6)
semilogy(f, pf2, 'LineWidth', 2); grid on
xlabel('Sample (k)'); title('Frequency spectrum for z_2')




