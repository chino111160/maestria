function run_all()
%RUN_ALL  Ejecuta los cuatro scripts en orden y genera todas las figuras en figs/.
%
%   Uso:  >> run_all

    aqui = fileparts(mfilename('fullpath'));
    addpath(aqui);

    archivos = {'s01_datos', 's02_identificacion_flujo', ...
                's03_validacion_flujo', 's04_posicion_y_control'};

    for i = 1:numel(archivos)
        ejecutar(aqui, archivos{i});
    end

    fprintf('\n\nListo. Revisa la carpeta figs/.\n');
end

% -------------------------------------------------------------------------
function ejecutar(aqui, nombre)
%  Se ejecuta en su propio workspace: el "clear" de cada script no afecta
%  a las variables del bucle de run_all.
    linea = repmat('=', 1, 78);
    fprintf('\n\n%s\n  Ejecutando %s.m\n%s\n', linea, nombre, linea);
    run(fullfile(aqui, [nombre '.m']));
end
