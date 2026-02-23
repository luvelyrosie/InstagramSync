FROM python:3.11-slim-bookworm

WORKDIR /app

RUN pip install --upgrade pip && \
    pip cache purge

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x docker-entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/app/docker-entrypoint.sh"]