from flask import Blueprint, request, jsonify
from database import get_db

payments_bp = Blueprint('payments', __name__, url_prefix='/api/payments')

@payments_bp.route('/', methods=['POST'])
def add_payment():
    d = request.get_json()
    db = get_db()
    cur = db.execute(
        'INSERT INTO payments (order_id,amount,payment_date,method,reference) VALUES (?,?,?,?,?)',
        (d['order_id'], d['amount'], d.get('payment_date'), d.get('method','cash'), d.get('reference',''))
    )
    db.commit()
    return jsonify({'payment_id': cur.lastrowid}), 201

@payments_bp.route('/<int:order_id>', methods=['GET'])
def get_payments(order_id):
    db = get_db()
    rows = db.execute('SELECT * FROM payments WHERE order_id=? ORDER BY payment_date DESC', (order_id,)).fetchall()
    return jsonify([dict(r) for r in rows])

@payments_bp.route('/delete/<int:pid>', methods=['DELETE'])
def delete_payment(pid):
    db = get_db()
    pay = db.execute('SELECT * FROM payments WHERE payment_id=?', (pid,)).fetchone()
    if pay:
        db.execute('UPDATE orders SET paid_amount = MAX(0, paid_amount - ?) WHERE order_id=?',
                   (pay['amount'], pay['order_id']))
        db.execute('DELETE FROM ledger_entries WHERE ref_id=? AND ref_table="payments"', (pid,))
        db.execute('DELETE FROM payments WHERE payment_id=?', (pid,))
        db.commit()
    return jsonify({'ok': True})
