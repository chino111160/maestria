idf_component_register(SRCS "main.c"
                       INCLUDE_DIRS ".")
# Capa 1 de la verificación: advertencias ampliadas (docs/03-verificacion.md)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra)
