from flask import Blueprint, render_template
from database import get_db

bp = Blueprint('relatorios', __name__, url_prefix='/relatorios')


@bp.route('/')
def index():
    db = get_db()
    total_vendas = db.execute("SELECT COUNT(*) FROM vendas WHERE status_pagamento != 'cancelada'").fetchone()[0]
    faturamento = db.execute("SELECT COALESCE(SUM(total), 0) FROM vendas WHERE status_pagamento != 'cancelada'").fetchone()[0]
    total_produtos = db.execute('SELECT COUNT(*) FROM produtos').fetchone()[0]
    estoque_baixo = db.execute('SELECT COUNT(*) FROM v_produtos_estoque_baixo').fetchone()[0]
    total_clientes = db.execute('SELECT COUNT(*) FROM clientes').fetchone()[0]
    return render_template('relatorios/index.html',
                           total_vendas=total_vendas,
                           faturamento=faturamento,
                           total_produtos=total_produtos,
                           estoque_baixo=estoque_baixo,
                           total_clientes=total_clientes)


@bp.route('/vendas-mensais')
def vendas_mensais():
    db = get_db()
    dados = db.execute('SELECT * FROM v_relatorio_vendas_mensais ORDER BY mes DESC, total_faturado DESC').fetchall()
    return render_template('relatorios/vendas_mensais.html', dados=dados)


@bp.route('/estoque')
def estoque():
    db = get_db()
    produtos = db.execute('SELECT * FROM produtos ORDER BY quantidade_estoque ASC').fetchall()
    valor_total = db.execute('SELECT COALESCE(SUM(preco * quantidade_estoque), 0) FROM produtos').fetchone()[0]
    itens_estoque_baixo = db.execute('SELECT COUNT(*) FROM v_produtos_estoque_baixo').fetchone()[0]
    return render_template('relatorios/estoque.html', produtos=produtos,
                           valor_total=valor_total, itens_estoque_baixo=itens_estoque_baixo)


@bp.route('/clientes')
def clientes():
    db = get_db()
    dados = db.execute(
        '''SELECT c.*,
                  COUNT(v.id) AS total_compras,
                  COALESCE(SUM(CASE WHEN v.status_pagamento != 'cancelada' THEN v.total ELSE 0 END), 0) AS total_gasto
           FROM clientes c
           LEFT JOIN vendas v ON v.cliente_id = c.id
           GROUP BY c.id
           ORDER BY total_gasto DESC'''
    ).fetchall()
    return render_template('relatorios/clientes.html', dados=dados)
