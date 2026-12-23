
from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DATABASE = "expenses.db"

CATEGORIES = ["Food", "Travel", "Shopping", "Education", "Other"]


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# HTML Dashboard Template
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Expense Tracker</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            font-family: Arial, sans-serif;
            background: #f2f4f8;
            margin: 0;
            padding: 40px 20px;
            color: #263238;
        }

        .container {
            max-width: 950px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 14px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.06);
        }

        h1 {
            color: #263b63;
            margin-bottom: 8px;
        }

        .subtitle {
            color: #777;
        }

        .total {
            background: #e8f0ff;
            padding: 22px;
            border-radius: 10px;
            margin: 25px 0;
        }

        .total h2 {
            color: #263b63;
            font-size: 30px;
            margin-bottom: 0;
        }

        .form-section {
            margin-bottom: 30px;
        }

        input, select {
            padding: 12px;
            margin: 5px 3px;
            border: 1px solid #ccc;
            border-radius: 6px;
            font-size: 14px;
        }

        input {
            width: 200px;
        }

        select {
            min-width: 150px;
        }

        button, .edit-btn, .cancel-btn {
            padding: 11px 16px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            text-decoration: none;
            font-size: 14px;
            display: inline-block;
        }

        .add-btn, .update-btn {
            background: #263b63;
            color: white;
        }

        .edit-btn {
            background: #e8a52b;
            color: white;
        }

        .delete-btn {
            background: #dc3545;
            color: white;
        }

        .cancel-btn {
            background: #777;
            color: white;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 18px;
        }

        th, td {
            padding: 15px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }

        th {
            background: #f0f3f8;
        }

        .actions {
            display: flex;
            gap: 8px;
            align-items: center;
        }

        .actions form {
            margin: 0;
        }

        .empty {
            text-align: center;
            color: #888;
            padding: 25px;
        }

        @media (max-width: 650px) {
            body {
                padding: 15px;
            }

            .container {
                padding: 18px;
                overflow-x: auto;
            }

            input, select {
                width: 100%;
                margin: 5px 0;
            }
        }
    </style>
</head>

<body>

<div class="container">

    <h1>Expense Tracker</h1>
    <p class="subtitle">Manage your daily expenses easily.</p>

    <div class="total">
        <h3>Total Expenses</h3>
        <h2>₹{{ "%.2f"|format(total) }}</h2>
    </div>

    <div class="form-section">

        {% if expense %}

            <h3>Edit Expense</h3>

            <form method="POST">

                <input
                    type="text"
                    name="title"
                    value="{{ expense.title }}"
                    placeholder="Expense name"
                    required
                >

                <input
                    type="number"
                    name="amount"
                    value="{{ expense.amount }}"
                    min="0.01"
                    step="0.01"
                    placeholder="Amount"
                    required
                >

                <select name="category" required>

                    {% for category in categories %}
                        <option
                            value="{{ category }}"
                            {% if expense.category == category %}
                                selected
                            {% endif %}
                        >
                            {{ category }}
                        </option>
                    {% endfor %}

                </select>

                <button class="update-btn" type="submit">
                    Update Expense
                </button>

                <a class="cancel-btn" href="/">
                    Cancel
                </a>

            </form>

        {% else %}

            <h3>Add New Expense</h3>

            <form method="POST" action="/add">

                <input
                    type="text"
                    name="title"
                    placeholder="Expense name"
                    required
                >

                <input
                    type="number"
                    name="amount"
                    placeholder="Amount"
                    min="0.01"
                    step="0.01"
                    required
                >

                <select name="category" required>

                    <option value="">Select Category</option>

                    {% for category in categories %}
                        <option value="{{ category }}">
                            {{ category }}
                        </option>
                    {% endfor %}

                </select>

                <button class="add-btn" type="submit">
                    Add Expense
                </button>

            </form>

        {% endif %}

    </div>

    <h3>Expense History</h3>

    <table>

        <tr>
            <th>Name</th>
            <th>Amount</th>
            <th>Category</th>
            <th>Action</th>
        </tr>

        {% for item in expenses %}

        <tr>

            <td>{{ item.title }}</td>

            <td>₹{{ "%.2f"|format(item.amount) }}</td>

            <td>{{ item.category }}</td>

            <td>

                <div class="actions">

                    <a
                        class="edit-btn"
                        href="{{ url_for('edit_expense', expense_id=item.id) }}"
                    >
                        Edit
                    </a>

                    <form
                        method="POST"
                        action="{{ url_for('delete_expense', expense_id=item.id) }}"
                        onsubmit="return confirm('Delete this expense?');"
                    >

                        <button class="delete-btn" type="submit">
                            Delete
                        </button>

                    </form>

                </div>

            </td>

        </tr>

        {% else %}

        <tr>
            <td colspan="4" class="empty">
                No expenses added yet.
            </td>
        </tr>

        {% endfor %}

    </table>

</div>

</body>
</html>
"""


# Dashboard
@app.route("/")
def home():

    conn = get_db()

    expenses = conn.execute(
        "SELECT * FROM expenses ORDER BY id DESC"
    ).fetchall()

    total = conn.execute(
        "SELECT SUM(amount) FROM expenses"
    ).fetchone()[0] or 0

    conn.close()

    return render_template_string(
        HTML,
        expenses=expenses,
        total=total,
        categories=CATEGORIES,
        expense=None
    )


# Add Expense
@app.route("/add", methods=["POST"])
def add_expense():

    title = request.form.get("title", "").strip()
    amount = request.form.get("amount", "").strip()
    category = request.form.get("category", "").strip()

    try:
        amount = float(amount)

        if not title or amount <= 0 or category not in CATEGORIES:
            return "Invalid expense details", 400

    except ValueError:
        return "Invalid amount", 400

    conn = get_db()

    conn.execute(
        """
        INSERT INTO expenses (title, amount, category)
        VALUES (?, ?, ?)
        """,
        (title, amount, category)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


# Edit Expense
@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):

    conn = get_db()

    expense = conn.execute(
        "SELECT * FROM expenses WHERE id = ?",
        (expense_id,)
    ).fetchone()

    if expense is None:
        conn.close()
        return "Expense not found", 404

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        amount = request.form.get("amount", "").strip()
        category = request.form.get("category", "").strip()

        try:
            amount = float(amount)

            if not title or amount <= 0 or category not in CATEGORIES:
                conn.close()
                return "Invalid expense details", 400

        except ValueError:
            conn.close()
            return "Invalid amount", 400

        conn.execute(
            """
            UPDATE expenses
            SET title = ?, amount = ?, category = ?
            WHERE id = ?
            """,
            (title, amount, category, expense_id)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    expenses = conn.execute(
        "SELECT * FROM expenses ORDER BY id DESC"
    ).fetchall()

    total = conn.execute(
        "SELECT SUM(amount) FROM expenses"
    ).fetchone()[0] or 0

    conn.close()

    return render_template_string(
        HTML,
        expenses=expenses,
        total=total,
        categories=CATEGORIES,
        expense=expense
    )


# Delete Expense
@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):

    conn = get_db()

    conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


# Run Application
if __name__ == "__main__":

    create_table()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
