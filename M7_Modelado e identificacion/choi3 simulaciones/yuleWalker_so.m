clc; clear; close all
N = 100;                                    % Data length
a = randn(1, N) * .1;
z(2) = randn;

n = input('# of parameters of the AR model = ');
% ******************** + Time-series simulation loop + ********************
for k = 3 : N
    z(k) = .75*z(k-1) - .5*z(k-2) + a(k); % Second-order AR process
end
% *************************************************************************

% **************** + Autocorrelation function estimation + ****************
p = 10;
c = zeros(1, p+1);
mu = mean(z);

for j = 0 : p
    for k = 1 : N - p
        c(j+1)= (c(j+1) + (z(k) - mu) * (z(k+j) - mu));
    end
end
c = 1/N * c;

for i = 1 : p + 1
    r(i) = c(i) / c(1);
end

for i = 1 : n
    for j = 1 : n
        if i == j
            P(i,j) = 1;
        else
            P(i,j) = r(max(i,j));
        end
    end
end

phi = inv(P) * r(2:n+1)'                   % Yule-Walker equations
disp('Variance of the process:')
gamma_0 = var(z) / (1 - r(2:n+1)*phi)

f = 0 : 0.01 : 0.5;
phi_exp = zeros(1, length(f));
for k = 1 : n
    phi_exp = phi_exp + r(1+k) * exp(-1i*2*pi*k*f);
end
pf = (2 * var(z)) ./ abs( 1 - phi_exp );
% *************************************************************************

% *************** + Time-series for the estimated system + ****************
%ze(1:n) = z(1:n);
ze(1:n) = randn(1,n);
a = randn(1, N) * sqrt(gamma_0);
for k = n+1 : N
    ze(k) = phi' * fliplr(ze(k-n:k-1))' + a(k);
end

e = z - ze;
disp('Mean squared error:')
mean(e*e')
% *************************************************************************

% ***************** + Graphical representation of data + ******************
t = 0 : N-1;
subplot(3,2,1)
plot(t, z, t, ze, 'LineWidth', 2); grid on
title('Time-series comparison')
legend('z_t', 'ze_t')

subplot(3,2,2)
stem(0:p, r, 'LineWidth', 2); grid on
hold on; plot([0 11], [std(z) std(z)], 'r', [0 11], -[std(z) std(z)], 'r')
title('ACF of the process')

subplot(3,1,2)
semilogy(f, pf, 'LineWidth', 2); grid on
title('Power frequency spectrum')

subplot(3,2,5)
plot(t, e, 'LineWidth', 2); grid on
title('Error plot')

subplot(3,2,6)
normplot(e)







