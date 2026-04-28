from flask import Flask, render_template
from flask import session, redirect, url_for, request as req  # ← EDIT 1: add this line
from config import Config
from database import init_app
from blueprints.auth import auth_bp        # ← EDIT 2: add this line
from blueprints.customers import customers_bp
from blueprints.orders     import orders_bp
from blueprints.payments   import payments_bp
from blueprints.vendors    import vendors_bp
from blueprints.expenses   import expenses_bp
from blueprints.recurring  import recurring_bp
from blueprints.ledger     import ledger_bp
from blueprints.reports    import reports_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    init_app(app)

    for bp in [auth_bp, customers_bp, orders_bp, payments_bp,  # ← EDIT 3: add auth_bp here
               vendors_bp, expenses_bp, recurring_bp,
               ledger_bp, reports_bp]:
        app.register_blueprint(bp)

    # ← EDIT 4: paste this block here, after the blueprint loop
    @app.before_request
    def require_login():
        open_routes = {'auth.login', 'auth.register', 'static'}
        if req.endpoint not in open_routes and 'user_id' not in session:
            return redirect(url_for('auth.login'))

    @app.route('/')
    def index():
        return render_template('dashboard.html')

    @app.route('/<page>')
    def page(page):
        templates = ['customers','orders','vendors','expenses','recurring','ledger','reports']
        if page in templates:
            return render_template(f'{page}.html')
        return render_template('dashboard.html')

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        from database import init_db
        import os
        if not os.path.exists(app.config['DATABASE']):
            init_db()
    app.run(debug=True)