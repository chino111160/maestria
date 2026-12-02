FROM nodered/node-red:5.0.7
# /data es un VOLUME de la imagen base: lo que se copie ahi durante el build se descarta.
# Por eso el flujo va en otra ruta y se le indica a Node-RED con la variable FLOWS.
COPY --chown=node-red:node-red flows.json /usr/src/node-red/flujo-synchrocity.json
ENV FLOWS=/usr/src/node-red/flujo-synchrocity.json
