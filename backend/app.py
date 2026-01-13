from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import os

app = Flask(__name__)
CORS(app)

db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)


cursor = db.cursor(dictionary=True)

@app.route('/create_poll', methods=['POST'])
def create_poll():
    data = request.json
    question = data['question']
    options = data['options']

    cursor.execute("INSERT INTO polls (question) VALUES (%s)", (question,))
    poll_id = cursor.lastrowid

    for opt in options:
        cursor.execute(
            "INSERT INTO options (poll_id, option_text) VALUES (%s, %s)",
            (poll_id, opt)
        )

    db.commit()
    return jsonify({"message": "Poll created"})

@app.route('/poll/<int:poll_id>')
def get_poll(poll_id):
    cursor.execute("SELECT * FROM polls WHERE id=%s", (poll_id,))
    poll = cursor.fetchone()

    cursor.execute("SELECT * FROM options WHERE poll_id=%s", (poll_id,))
    options = cursor.fetchall()

    return jsonify({"poll": poll, "options": options})

@app.route('/vote/<int:option_id>', methods=['POST'])
def vote(option_id):
    cursor.execute(
        "UPDATE options SET votes = votes + 1 WHERE id=%s",
        (option_id,)
    )
    db.commit()
    return jsonify({"message": "Vote registered"})
@app.route('/polls', methods=['GET'])
def get_all_polls():
    cursor.execute("SELECT * FROM polls")
    polls = cursor.fetchall()
    return jsonify(polls)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
