function datos = cargar_datos(ruta, Ts)
%CARGAR_DATOS  Lee valveProp.xlsx (o .csv/.txt) y devuelve las tres senales.
%
%   datos = valveid.cargar_datos(ruta)
%   datos = valveid.cargar_datos(ruta, Ts)
%
%   Campos devueltos:
%     datos.t   tiempo [s]                       (0 : Ts : (N-1)*Ts)
%     datos.u   voltaje de control [V]           <- variable de ENTRADA
%     datos.q   flujo de salida [l/min]          <- respuesta, incisos 2-4
%     datos.x   posicion de la valvula [rad]     <- respuesta, inciso 5
%     datos.Ts  tiempo de muestreo [s]
%     datos.encabezados  nombres de las columnas
%
%   El enunciado pide Ts = 1 s.

    if nargin < 2 || isempty(Ts), Ts = 1.0; end

    if exist(ruta, 'file') ~= 2
        error('valveid:archivoNoEncontrado', 'No se encuentra el archivo: %s', ruta);
    end

    [~, ~, ext] = fileparts(ruta);
    ext = lower(ext);

    % ---- lectura de la matriz numerica -----------------------------------
    if any(strcmp(ext, {'.xlsx', '.xls', '.xlsm'}))
        if exist('readmatrix', 'file')          % MATLAB R2019a+
            M = readmatrix(ruta);
        elseif exist('xlsread', 'file')         % MATLAB antiguo / Octave con io
            M = xlsread(ruta);
        else
            error('valveid:sinLector', ...
                  'No hay lector de Excel disponible. Guarda el archivo como .csv.');
        end
    else
        if exist('readmatrix', 'file')
            M = readmatrix(ruta);
        else
            M = dlmread(ruta, '', 1, 0);        % salta la fila de encabezado
        end
    end

    % Se descartan filas incompletas (celdas vacias -> NaN)
    M = M(all(isfinite(M), 2), :);

    if size(M, 2) < 3
        error('valveid:pocasColumnas', ...
              'Se esperaban al menos 3 columnas (voltaje, flujo, posicion).');
    end

    % ---- encabezados (informativos) --------------------------------------
    encabezados = {'Control voltage (V)', 'Output flow (l/min)', 'Valve position (rad)'};
    try
        if exist('detectImportOptions', 'file')
            opts = detectImportOptions(ruta);
            encabezados = opts.VariableNames;
        end
    catch
        % se quedan los nombres por defecto
    end

    N = size(M, 1);
    datos.t           = (0:N-1)' * Ts;
    datos.u           = M(:, 1);
    datos.q           = M(:, 2);
    datos.x           = M(:, 3);
    datos.Ts          = Ts;
    datos.encabezados = encabezados;
end
