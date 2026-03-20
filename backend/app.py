import os
import time
import logging
from flask import Flask, jsonify
import mysql.connector
from mysql.connector import Error

# ── Logging to stdout (Docker captures this) ──────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

app = Flask(__name__)


# ── DB config from environment variables only ─────────────────────────────────
def _db_config() -> dict:
    return {
        "host": os.environ["DB_HOST"],
        "port": int(os.environ.get("DB_PORT", 3306)),
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
        "database": os.environ["DB_NAME"],
        "connection_timeout": 5,
    }


def get_db_connection():
    return mysql.connector.connect(**_db_config())


# ── Startup: wait for MySQL ─────────────────────────────
def wait_for_db(max_retries: int = 40, delay: int = 3) -> bool:
    """
    Retry connecting to MySQL up to max_retries times.
    Returns True when a connection succeeds, False if all retries exhausted.
    The backend does NOT exit on failure – it keeps running so /health will
    report the real status once MySQL comes back (e.g. after a restart).
    """
    logger.info("Waiting for MySQL to be ready…")
    for attempt in range(1, max_retries + 1):
        try:
            conn = get_db_connection()
            conn.close()
            logger.info("MySQL is ready – starting Flask server.")
            return True
        except Error as exc:
            logger.warning(
                "DB not ready (attempt %d/%d): %s", attempt, max_retries, exc
            )
            time.sleep(delay)
    logger.error(
        "Could not reach MySQL after %d attempts. "
        "Server will start anyway; /health will report unhealthy.",
        max_retries,
    )
    return False


# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    logger.info("GET /")
    return jsonify({"status": "ok", "message": "Backend API is running"})


@app.route("/health")
def health():
    logger.info("GET /health")
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return jsonify({"status": "healthy", "database": "connected"})
    except Error as exc:
        logger.error("Health-check DB query failed: %s", exc)
        return (
            jsonify(
                {
                    "status": "unhealthy",
                    "database": "disconnected",
                    "error": str(exc),
                }
            ),
            500,
        )


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    wait_for_db()
    port = int(os.environ.get("PORT", 5000))
    logger.info("Starting Flask on 0.0.0.0:%d", port)
    app.run(host="0.0.0.0", port=port, debug=False)