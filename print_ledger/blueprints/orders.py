from flask import Blueprint, request, jsonify
from database import get_db

orders_bp = Blueprint('orders', __name__, url_prefix='/api/orders')

@orders_bp.route('/', methods=['GET'])
def list_orders():
    db = get_db()
    status = request.args.get('status')
    cid = request.args.get('customer_id')
    q = '''SELECT o.*, c.name as customer_name FROM orders o
           JOIN customers c ON o.customer_id=c.customer_id'''
    params = []
    conditions = []
    if status:
        conditions.append('o.status=?')
        params.append(status)
    if cid:
        conditions.append('o.customer_id=?')
        params.append(cid)
    if conditions:
        q += ' WHERE ' + ' AND '.join(conditions)
    q += ' ORDER BY o.order_date DESC'
    rows = db.execute(q, params).fetchall()
    return jsonify([dict(r) for r in rows])

@orders_bp.route('/<int:oid>', methods=['GET'])
def get_order(oid):
    db = get_db()
    order = db.execute(
        'SELECT o.*, c.name as customer_name FROM orders o JOIN customers c ON o.customer_id=c.customer_id WHERE o.order_id=?',
        (oid,)
    ).fetchone()
    if not order:
        return jsonify({'error': 'Not found'}), 404
    items = db.execute('SELECT * FROM order_items WHERE order_id=?', (oid,)).fetchall()
    payments = db.execute('SELECT * FROM payments WHERE order_id=? ORDER BY payment_date DESC', (oid,)).fetchall()
    return jsonify({
        'order': dict(order),
        'items': [dict(i) for i in items],
        'payments': [dict(p) for p in payments]
    })

@orders_bp.route('/', methods=['POST'])
def create_order():
    d = request.get_json()
    db = get_db()
    items = d.get('items', [])
    total = sum(i['quantity'] * i['unit_price'] for i in items)
    cur = db.execute(
        'INSERT INTO orders (customer_id,order_date,due_date,status,total_amount,notes) VALUES (?,?,?,?,?,?)',
        (d['customer_id'], d.get('order_date'), d.get('due_date'),
         d.get('status','pending'), total, d.get('notes',''))
    )
    oid = cur.lastrowid
    for item in items:
        sub = item['quantity'] * item['unit_price']
        db.execute(
            'INSERT INTO order_items (order_id,description,quantity,unit_price,subtotal) VALUES (?,?,?,?,?)',
            (oid, item['description'], item['quantity'], item['unit_price'], sub)
        )
    db.commit()
    return jsonify({'order_id': oid}), 201

@orders_bp.route('/<int:oid>', methods=['PUT'])
def update_order(oid):
    d = request.get_json()
    db = get_db()
    db.execute(
        'UPDATE orders SET status=?,due_date=?,notes=? WHERE order_id=?',
        (d.get('status'), d.get('due_date'), d.get('notes',''), oid)
    )
    db.commit()
    return jsonify({'ok': True})

@orders_bp.route('/<int:oid>/items', methods=['POST'])
def add_item(oid):
    d = request.get_json()
    db = get_db()
    sub = d['quantity'] * d['unit_price']
    db.execute(
        'INSERT INTO order_items (order_id,description,quantity,unit_price,subtotal) VALUES (?,?,?,?,?)',
        (oid, d['description'], d['quantity'], d['unit_price'], sub)
    )
    db.execute('UPDATE orders SET total_amount = (SELECT SUM(subtotal) FROM order_items WHERE order_id=?) WHERE order_id=?', (oid, oid))
    db.commit()
    return jsonify({'ok': True}), 201

@orders_bp.route('/<int:oid>', methods=['DELETE'])
def delete_order(oid):
    db = get_db()
    db.execute('DELETE FROM order_items WHERE order_id=?', (oid,))
    db.execute('DELETE FROM orders WHERE order_id=?', (oid,))
    db.commit()
    return jsonify({'ok': True})
