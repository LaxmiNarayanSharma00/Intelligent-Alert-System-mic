Here is a complete, professional `README.md` file for your project.

-----

# Intelligent Alert Escalation & Resolution System

This is a full-stack, event-driven system built for the MoveInSync Case Study. It ingests alerts from various sources, processes them against a dynamic rule engine, and displays real-time analytics on a React dashboard.

The system is containerized with Docker and includes a FastAPI backend, Celery workers for background jobs, a PostgreSQL database, a Redis cache, and a React (Vite) frontend.

-----

## 🚀 Core Features

This project successfully implements all requirements from the case study:

  * **Centralized API Ingestion:** A core `POST /api/v1/alerts` endpoint to ingest alerts from any source.
  * **Dynamic Rule Engine:** Alert logic (e.g., "3 strikes in 1 hour") is not hardcoded. It's read from a `data/rules.json` file at runtime.
  * **Background Auto-Resolution:** A Celery worker (`run_auto_close_job`) runs periodically to automatically close alerts based on rules (e.g., "document\_valid == true") or time expiration.
  * **Alert History Tracking:** Every status change (`OPEN` → `ESCALATED` → `RESOLVED`) is logged in the database and visible in the UI.
  * **Full-Stack React Dashboard:** A complete web UI with authentication to visualize and interact with the system.
      * **Real-time Analytics:** See counts of "Open" and "Escalated" alerts.
      * **Top Offenders:** View a leaderboard of drivers with the most active alerts.
      * **Trend-Over-Time Graph:** A line chart showing new alerts created over the last 30 days.
      * **Alert Drill-Down:** Click any alert to view its full history and metadata.
      * **Manual Resolution:** Manually resolve any active alert with the click of a button.
      * **Config Overview:** A bonus page to view the live `rules.json` config loaded on the server.
  * **High-Performance Caching:** Expensive dashboard and trend endpoints are cached in Redis to ensure a fast UI and low database load.
  * **System Monitoring:** A `GET /metrics` endpoint is exposed for Prometheus scraping.
  * **Robust Error Handling:** A global exception handler prevents crashes and provides clean error messages to the user.

-----

## 🛠 Tech Stack

| Category | Technology |
| :--- | :--- |
| **Backend** | Python, FastAPI, Gunicorn |
| **Frontend** | React, Vite, MUI (Material-UI) |
| **Database** | PostgreSQL |
| **Background Jobs** | Celery |
| **Caching / Broker** | Redis |
| **Charting** | Recharts |
| **Containerization** | Docker & Docker Compose |
| **Dependencies** | Poetry (Backend), NPM (Frontend) |

-----

## 🏛 System Architecture

The application runs as a cohesive system of microservices managed by `docker-compose`.

1.  **Frontend (`frontend-1`):** The React UI (on port `5173`) sends API requests to the backend.
2.  **Backend (`api-1`):** The FastAPI server (on port `8000`) handles all HTTP requests. It's the only service that talks to the database directly.
3.  **Database (`db-1`):** A PostgreSQL container that stores all alert data.
4.  **Cache (`redis-1`):** A Redis container that serves two roles:
      * **Cache:** Stores results for expensive API calls (like `/dashboard/summary`).
      * **Broker:** Manages the task queue for Celery.
5.  **Scheduler (`beat-1`):** A Celery Beat container that schedules the periodic "auto-close" job.
6.  **Worker (`worker-1`):** A Celery Worker container that executes the "auto-close" job by querying the database.

-----

## 🏃‍♂️ How to Run the Project

This project is fully containerized. The only prerequisites are **Docker** and **Docker Compose**.

1.  **Clone the repository:**

    ```bash
    git clone https://.../intelligent_alert_system.git
    cd intelligent_alert_system
    ```

2.  **Build and run all services:**

    ```bash
    docker-compose up --build
    ```

    *(The first build will take a few minutes. Subsequent starts will be much faster.)*

3.  **Access the application:**

      * **Frontend UI:** `http://localhost:5173`
      * **Backend API Docs (Swagger):** `http://localhost:8000/docs`
      * **Backend Monitoring:** `http://localhost:8000/metrics`

4.  **Login:**

      * **Username:** `testuser`
      * **Password:** `testpass`

-----

## 🧪 End-to-End Demo Flow

To test all system features, follow this flow:

