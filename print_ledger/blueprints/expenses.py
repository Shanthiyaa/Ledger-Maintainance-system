from flask import Blueprint, request, jsonify
from database import get_db

expenses_bp = Blueprint('expenses', __name__, url_prefix='/api/expenses')

@expenses_bp.route('/', methods=['GET'])
def list_expenses():
    db = get_db()
    month = request.args.get('month')
    category = request.args.get('category')
    q = '''SELECT e.*, v.name as vendor_name FROM expenses e
           LEFT JOIN vendors v ON e.vendor_id=v.vendor_id'''
    params = []
    conditions = []
    if month:
        conditions.append("strftime('%Y-%m', e.expense_date)=?")
        params.append(month)
    if category:
        conditions.append('e.category=?')
        params.append(category)
    if conditions:
        q += ' WHERE ' + ' AND '.join(conditions)
    q += ' ORDER BY e.expense_date DESC'
    rows = db.execute(q, params).fetchall()
    return jsonify([dict(r) for r in rows])

@expenses_bp.route('/', methods=['POST'])
def create_expense():
    d = request.get_json()
    db = get_db()
    cur = db.execute(
        'INSERT INTO expenses (vendor_id,description,amount,expense_date,category) VALUES (?,?,?,?,?)',
        (d.get('vendor_id'), d['description'], d['amount'],
         d.get('expense_date'), d.get('category','general'))
    )
    db.commit()
    return jsonify({'expense_id': cur.lastrowid}), 201

@expenses_bp.route('/<int:eid>', methods=['DELETE'])
def delete_expense(eid):
    db = get_db()
    exp = db.execute('SELECT * FROM expenses WHERE expense_id=?', (eid,)).fetchone()
    if exp:
        db.execute('DELETE FROM ledger_entries WHERE ref_id=? AND ref_table="expenses"', (eid,))
        db.execute('DELETE FROM expenses WHERE expense_id=?', (eid,))
        db.commit()
    return jsonify({'ok': True})
