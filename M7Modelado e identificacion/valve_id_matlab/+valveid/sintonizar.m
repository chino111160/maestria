function c = sintonizar(m, regla, lambda)
%SINTONIZAR  Calcula los parametros de un PID a partir de un modelo FOPDT.
%
%   c = valveid.sintonizar(m, 'IMC_PID')
%   c = valveid.sintonizar(m, 'IMC_PID', lambda)
%
%   Reglas disponibles (forma ISA:  u = Kc*( e + 1/Ti*int(e) + Td*de/dt )):
%
%     'ZN_PID'   Ziegler-Nichols curva de reaccion
%                Kc = 1.2*tau/(K*theta),  Ti = 2*theta,     Td = 0.5*theta
%     'ZN_PI'    Kc = 0.9*tau/(K*theta),  Ti = 3.33*theta
%     'ZN_P'     Kc = tau/(K*theta)
%     'IMC_PID'  IMC / lambda-tuning
%                Kc = (2*tau+theta)/(2*K*(lambda+theta))
%                Ti = tau + theta/2,      Td = tau*theta/(2*tau+theta)
%     'IMC_PI'   Kc = tau/(K*(lambda+theta)),  Ti = tau
%     'CC_PID'   Cohen-Coon
%
%   lambda es la constante de tiempo deseada en lazo cerrado.
%   Por defecto lambda = max(0.5*theta, 0.2*tau):
%     subirla  -> respuesta mas lenta y mas robusta
%     bajarla  -> respuesta mas rapida y mas oscilatoria

    K   = m.K;
    tau = m.tau;
    th  = m.theta;
    if th <= 0, th = 1e-6; end                    % evita division por cero

    if nargin < 3 || isempty(lambda)
        lambda = max(0.5*th, 0.2*tau);
    end

    switch upper(regla)
        case 'ZN_PID'
            Kc = 1.2*tau/(K*th);   Ti = 2*th;        Td = 0.5*th;
            nombre = 'ZN-PID';
        case 'ZN_PI'
            Kc = 0.9*tau/(K*th);   Ti = 3.33*th;     Td = 0;
            nombre = 'ZN-PI';
        case 'ZN_P'
            Kc = tau/(K*th);       Ti = 0;           Td = 0;
            nombre = 'ZN-P';
        case 'IMC_PID'
            Kc = (2*tau + th)/(2*K*(lambda + th));
            Ti = tau + th/2;
            Td = tau*th/(2*tau + th);
            nombre = sprintf('IMC-PID (l=%.2f)', lambda);
        case 'IMC_PI'
            Kc = tau/(K*(lambda + th));  Ti = tau;   Td = 0;
            nombre = sprintf('IMC-PI (l=%.2f)', lambda);
        case 'CC_PID'
            r  = th/tau;
            Kc = (1/(K*r)) * (1.35 + 0.27*r);
            Ti = th*(2.5 + 0.5*r)/(1 + 0.6*r);
            Td = th*0.37/(1 + 0.2*r);
            nombre = 'Cohen-Coon';
        otherwise
            error('valveid:reglaDesconocida', 'Regla desconocida: %s', regla);
    end

    c = struct('Kc', Kc, 'Ti', Ti, 'Td', Td, 'regla', nombre);
end
