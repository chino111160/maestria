function s = tf_continua(m)
%TF_CONTINUA  Cadena con la funcion de transferencia continua del FOPDT.

    s = sprintf('G(s) = %.4f * exp(-%.3f s) / (%.3f s + 1)', m.K, m.theta, m.tau);
end
