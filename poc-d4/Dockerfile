FROM python:3.14-slim
# Pango es la dependencia de sistema de WeasyPrint (D-11).
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /poc
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV DATA_DIR=/datos OUT_DIR=/salida
EXPOSE 8080
CMD ["python", "main.py"]
