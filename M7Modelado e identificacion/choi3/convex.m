function convex()
    clc                                     % Clear screen
    syms a
    N  = 15;                                % # of samples per simulation
    z  = 5;                                 % sample 5 is defined as zero
    i  = 1; l = 1;
    for k = -z+1 : N-z
        for j = -z+1 : N-z
            x(l)  = InputFunction(.25, j);  % Input signal x[k]
            h(l)  = ImpulseSequence(j);     % Impulse response h[k]
            hp(l) = ImpulseSequence(-j+k);  % h[n - k]
           subplot(2,2,3)
           stem([ -z+1 : j ], hp(1:l), 'LineWidth', 2)    
           hold on
           stem([ -z+1 : j ], x(1:l), 'Color', 'r', 'LineWidth', 2)
           title('Convolution')
           xlabel('k')
            l = l + 1;
        end
        y(i) = sum(x .* hp);                % Convolution operation
%        [k y(i)]
        hold off
        l = 1;
        subplot(2,2,1)
        stem([ -z+1 : N-z ], x, 'o', 'Color', 'r', 'LineWidth', 2)
        title('Input signal')
        subplot(2,2,2)
        stem([ -z+1 : N-z ], h, 'o', 'LineWidth', 2)
        title('Impulse response')
        subplot(2,2,4)
        stem([ -z+1 : k ], y(1:i), 'LineWidth', 2)
        title('Output signal')
        xlabel('k')
        pause(2)
        i = i + 1;
    end    
    
end

function x = InputFunction(a, k)
    x = a^(k) * UnitStep(k);
end

function h = ImpulseSequence(k)
    N = 4;
    h = UnitStep(k) - UnitStep(k - N);
end

function u = UnitStep(k)
    if k >= 0
        u = 1;
    else
        u = 0;
    end 
end

