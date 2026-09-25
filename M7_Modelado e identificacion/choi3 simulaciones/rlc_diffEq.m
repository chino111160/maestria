function rlc_diffEq()
    C = [1 0];
    ts = 0.2;   
    x0 = [-.4; 0];

    [t, x] = ode45(@rlcSys, [0 ts], x0);
    y = C*x';
    
    subplot(2,1,1)
    plot(t, y, 'LineWidth', 2); grid on
    xlabel('Time (s)'); ylabel('Voltage (V)'); title('System time response')
    subplot(2,1,2)
    plot(x(:,1), x(:,2), '->'); xlabel('x_1(t) = vc(t)'); ylabel('x_2(t) = i(t)')
    title('Geometric response of the system'); grid on;
end

function dx = rlcSys(t, x)
    R = 30; L = 0.1; Cap = 220e-6;
    A = [0 1/Cap; -1/L -R/L];
    B = [0; 1/L];
    
    if t > 0.1 
        u = 2*sin(60*pi*t); 
    else 
        u = 1;
    end
    dx = A*x + B*u;
end