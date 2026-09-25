function s = tf_discreta(m, Ts)
%TF_DISCRETA  Ecuacion en diferencias equivalente (ZOH, periodo Ts).

    if nargin < 2 || isempty(Ts), Ts = 1.0; end
    a = exp(-Ts / m.tau);
    d = round(m.theta / Ts);
    s = sprintf('y(k+1) = %.5f*y(k) + %.5f*( %.4f + %.4f*(u(k-%d) - %.2f) )', ...
                a, 1-a, m.y0, m.K, d, m.u0);
end
