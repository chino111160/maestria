FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.lock ./
RUN pip install --require-hashes -r requirements.lock
COPY pyproject.toml README.md ./
COPY mes ./mes
RUN groupadd --gid 10001 mes \
    && useradd --uid 10001 --gid mes --no-create-home mes \
    && mkdir /data \
    && chown mes:mes /data
USER mes
ENV DATABASE_PATH=/data/mes.sqlite3
CMD ["uvicorn", "mes.api:app", "--host", "0.0.0.0", "--port", "8000"]

