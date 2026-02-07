# Use the lightweight base image
FROM restaurant-base-lightweight:latest

WORKDIR /app

# Copy application specific requirements
COPY requirements.txt .

# Install application specific dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY alembic.ini .
COPY alembic/ ./alembic/
COPY scripts/ ./scripts/


ENV PYTHONPATH=/app:/app/src

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]