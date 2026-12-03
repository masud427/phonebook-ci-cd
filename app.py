import os
import time
import psycopg2
from flask import Flask, jsonify, request
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

# PostgreSQL connection settings
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("POSTGRES_DB", "phonebook")
DB_USER = os.getenv("DB_USERNAME")
DB_PASSWORD = os.getenv("DB_PASSWORD")


def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        port=5432
    )


def initialize_database():
    for attempt in range(10):
        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS contacts (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    number VARCHAR(50) NOT NULL
                )
            """)

            connection.commit()
            cursor.close()
            connection.close()
            print("PostgreSQL database initialized")
            return

        except psycopg2.OperationalError:
            print("Waiting for PostgreSQL...")
            time.sleep(5)

    raise Exception("Could not connect to PostgreSQL")


@app.route("/")
def home():
    return jsonify({
        "message": "Phonebook API is running",
        "database": "PostgreSQL"
    })


@app.route("/contacts", methods=["GET"])
def get_contacts():
    connection = get_db_connection()
    cursor = connection.cursor(cursor_factory=RealDictCursor)

    cursor.execute("SELECT * FROM contacts ORDER BY id")
    contacts = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(contacts)


@app.route("/contacts", methods=["POST"])
def add_contact():
    data = request.get_json()

    if not data or not data.get("name") or not data.get("number"):
        return jsonify({
            "error": "Name and number are required"
        }), 400

    connection = get_db_connection()
    cursor = connection.cursor(cursor_factory=RealDictCursor)

    cursor.execute(
        """
        INSERT INTO contacts (name, number)
        VALUES (%s, %s)
        RETURNING *
        """,
        (data["name"], data["number"])
    )

    new_contact = cursor.fetchone()

    connection.commit()
    cursor.close()
    connection.close()

    return jsonify(new_contact), 201


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
