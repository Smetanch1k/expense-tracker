from flask import Flask, request, jsonify
import sqlite3
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Разрешаем CORS для взаимодействия с клиентами

# Подключение к базе данных и создание таблицы
def connect_db():
    conn = sqlite3.connect("finance.db", check_same_thread=False)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            type TEXT,
            amount REAL,
            comment TEXT
        )
    """)
    conn.commit()
    return conn, cur

conn, cur = connect_db()

@app.route("/transactions", methods=["GET"])
def get_transactions():
    cur.execute("SELECT * FROM transactions")
    rows = cur.fetchall()
    transactions = [
        {"id": row[0], "date": row[1], "type": row[2], "amount": row[3], "comment": row[4]} for row in rows
    ]
    return jsonify(transactions)

@app.route("/transaction", methods=["POST"])
def add_transaction():
    data = request.json
    cur.execute("INSERT INTO transactions (date, type, amount, comment) VALUES (?, ?, ?, ?)",
                (data["date"], data["type"], data["amount"], data["comment"]))
    conn.commit()
    return jsonify({"message": "Транзакция добавлена!", "id": cur.lastrowid})

@app.route("/transaction/<int:transaction_id>", methods=["DELETE"])
def delete_transaction(transaction_id):
    cur.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    conn.commit()
    return jsonify({"message": "Транзакция удалена!"})

@app.route("/transaction/<int:transaction_id>", methods=["PUT"])
def update_transaction(transaction_id):
    data = request.json
    cur.execute("UPDATE transactions SET date = ?, type = ?, amount = ?, comment = ? WHERE id = ?",
                (data["date"], data["type"], data["amount"], data["comment"], transaction_id))
    conn.commit()
    return jsonify({"message": "Транзакция обновлена!"})

@app.route("/summary", methods=["GET"])
def get_summary():
    cur.execute("SELECT SUM(amount) FROM transactions WHERE type='Доход'")
    total_income = cur.fetchone()[0] or 0
    cur.execute("SELECT SUM(amount) FROM transactions WHERE type='Расход'")
    total_expense = cur.fetchone()[0] or 0
    return jsonify({"Доход": total_income, "Расход": total_expense, "Баланс": total_income - total_expense})

@app.route("/")
def home():
    return "Сервер жұмысын атқарып тұр!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
