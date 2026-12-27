FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=5050
WORKDIR /app
RUN pip install --no-cache-dir Flask nltk
COPY server/djangoapp/microservices/ ./
EXPOSE 5050
CMD ["python", "app.py"]
