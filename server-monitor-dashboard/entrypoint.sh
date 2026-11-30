#!/bin/sh
set -e

echo "Waiting for MySQL..."
python - <<'PY'
import os, time, pymysql
for attempt in range(60):
    try:
        conn = pymysql.connect(
            host=os.environ.get("DB_HOST", "mysql-service"),
            port=int(os.environ.get("DB_PORT", "3306")),
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            database=os.environ["DB_NAME"],
            connect_timeout=3,
        )
        conn.close()
        print("MySQL is ready.")
        break
    except Exception:
        if attempt == 59:
            raise
        time.sleep(2)
PY

python manage.py migrate --noinput
exec gunicorn monitor_project.wsgi:application --bind 0.0.0.0:8000
