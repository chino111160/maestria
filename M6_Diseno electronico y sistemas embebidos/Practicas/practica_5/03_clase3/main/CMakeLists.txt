idf_component_register(SRCS "main.c"
                       PRIV_REQUIRES esp_adc esp_driver_gpio esp_timer esp_system
                       INCLUDE_DIRS ".")

# Para activar optimizaciones o cambiar stacks al compilar, sin editar main.c:
#   idf.py -DOPT_FLAGS="-DOPT_TEMP_TIMER=1 -DSTACK_T_PANEL=2048" build
# (dejar OPT_FLAGS vacío = valores por defecto de main.c)
if(OPT_FLAGS)
    separate_arguments(_opt_flags UNIX_COMMAND "${OPT_FLAGS}")
    target_compile_options(${COMPONENT_LIB} PRIVATE ${_opt_flags})
endif()
