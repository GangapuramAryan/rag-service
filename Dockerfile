# Small, official Python base image.
FROM python:3.12-slim

# PYTHONUNBUFFERED: logs appear immediately (not buffered).
# PYTHONDONTWRITEBYTECODE: don't litter .pyc files.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install dependencies first, in their own layer, so Docker can cache them and
# skip re-installing every time only the app code changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the application code.
COPY . .

EXPOSE 8000

# Default command (docker-compose overrides this to also create tables first).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
