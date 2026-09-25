    clc; clear
file = '/Users/ismaelminchala/Documents/Ismael/UCuenca/DSP/m-codes/ch02/audio-dtmf/Dtmf-2.wav';            % .wav file name
% file = 'Korg-Triton-Slow-Choir-ST-C4.wav'
% file = 'Casio-MT-600-Explosion.wav'
[y, Fs] = audioread(file);              % Audio read from file

N = length(y);
% for k = 1 : N
%    yi(2*(k-1)+1:2*(k-1)+2) = y(k:k+1);
% end

% yi = y(:,1);
% y = yi;

Nsamps = length(y);                     % # of samples
t = (1/Fs) * (1:Nsamps);                % Time vector
k = 1 : 10;
T = 1 / Fs;
Omega_c = 2*pi*600;
wc = Omega_c * T
h = sin(wc*k)./(pi*k);
% y = conv(y, h);
p = audioplayer(y, Fs);
play(p, [1 (get(p, 'SampleRate') * 3)]);

y_fft = abs(fft(y));                    % Fourier magnitude
y_fft = y_fft(1:Nsamps/2);              % Discard Half of Points
f = Fs*(0:Nsamps/2-1)/Nsamps;           % Frequency vector

figure
subplot(2,1,1)
plot(t, y(1:length(t)))
xlabel('Time (s)')
ylabel('Amplitude')
title('Tuning Fork A4 in Time Domain')

subplot(2,1,2)
plot(f, y_fft)
xlim([0 2000])
xlabel('Frequency (Hz)')
ylabel('Amplitude')
title('Frequency Response of Tuning Fork A4')