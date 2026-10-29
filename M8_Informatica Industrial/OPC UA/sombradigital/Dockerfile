FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir asyncua==2.1.0
COPY fusion.py sombra_servidor.py registrador_suscripcion.py csa_umbral_demo.py ./
EXPOSE 14850
CMD ["python", "sombra_servidor.py"]
