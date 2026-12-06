EXPENSE TRACKER - COMPLETE PROJECT

Files:
- app.py
- templates/index.html
- templates/edit.html
- static/style.css
- static/script.js

HOW TO USE:
1. Keep your existing venv folder.
2. Back up your existing database.db before replacing project files.
3. Copy these files into your expense_tracker folder, keeping the templates and static folders.
4. Open VS Code terminal in the expense_tracker folder.
5. Activate the environment:
   venv\Scripts\activate
6. Install Flask if needed:
   python -m pip install flask
7. Run:
   python -u .\app.py
8. Open:
   http://127.0.0.1:5000

FEATURES:
- Add income and expenses
- Persistent SQLite database
- Dynamic income, expense and balance totals
- Edit and delete transactions
- Search transactions
- Filter by type and category
- Expense category breakdown
- Responsive layout for mobile and desktop

The app upgrades an older expenses table by adding the type column if needed.
Do not delete database.db if you want to keep your saved transactions.


UPDATED FORM:
- The separate Transaction Name and Category inputs are combined into one editable Description field.
- Pick a suggested category (Food, Travel, etc.) or type a detail such as "Food (Lunch)".
- The app stores the full description and keeps the main category (Food) for the spending breakdown.
- Existing database records are not deleted. Keep your database.db file.
