FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY modelo.py publicador.py fusion.py api_externa.py ./
ENV PYTHONUNBUFFERED=1
RUN useradd --system --no-create-home app
USER app
