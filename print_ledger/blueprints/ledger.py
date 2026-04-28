from flask import Blueprint, request, jsonify
from database import get_db

ledger_bp = Blueprint('ledger', __name__, url_prefix='/api/ledger')

@ledger_bp.route('/', methods=['GET'])
def list_ledger():
    db = get_db()
    month = request.args.get('month')
    q = 'SELECT * FROM ledger_entries'
    params = []
    if month:
        q += " WHERE strftime('%Y-%m', entry_date)=?"
        params.append(month)
    q += ' ORDER BY entry_date DESC, entry_id DESC'
    rows = db.execute(q, params).fetchall()
    entries = [dict(r) for r in rows]
    # compute running balance
    all_rows = db.execute(
        'SELECT debit_credit, amount FROM ledger_entries ORDER BY entry_date, entry_id'
    ).fetchall()
    balance = 0
    for r in all_rows:
        if r['debit_credit'] == 'credit':
            balance += r['amount']
        else:
            balance -= r['amount']
    return jsonify({'entries': entries, 'balance': round(balance, 2)})

@ledger_bp.route('/summary', methods=['GET'])
def summary():
    db = get_db()
    row = db.execute('''
        SELECT
            COALESCE(SUM(CASE WHEN debit_credit='credit' THEN amount ELSE 0 END),0) as total_income,
            COALESCE(SUM(CASE WHEN debit_credit='debit'  THEN amount ELSE 0 END),0) as total_expenses
        FROM ledger_entries
    ''').fetchone()
    income = row['total_income']
    expenses = row['total_expenses']
    return jsonify({
        'total_income': round(income, 2),
        'total_expenses': round(expenses, 2),
        'net_profit': round(income - expenses, 2)
    })
