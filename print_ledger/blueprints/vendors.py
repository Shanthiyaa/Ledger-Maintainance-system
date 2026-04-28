from flask import Blueprint, request, jsonify
from database import get_db

vendors_bp = Blueprint('vendors', __name__, url_prefix='/api/vendors')

@vendors_bp.route('/', methods=['GET'])
def list_vendors():
    db = get_db()
    rows = db.execute('SELECT * FROM vendors ORDER BY name').fetchall()
    return jsonify([dict(r) for r in rows])

@vendors_bp.route('/', methods=['POST'])
def create_vendor():
    d = request.get_json()
    db = get_db()
    cur = db.execute(
        'INSERT INTO vendors (name,phone,category) VALUES (?,?,?)',
        (d['name'], d.get('phone',''), d.get('category',''))
    )
    db.commit()
    return jsonify({'vendor_id': cur.lastrowid}), 201

@vendors_bp.route('/<int:vid>', methods=['PUT'])
def update_vendor(vid):
    d = request.get_json()
    db = get_db()
    db.execute('UPDATE vendors SET name=?,phone=?,category=? WHERE vendor_id=?',
               (d['name'], d.get('phone',''), d.get('category',''), vid))
    db.commit()
    return jsonify({'ok': True})

@vendors_bp.route('/<int:vid>', methods=['DELETE'])
def delete_vendor(vid):
    db = get_db()
    db.execute('DELETE FROM vendors WHERE vendor_id=?', (vid,))
    db.commit()
    return jsonify({'ok': True})
