# File: gunicorn_conf.py

# --- (Req 3: Failure Handling) ---
# Bind to 0.0.0.0 to accept connections from outside the container
bind = "0.0.0.0:8000"

# --- (Req 2: Cost Estimation) ---
# Number of worker processes.
workers = 4

# --- (Req 5: Trade-offs) ---
worker_class = "uvicorn.workers.UvicornWorker"

# --- (Req 6: Monitoring) ---
loglevel = "info"
accesslog = "-"
errorlog = "-"

# --- THIS IS THE CRITICAL FIX ---
# This tells Gunicorn to load the FastAPI app in the main
# process *before* forking the 4 workers.
# This ensures the @app.on_event("startup") runs only ONCE.
preload_app = True