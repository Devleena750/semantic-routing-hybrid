import sqlite3
from pathlib import Path
from datetime import datetime


class Database:

    def __init__(self):

        base_dir = Path(
            __file__
        ).resolve().parent

        self.db_path = (
                base_dir /
                "optimizer.db"
        )

        self.create_table()

    def connect(self):

        connection = sqlite3.connect(
            self.db_path
        )

        connection.row_factory = (
            sqlite3.Row
        )

        return connection

    def create_table(self):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS query_history (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                query TEXT NOT NULL,

                intent TEXT,

                complexity TEXT,

                selected_service TEXT,

                original_cost REAL,

                optimized_cost REAL,

                cost_saved REAL,

                original_latency_ms REAL,

                optimized_latency_ms REAL,

                latency_saved_ms REAL,

                optimization_percentage REAL,

                similarity REAL,

                confidence TEXT,

                cost_weight REAL,

                latency_weight REAL,

                created_at TEXT

            )
            """
        )

        connection.commit()

        self.ensure_columns(
            connection
        )

        connection.close()

    def ensure_columns(
            self,
            connection
    ):

        cursor = connection.cursor()

        cursor.execute(
            "PRAGMA table_info(query_history)"
        )

        existing_columns = {

            row["name"]

            for row in cursor.fetchall()

        }

        required_columns = {

            "latency_saved_ms":
                "REAL",

            "similarity":
                "REAL",

            "confidence":
                "TEXT",

            "cost_weight":
                "REAL",

            "latency_weight":
                "REAL",

            "created_at":
                "TEXT"

        }

        for column, column_type in (
                required_columns.items()
        ):

            if column not in existing_columns:

                cursor.execute(
                    f"""
                    ALTER TABLE query_history
                    ADD COLUMN {column}
                    {column_type}
                    """
                )

        connection.commit()

    def save_query(
            self,
            query,
            classification,
            optimization
    ):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO query_history (

                query,
                intent,
                complexity,
                selected_service,
                original_cost,
                optimized_cost,
                cost_saved,
                original_latency_ms,
                optimized_latency_ms,
                latency_saved_ms,
                optimization_percentage,
                similarity,
                confidence,
                cost_weight,
                latency_weight,
                created_at

            )

            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?
            )
            """,

            (

                query,

                classification[
                    "intent"
                ],

                classification[
                    "complexity"
                ],

                optimization[
                    "selected_service"
                ],

                optimization[
                    "original_cost"
                ],

                optimization[
                    "optimized_cost"
                ],

                optimization[
                    "cost_saved"
                ],

                optimization[
                    "original_latency_ms"
                ],

                optimization[
                    "optimized_latency_ms"
                ],

                optimization[
                    "latency_saved_ms"
                ],

                optimization[
                    "optimization_percentage"
                ],

                classification[
                    "similarity"
                ],

                classification[
                    "confidence"
                ],

                optimization[
                    "cost_weight"
                ],

                optimization[
                    "latency_weight"
                ],

                datetime.now().isoformat()

            )
        )

        connection.commit()

        connection.close()

    def get_history(
            self,
            limit=20
    ):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *

            FROM query_history

            ORDER BY id DESC

            LIMIT ?
            """,
            (limit,)
        )

        rows = cursor.fetchall()

        connection.close()

        return [
            dict(row)
            for row in rows
        ]

    def get_statistics(self):

        connection = self.connect()

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT

                COUNT(*) AS total_queries,

                COALESCE(
                    SUM(cost_saved),
                    0
                ) AS total_cost_saved,

                COALESCE(
                    AVG(cost_saved),
                    0
                ) AS average_cost_saved,

                COALESCE(
                    AVG(latency_saved_ms),
                    0
                ) AS average_latency_saved_ms,

                COALESCE(
                    AVG(optimization_percentage),
                    0
                ) AS average_optimization_percentage,

                COALESCE(
                    AVG(similarity),
                    0
                ) AS average_similarity

            FROM query_history
            """
        )

        summary = dict(
            cursor.fetchone()
        )

        cursor.execute(
            """
            SELECT
                selected_service,
                COUNT(*) AS count

            FROM query_history

            GROUP BY selected_service

            ORDER BY count DESC
            """
        )

        service_rows = (
            cursor.fetchall()
        )

        service_usage = {

            row["selected_service"]:
                row["count"]

            for row in service_rows

        }

        cursor.execute(
            """
            SELECT
                intent,
                COUNT(*) AS count

            FROM query_history

            GROUP BY intent

            ORDER BY count DESC
            """
        )

        intent_usage = {

            row["intent"]:
                row["count"]

            for row in cursor.fetchall()

        }

        cursor.execute(
            """
            SELECT
                complexity,
                COUNT(*) AS count

            FROM query_history

            GROUP BY complexity

            ORDER BY count DESC
            """
        )

        complexity_usage = {

            row["complexity"]:
                row["count"]

            for row in cursor.fetchall()

        }

        cursor.execute(
            """
            SELECT
                confidence,
                COUNT(*) AS count

            FROM query_history

            GROUP BY confidence

            ORDER BY count DESC
            """
        )

        confidence_distribution = {

            row["confidence"]:
                row["count"]

            for row in cursor.fetchall()

        }

        cursor.execute(
            """
            SELECT
                created_at,
                optimization_percentage

            FROM query_history

            ORDER BY id ASC

            LIMIT 50
            """
        )

        optimization_trend = [

            dict(row)

            for row in cursor.fetchall()

        ]

        most_used_service = None
        most_used_service_count = 0

        if service_usage:

            most_used_service = max(
                service_usage,
                key=service_usage.get
            )

            most_used_service_count = (
                service_usage[
                    most_used_service
                ]
            )

        connection.close()

        summary.update({

            "most_used_service":
                most_used_service,

            "most_used_service_count":
                most_used_service_count,

            "service_usage":
                service_usage,

            "intent_usage":
                intent_usage,

            "complexity_usage":
                complexity_usage,

            "confidence_distribution":
                confidence_distribution,

            "optimization_trend":
                optimization_trend

        })

        return summary