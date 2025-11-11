# # File: Dockerfile

# # --- Stage 1: Build ---
# # Use the official Python image
# FROM python:3.11-slim-buster AS builder

# # Set working directory
# WORKDIR /app

# # Install poetry (a modern package manager)
# RUN pip install poetry

# # Copy only dependency files
# COPY poetry.lock pyproject.toml /app/

# # Install dependencies (without dev)
# # We use this instead of requirements.txt for better dependency locking
# RUN poetry config virtualenvs.create false && \
#     poetry install --no-root

# # --- Stage 2: Production ---
# FROM python:3.11-slim-buster

# WORKDIR /app

# # Copy project files
# COPY pyproject.toml poetry.lock ./

# # Install poetry and dependencies
# RUN pip install poetry && \
#     poetry config virtualenvs.create false && \
#     poetry install --no-root

# # Copy application code
# COPY src/intelligent_alert_system ./src/intelligent_alert_system
# COPY data ./data
# COPY main.py .

# EXPOSE 8000

# CMD ["gunicorn", "-k", "uvicorn.workers.UvicornWorker", "-c", "gunicorn_conf.py", "main:app"]

# --- Stage 1: Build ---
# This stage installs dependencies
# File: Dockerfile (Corrected)

# --- Stage 1: Build ---
# This stage installs dependencies
FROM python:3.11-slim-buster AS builder

WORKDIR /app

RUN pip install poetry

COPY poetry.lock pyproject.toml /app/

# Install dependencies (only main group)
RUN poetry config virtualenvs.create false && \
    poetry install --only main --no-root

# --- Stage 2: Production ---
# This stage builds the final, lean image
FROM python:3.11-slim-buster

WORKDIR /app

# --- THIS IS THE FIX ---
# Copy the entire /usr/local directory from the builder.
# This includes both 'lib' (the packages) and 'bin' (the executables
# like celery, gunicorn, and uvicorn)
COPY --from=builder /usr/local /usr/local
# ----------------------

# Copy the application code
COPY src/intelligent_alert_system ./src/intelligent_alert_system
COPY data ./data
COPY main.py .
COPY gunicorn_conf.py .

EXPOSE 8000

# The default command for the API container
CMD ["gunicorn", "-c", "gunicorn_conf.py", "main:app"]