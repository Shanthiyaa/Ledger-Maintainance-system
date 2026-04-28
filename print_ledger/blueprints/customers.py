from flask import Blueprint, request, jsonify
from database import get_db

customers_bp = Blueprint('customers', __name__, url_prefix='/api/customers')

@customers_bp.route('/', methods=['GET'])
def list_customers():
    db = get_db()
    rows = db.execute('''
        SELECT c.*, 
               COUNT(o.order_id) as total_orders,
               COALESCE(SUM(o.total_amount),0) as total_billed,
               COALESCE(SUM(o.paid_amount),0) as total_paid,
               COALESCE(SUM(o.total_amount - o.paid_amount),0) as balance_due
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id AND o.status != 'cancelled'
        GROUP BY c.customer_id
        ORDER BY c.name
    ''').fetchall()
    return jsonify([dict(r) for r in rows])

@customers_bp.route('/<int:cid>', methods=['GET'])
def get_customer(cid):
    db = get_db()
    customer = db.execute('SELECT * FROM customers WHERE customer_id=?', (cid,)).fetchone()
    if not customer:
        return jsonify({'error': 'Not found'}), 404
    orders = db.execute('''
        SELECT * FROM orders WHERE customer_id=? ORDER BY order_date DESC
    ''', (cid,)).fetchall()
    return jsonify({'customer': dict(customer), 'orders': [dict(o) for o in orders]})

@customers_bp.route('/', methods=['POST'])
def create_customer():
    d = request.get_json()
    db = get_db()
    cur = db.execute(
        'INSERT INTO customers (name,phone,email,address) VALUES (?,?,?,?)',
        (d['name'], d.get('phone',''), d.get('email',''), d.get('address',''))
    )
    db.commit()
    return jsonify({'customer_id': cur.lastrowid}), 201

@customers_bp.route('/<int:cid>', methods=['PUT'])
def update_customer(cid):
    d = request.get_json()
    db = get_db()
    db.execute(
        'UPDATE customers SET name=?,phone=?,email=?,address=? WHERE customer_id=?',
        (d['name'], d.get('phone',''), d.get('email',''), d.get('address',''), cid)
    )
    db.commit()
    return jsonify({'ok': True})

@customers_bp.route('/<int:cid>', methods=['DELETE'])
def delete_customer(cid):
    db = get_db()
    db.execute('DELETE FROM customers WHERE customer_id=?', (cid,))
    db.commit()
    return jsonify({'ok': True})
