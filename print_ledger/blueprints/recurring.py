from flask import Blueprint, request, jsonify
from database import get_db

recurring_bp = Blueprint('recurring', __name__, url_prefix='/api/recurring')

@recurring_bp.route('/types', methods=['GET'])
def list_types():
    db = get_db()
    rows = db.execute('SELECT * FROM recurring_expense_types ORDER BY name').fetchall()
    return jsonify([dict(r) for r in rows])

@recurring_bp.route('/types', methods=['POST'])
def create_type():
    d = request.get_json()
    db = get_db()
    cur = db.execute(
        'INSERT INTO recurring_expense_types (name,default_amount,frequency) VALUES (?,?,?)',
        (d['name'], d['default_amount'], d.get('frequency','monthly'))
    )
    db.commit()
    return jsonify({'type_id': cur.lastrowid}), 201

@recurring_bp.route('/types/<int:tid>', methods=['DELETE'])
def delete_type(tid):
    db = get_db()
    db.execute('DELETE FROM recurring_expense_types WHERE type_id=?', (tid,))
    db.commit()
    return jsonify({'ok': True})

@recurring_bp.route('/log', methods=['POST'])
def log_expense():
    d = request.get_json()
    db = get_db()
    cur = db.execute(
        'INSERT INTO recurring_expense_logs (type_id,amount,period_date,notes) VALUES (?,?,?,?)',
        (d['type_id'], d['amount'], d['period_date'], d.get('notes',''))
    )
    db.commit()
    return jsonify({'log_id': cur.lastrowid}), 201

@recurring_bp.route('/logs', methods=['GET'])
def list_logs():
    db = get_db()
    rows = db.execute('''
        SELECT l.*, t.name as type_name FROM recurring_expense_logs l
        JOIN recurring_expense_types t ON l.type_id=t.type_id
        ORDER BY l.period_date DESC
    ''').fetchall()
    return jsonify([dict(r) for r in rows])

@recurring_bp.route('/logs/<int:lid>', methods=['DELETE'])
def delete_log(lid):
    db = get_db()
    db.execute('DELETE FROM ledger_entries WHERE ref_id=? AND ref_table="recurring_expense_logs"', (lid,))
    db.execute('DELETE FROM recurring_expense_logs WHERE log_id=?', (lid,))
    db.commit()
    return jsonify({'ok': True})
