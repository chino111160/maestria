% *********************** + Moving average filter + ***********************
% ** Authors:   Luis I. Minchala-Avila and Manuel J. Reinoso-Avecillas   **
% ** Date:      27th of June, 2015                                       **
% **                                                                     **
% ** Description:   A moving average filter with a configurable filter 	 **
% **                length is developed to filter raw data comming from  **
% **                a equally spaced vector (sampled data).              **
% *************************************************************************

function y = movavg_v1(accel, fl)
% accel -> sampled data
% fl -> configurable filter length

% ********************* - Filter design parameters - **********************
filter1.gain = 1;
filter1.numerator = 1/fl*ones(1, fl)* filter1.gain;
filter1.denominator = [1];

filter1.zeros = transpose( [0.309017 + 0.951057i, ... % Zeros & poles 
                            0.309017 - 0.951057i, ... % of the filter
                           -0.809017 + 0.587785i, -0.809017 - 0.587785i] );
filter1.poles = transpose( [] );
% *************************************************************************

y = filter(filter1.numerator, filter1.denominator, accel);
end

