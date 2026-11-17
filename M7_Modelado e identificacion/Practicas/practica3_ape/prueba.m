d = daq("ni"); d.Rate = 10000;
addoutput(d,"myDAQ1","ao0","Voltage");
addinput(d,"myDAQ1","ai1","Voltage");
y = readwrite(d, zeros(10000,1), "OutputFormat","Matrix");
fprintf('0 V: min %.2f  max %.2f  desv %.3f\n', min(y), max(y), std(y));
figure; plot(y(1:300)); grid on; title('ai1 con motor a 0 V')