FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend backend
COPY frontend frontend
COPY benchmarks benchmarks
RUN mkdir -p /data
ENV DB_PATH=/data/enlazia.db
ENV TRUST_PROXY=1
VOLUME ["/data"]
RUN python -m backend.gate
RUN python -m backend.gate_full
CMD ["sh","-c","uvicorn backend.app:app --host 0.0.0.0 --port ${PORT:-8000} --no-proxy-headers"]
