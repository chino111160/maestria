function G = fopdt_tf(m)
%FOPDT_TF  Devuelve el modelo como objeto tf (requiere Control System Toolbox).
%
%   G = valveid.fopdt_tf(m)
%
%   Es OPCIONAL: todo el resto del proyecto funciona sin el toolbox porque la
%   simulacion se hace con la ecuacion en diferencias de valveid.simular.
%   Si tienes el toolbox, esto te sirve para step(G), bode(G), pidtune(G,'pid'),
%   margin(feedback(C*G,1)), etc.

    if exist('tf', 'file') ~= 2 && exist('tf', 'builtin') ~= 5
        error('valveid:sinToolbox', ...
              'Necesitas la Control System Toolbox para construir el objeto tf.');
    end

    G = tf(m.K, [m.tau 1], 'InputDelay', m.theta, ...
           'InputName', 'u [V]', 'OutputName', m.senal);
end
