from flask import Blueprint, request, jsonify
from database import get_db

reports_bp = Blueprint('reports', __name__, url_prefix='/api/reports')

@reports_bp.route('/monthly', methods=['GET'])
def monthly():
    db = get_db()
    year = request.args.get('year')
    month = request.args.get('month')
    period = f"{year}-{month.zfill(2)}" if year and month else None
    q = '''
        SELECT strftime('%Y-%m', entry_date) as month,
               SUM(CASE WHEN debit_credit='credit' THEN amount ELSE 0 END) as income,
               SUM(CASE WHEN debit_credit='debit'  THEN amount ELSE 0 END) as expenses
        FROM ledger_entries
    '''
    params = []
    if period:
        q += " WHERE strftime('%Y-%m', entry_date)=?"
        params.append(period)
    q += " GROUP BY strftime('%Y-%m', entry_date) ORDER BY month DESC"
    rows = db.execute(q, params).fetchall()
    result = []
    for r in rows:
        inc = r['income'] or 0
        exp = r['expenses'] or 0
        result.append({'month': r['month'], 'income': round(inc,2),
                       'expenses': round(exp,2), 'profit': round(inc-exp,2)})
    return jsonify(result)

@reports_bp.route('/profit-loss', methods=['GET'])
def profit_loss():
    db = get_db()
    year = request.args.get('year')
    q = '''
        SELECT strftime('%Y-%m', entry_date) as month,
               SUM(CASE WHEN debit_credit='credit' THEN amount ELSE 0 END) as income,
               SUM(CASE WHEN debit_credit='debit'  THEN amount ELSE 0 END) as expenses
        FROM ledger_entries
    '''
    params = []
    if year:
        q += " WHERE strftime('%Y', entry_date)=?"
        params.append(year)
    q += " GROUP BY strftime('%Y-%m', entry_date) ORDER BY month"
    rows = db.execute(q, params).fetchall()
    result = []
    for r in rows:
        inc = r['income'] or 0
        exp = r['expenses'] or 0
        result.append({'month': r['month'], 'income': round(inc,2),
                       'expenses': round(exp,2), 'profit': round(inc-exp,2)})
    return jsonify(result)

@reports_bp.route('/customer-dues', methods=['GET'])
def customer_dues():
    db = get_db()
    rows = db.execute('''
        SELECT c.customer_id, c.name, c.phone,
               COUNT(o.order_id) as total_orders,
               COALESCE(SUM(o.total_amount),0) as total_billed,
               COALESCE(SUM(o.paid_amount),0) as total_paid,
               COALESCE(SUM(o.total_amount - o.paid_amount),0) as balance_due
        FROM customers c
        JOIN orders o ON c.customer_id=o.customer_id
        WHERE o.status != 'cancelled'
        GROUP BY c.customer_id
        HAVING balance_due > 0
        ORDER BY balance_due DESC
    ''').fetchall()
    return jsonify([dict(r) for r in rows])

@reports_bp.route('/expense-breakdown', methods=['GET'])
def expense_breakdown():
    db = get_db()
    month = request.args.get('month')
    q = "SELECT category, SUM(amount) as total FROM expenses"
    params = []
    if month:
        q += " WHERE strftime('%Y-%m', expense_date)=?"
        params.append(month)
    q += " GROUP BY category ORDER BY total DESC"
    rows = db.execute(q, params).fetchall()
    return jsonify([dict(r) for r in rows])

@reports_bp.route('/dashboard', methods=['GET'])
def dashboard():
    db = get_db()
    import datetime
    today = datetime.date.today()
    cur_month = today.strftime('%Y-%m')

    summary = db.execute('''
        SELECT
          COALESCE(SUM(CASE WHEN debit_credit='credit' THEN amount ELSE 0 END),0) as total_income,
          COALESCE(SUM(CASE WHEN debit_credit='debit'  THEN amount ELSE 0 END),0) as total_expenses
        FROM ledger_entries
        WHERE strftime('%Y-%m', entry_date)=?
    ''', (cur_month,)).fetchone()

    dues = db.execute('''
        SELECT COALESCE(SUM(total_amount - paid_amount),0) as total_dues
        FROM orders WHERE status != 'cancelled'
    ''').fetchone()

    pending_orders = db.execute(
        "SELECT COUNT(*) as cnt FROM orders WHERE status IN ('pending','in_progress')"
    ).fetchone()

    recent = db.execute('''
        SELECT * FROM ledger_entries
        ORDER BY entry_date DESC, entry_id DESC LIMIT 10
    ''').fetchall()

    inc = summary['total_income'] or 0
    exp = summary['total_expenses'] or 0
    return jsonify({
        'month': cur_month,
        'monthly_income': round(inc, 2),
        'monthly_expenses': round(exp, 2),
        'monthly_profit': round(inc - exp, 2),
        'total_dues': round(dues['total_dues'], 2),
        'pending_orders': pending_orders['cnt'],
        'recent_transactions': [dict(r) for r in recent]
    })
