FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && mkdir /data && chown 10001 /data
COPY api.py server.py features.py forecast.py pulse.py schema.sql simulation.json dashboard.html demo.csv ./
USER 10001
ENV PULSE_LOCAL_DB=/data/sandbox.sqlite
CMD ["python","-m","uvicorn","api:app","--host","0.0.0.0","--port","8765"]
