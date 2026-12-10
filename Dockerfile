FROM python:3.9-slim-bullseye
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --progress-bar off -r requirements.txt
COPY src/ ./src/
COPY tests/ ./tests/
RUN useradd -m netops && mkdir -p /app/reports && chown -R netops:netops /app
USER netops
ENV PYTHONPATH=/app
CMD ["python3", "src/cisco_apis/dnac_inventory.py"]
