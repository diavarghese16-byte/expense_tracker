from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

DATABASE = Path(__file__).with_name("database.db")


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            type TEXT NOT NULL DEFAULT 'Expense'
        )
    """)

    columns = [row["name"] for row in conn.execute(
        "PRAGMA table_info(expenses)"
    ).fetchall()]

    if "type" not in columns:
        conn.execute(
            "ALTER TABLE expenses ADD COLUMN type TEXT NOT NULL DEFAULT 'Expense'"
        )

    conn.commit()
    conn.close()


def read_transaction_form():
    description = request.form.get("description", "").strip()
    date = request.form.get("date", "").strip()
    category = description.split("(", 1)[0].strip()
    transaction_type = request.form.get("type", "").strip()

    try:
        amount = float(request.form.get("amount", "0"))
    except ValueError:
        amount = 0

    if not description or not category or not date:
        return None, "Please complete every field."

    if amount <= 0:
        return None, "Amount must be greater than zero."

    if transaction_type not in ("Income", "Expense"):
        return None, "Please choose Income or Expense."

    return {
        "name": description,
        "amount": amount,
        "category": category,
        "date": date,
        "type": transaction_type
    }, None


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        data, error = read_transaction_form()

        if error:
            flash(error, "error")
            return redirect(url_for("home"))

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO expenses (name, amount, category, date, type)
            VALUES (?, ?, ?, ?, ?)
        """, (
            data["name"],
            data["amount"],
            data["category"],
            data["date"],
            data["type"]
        ))

        conn.commit()
        conn.close()

        flash("Transaction added successfully.", "success")
        return redirect(url_for("home"))

    search = request.args.get("search", "").strip()
    kind = request.args.get("type", "").strip()
    category = request.args.get("category", "").strip()

    conn = get_db_connection()

    where = []
    params = []

    if search:
        where.append("(name LIKE ? OR category LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%"])

    if kind in ("Income", "Expense"):
        where.append("type = ?")
        params.append(kind)

    if category:
        where.append("category = ?")
        params.append(category)

    sql = "SELECT * FROM expenses"

    if where:
        sql += " WHERE " + " AND ".join(where)

    sql += " ORDER BY date DESC, id DESC"

    transactions = conn.execute(sql, params).fetchall()

    totals = conn.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN type = 'Income' THEN amount END), 0) AS income,
            COALESCE(SUM(CASE WHEN type = 'Expense' THEN amount END), 0) AS expenses
        FROM expenses
    """).fetchone()

    categories = conn.execute(
        "SELECT DISTINCT category FROM expenses ORDER BY category"
    ).fetchall()

    category_totals = conn.execute("""
        SELECT category, SUM(amount) AS total
        FROM expenses
        WHERE type = 'Expense'
        GROUP BY category
        ORDER BY total DESC
    """).fetchall()

    conn.close()

    income = totals["income"]
    expenses = totals["expenses"]

    return render_template(
        "index.html",
        transactions=transactions,
        total_income=income,
        total_expenses=expenses,
        total_balance=income - expenses,
        categories=categories,
        category_totals=category_totals,
        search=search,
        selected_type=kind,
        selected_category=category
    )


# MONTHLY EXPENSE ANALYSIS
@app.route("/monthly-analysis")
def monthly_analysis():

    conn = get_db_connection()

    monthly_data = conn.execute("""
        SELECT
            substr(date, 1, 7) AS month,
            COALESCE(SUM(
                CASE WHEN type = 'Income' THEN amount ELSE 0 END
            ), 0) AS income,
            COALESCE(SUM(
                CASE WHEN type = 'Expense' THEN amount ELSE 0 END
            ), 0) AS expenses
        FROM expenses
        GROUP BY substr(date, 1, 7)
        ORDER BY month ASC
    """).fetchall()

    conn.close()

    # Prepare monthly savings and chart information.
    monthly_reports = []

    for row in monthly_data:
        income = row["income"]
        expenses = row["expenses"]

        monthly_reports.append({
            "month": row["month"],
            "income": income,
            "expenses": expenses,
            "savings": income - expenses
        })

    # Calculate overall totals.
    total_income = sum(item["income"] for item in monthly_reports)
    total_expenses = sum(item["expenses"] for item in monthly_reports)
    total_savings = total_income - total_expenses

    return render_template(
        "monthly_analysis.html",
        monthly_reports=monthly_reports,
        total_income=total_income,
        total_expenses=total_expenses,
        total_savings=total_savings
    )


@app.route("/edit/<int:transaction_id>", methods=["GET", "POST"])
def edit_transaction(transaction_id):
    conn = get_db_connection()

    transaction = conn.execute(
        "SELECT * FROM expenses WHERE id = ?",
        (transaction_id,)
    ).fetchone()

    if transaction is None:
        conn.close()
        flash("Transaction not found.", "error")
        return redirect(url_for("home"))

    if request.method == "POST":
        data, error = read_transaction_form()

        if error:
            conn.close()
            flash(error, "error")
            return redirect(
                url_for("edit_transaction", transaction_id=transaction_id)
            )

        conn.execute("""
            UPDATE expenses
            SET name = ?, amount = ?, category = ?, date = ?, type = ?
            WHERE id = ?
        """, (
            data["name"],
            data["amount"],
            data["category"],
            data["date"],
            data["type"],
            transaction_id
        ))

        conn.commit()
        conn.close()

        flash("Transaction updated successfully.", "success")
        return redirect(url_for("home"))

    categories = conn.execute(
        "SELECT DISTINCT category FROM expenses ORDER BY category"
    ).fetchall()

    conn.close()

    return render_template(
        "edit.html",
        transaction=transaction,
        categories=categories
    )


@app.route("/delete/<int:transaction_id>", methods=["POST"])
def delete_transaction(transaction_id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (transaction_id,)
    )

    conn.commit()
    conn.close()

    flash("Transaction deleted.", "success")
    return redirect(url_for("home"))


if __name__ == "__main__":
    create_table()
    app.run(debug=True)