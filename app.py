import os
from flask import Flask, render_template
from database import get_db, close_db, init_db


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'farmacia-secret-key-2024')
    app.config['DATABASE'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'farmacia.db')

    os.makedirs(app.instance_path, exist_ok=True)

    app.teardown_appcontext(close_db)

    from routes.produtos import bp as produtos_bp
    from routes.clientes import bp as clientes_bp
    from routes.vendedores import bp as vendedores_bp
    from routes.vendas import bp as vendas_bp
    from routes.relatorios import bp as relatorios_bp

    app.register_blueprint(produtos_bp)
    app.register_blueprint(clientes_bp)
    app.register_blueprint(vendedores_bp)
    app.register_blueprint(vendas_bp)
    app.register_blueprint(relatorios_bp)

    @app.route('/')
    def index():
        db = get_db()
        counts = {
            'produtos': db.execute('SELECT COUNT(*) FROM produtos').fetchone()[0],
            'clientes': db.execute('SELECT COUNT(*) FROM clientes').fetchone()[0],
            'vendedores': db.execute('SELECT COUNT(*) FROM vendedores').fetchone()[0],
            'vendas': db.execute('SELECT COUNT(*) FROM vendas').fetchone()[0],
        }
        return render_template('index.html', counts=counts)

    with app.app_context():
        db_path = app.config['DATABASE']
        if not os.path.exists(db_path):
            init_db()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=os.environ.get('FLASK_DEBUG', '0') == '1')
