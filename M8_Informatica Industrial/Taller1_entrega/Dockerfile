# Taller 1 · Informática Industrial (MCIE) · imagen base para los ejercicios
FROM ubuntu:24.04

RUN apt-get update && \
    apt-get install -y iputils-ping nano && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

CMD ["bash"]
