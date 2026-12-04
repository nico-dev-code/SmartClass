import sqlite3

from pathlib import Path
from contextlib import closing


DATABASE = Path(__file__).resolve().parent / "smartclass.db"


# =========================
# CONNECTION
# =========================

def get_connection():

    connection = sqlite3.connect(DATABASE)

    connection.row_factory = sqlite3.Row

    return connection


# =========================
# INITIALIZATION
# =========================

def init_database():

    with closing(get_connection()) as connection:

        with connection:

            connection.executescript("""

                CREATE TABLE IF NOT EXISTS measurements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    temperature REAL NOT NULL,
                    humidity REAL NOT NULL,
                    pressure REAL NOT NULL,
                    comfort INTEGER NOT NULL
                        CHECK (comfort BETWEEN 0 AND 100),
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vote TEXT NOT NULL
                        CHECK (vote IN (
                            'cold',
                            'comfortable',
                            'hot'
                        )),
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );

                CREATE INDEX IF NOT EXISTS idx_measurements_date
                ON measurements(created_at);

            """)


# =========================
# MEASUREMENTS
# =========================

def save_measurement(temperature, humidity, pressure, comfort):

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("""

                INSERT INTO measurements (
                    temperature,
                    humidity,
                    pressure,
                    comfort
                )

                VALUES (?, ?, ?, ?)

            """, (temperature, humidity, pressure, comfort))


def get_latest_measurement():

    with closing(get_connection()) as connection:

        measurement = connection.execute("""

            SELECT *
            FROM measurements
            ORDER BY created_at DESC, id DESC
            LIMIT 1

        """).fetchone()

        return dict(measurement) if measurement else None


def get_measurements(days=1):

    with closing(get_connection()) as connection:

        measurements = connection.execute("""

            SELECT *
            FROM measurements
            WHERE date(created_at, 'localtime') >=
                  date('now', 'localtime', ?)
            ORDER BY created_at DESC, id DESC

        """, (f"-{days - 1} days",)).fetchall()

        return [dict(row) for row in measurements]


# =========================
# FEEDBACK
# =========================

def save_feedback(vote):

    if vote not in ("cold", "comfortable", "hot"):
        raise ValueError("Invalid feedback vote")

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("""

                INSERT INTO feedback (vote)
                VALUES (?)

            """, (vote,))


def get_feedback_statistics():

    statistics = {
        "cold": 0,
        "comfortable": 0,
        "hot": 0
    }

    with closing(get_connection()) as connection:

        results = connection.execute("""

            SELECT vote, COUNT(*) AS total
            FROM feedback
            GROUP BY vote

        """).fetchall()

        for row in results:

            statistics[row["vote"]] = row["total"]

    return statistics


# =========================
# DIRECT EXECUTION
# =========================

if __name__ == "__main__":

    init_database()

    print("Database successfully initialized.")