1.  **Start the stack:** Run `docker-compose up`.
2.  **Log in:** Go to `http://localhost:5173` and log in.
3.  **Simulate Events:** Open a terminal and get your token:
    ```bash
    curl -X POST "http://localhost:8000/api/v1/token" -H "Content-Type: application/x-www-form-urlencoded" -d "username=testuser&password=testpass"
    set TOKEN=...your_token...
    ```
4.  **Test Escalation:** Post 3 "overspeed" alerts. The 3rd one will be automatically escalated by the Rule Engine.
    ```bash
    # Post this 3 times
    curl -X POST "http://localhost:8000/api/v1/alerts" -H "Authorization: Bearer %TOKEN%" -H "Content-Type: application/json" -d "{\"source_type\": \"overspeed\", \"event_data\": {\"driver_id\": \"D456\"}}"
    ```
5.  **Test Auto-Close:** Post a "compliance" alert.
    ```bash
    curl -X POST "http://localhost:8000/api/v1/alerts" -H "Authorization: Bearer %TOKEN%" -H "Content-Type: application/json" -d "{\"source_type\": \"compliance\", \"event_data\": {\"driver_id\": \"D789\", \"document_valid\": true}}"
    ```
6.  **View Results:**
      * **Refresh the UI:** The "Dashboard" will show "Open: 2" and "Escalated: 1". The trend chart and top offenders will be populated.
      * **Wait 5 minutes:** The Celery worker will run.
      * **Refresh again:** The "Dashboard" will update to "Open: 2" and the "compliance" alert will move to the "Recent Auto-Closed" table.
      * **Drill Down:** Go to the "All Alerts" page, click "View" on the escalated alert, and click "Manually Resolve" to test the final lifecycle step.

-----

## 🧠 Design Choices & Trade-offs (Req 5)

  * **Asynchronous vs. Synchronous Escalation:**

      * **Choice:** Escalation logic runs *synchronously* in the `POST /alerts` request.
      * **Trade-off:** This guarantees that an escalation is processed immediately and the API response reflects the escalated state. However, it adds a few milliseconds of latency to the ingestion endpoint. The alternative was a Celery task, which would be faster for the user but would process the escalation with a slight delay.

  * **Rules in JSON vs. Database:**

      * **Choice:** Rules are loaded from a `data/rules.json` file on the server.
      * **Trade-off:** This is simple, fast to read, and doesn't require a complex "Rules" table in the DB. The major downside is that updating a rule requires a **server restart** to take effect. A DB-driven approach would be more dynamic but more complex.

  * **`create_all()` vs. Alembic Migrations:**

      * **Choice:** Used SQLAlchemy's `Base.metadata.create_all()` on startup.
      * **Trade-off:** This is perfect for development and case studies, as it requires zero setup. This is **not production-safe**, as it cannot handle schema changes (like adding a column). A production system would use a migration tool like **Alembic**.

  * **Caching Strategy:**

      * **Choice:** Implemented a 60-second TTL cache on the main dashboard and a 10-minute cache on the trends API.
      * **Trade-off:** This drastically reduces database load and makes the UI feel instant. The trade-off is **eventual consistency**: when an alert is created, the dashboard will show stale data for up to 60 seconds, which is an acceptable business cost for this type of analytical view.
      * **Trade-off:** This drastically reduces database load and makes the UI feel instant. The trade-off is **eventual consistency**: when an alert is created, the dashboard will show stale data for up to 60 seconds, which is an acceptable business cost for this type of analytical view.


curl -X POST "http://localhost:8000/api/v1/token" -H "Content-Type: application/x-www-form-urlencoded" -d "username=testuser&password=testpass"
set TOKEN=...your_token...       -->

# Post this 3 times
curl -X POST "http://localhost:8000/api/v1/alerts" -H "Authorization: Bearer %TOKEN%" -H "Content-Type: application/json" -d "{\"source_type\": \"overspeed\", \"event_data\": {\"driver_id\": \"D456\"}}"

curl -X POST "http://localhost:8000/api/v1/alerts" -H "Authorization: Bearer %TOKEN%" -H "Content-Type: application/json" -d "{\"source_type\": \"compliance\", \"event_data\": {\"driver_id\": \"D789\", \"document_valid\": true}}"

curl -X POST "http://localhost:8000/api/v1/alerts" -H "Authorization: Bearer %TOKEN%" -H "Content-Type: application/json" -d "{\"source_type\": \"feedback_negative\", \"severity\": \"MEDIUM\", \"event_data\": {\"driver_id\": \"Driver_FB22\", \"rating\": 2, \"comment\": \"Driver was not wearing uniform.\"}}"