FROM python:3.13.8-slim

# Stops python from writing and recompiling on the container
ENV PYTHONDONTWRITEBYTECODE=1
# Makes logs appear as they happen
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Run the app as a non-root user
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 5000

# Bind to all interfaces so the container is reachable on the compose network
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--threads", "2", "app:create_app()"]
