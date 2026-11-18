function [xf, Pf, xp1, Pp1, nu, S, K] = kf_paso(xp, Pp, y, uj, A)
% UN paso del filtro de Kalman (correccion + prediccion), escrito a mano para poder inspeccionar K, P y la innovacion.
%   xp, Pp : estado y covarianza PREDICHOS para esta ventana, x(j|j-1), P(j|j-1)
%   y      : velocidad medida en la ventana j (variacion respecto a w0)
%   uj     : voltaje que se aplico durante la ventana j (variacion respecto a u0)
% Salidas: estimacion corregida xf, Pf ; prediccion para la ventana siguiente xp1, Pp1 ; innovacion nu, su varianza S y K.
    S  = A.Ca*Pp*A.Ca' + A.R;
    nu = y - (A.Ca*xp + A.Da*uj);
    K  = Pp*A.Ca'/S;
    xf = xp + K*nu;
    IKC = eye(numel(xp)) - K*A.Ca;
    Pf  = IKC*Pp*IKC' + K*A.R*K';                    % forma de Joseph (siempre simetrica y positiva)
    xp1 = A.Ga*xf + A.Ha*uj;
    Pp1 = A.Ga*Pf*A.Ga' + A.Q;
    Pp1 = (Pp1 + Pp1')/2;
end
