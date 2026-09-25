clc; clear;
N = 10;
u0 = linspace(0, 1, N);
y0 = tan(u0 * 0.9 * pi/2);

for k = 1 : N
    Phi_N(k,:) = [ 1 u0(k) u0(k)^2 ];
end

theta_N = inv(Phi_N' * Phi_N) * Phi_N' * y0'

yk = theta_N(1) + theta_N(2) * u0 + theta_N(3) * u0.^2;

plot(u0, y0, '--', u0, yk, 'LineWidth', 2)