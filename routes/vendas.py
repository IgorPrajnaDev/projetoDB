from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_db

bp = Blueprint('vendas', __name__, url_prefix='/vendas')


@bp.route('/')
def list():
    db = get_db()
    vendas = db.execute(
        '''SELECT v.*, c.nome AS cliente_nome, ve.nome AS vendedor_nome
           FROM vendas v
           JOIN clientes c ON c.id = v.cliente_id
           JOIN vendedores ve ON ve.id = v.vendedor_id
           ORDER BY v.data_venda DESC'''
    ).fetchall()
    return render_template('vendas/list.html', vendas=vendas)


@bp.route('/nova', methods=['GET', 'POST'])
def nova():
    db = get_db()

    if request.method == 'POST':
        cliente_id = request.form.get('cliente_id')
        vendedor_id = request.form.get('vendedor_id')
        forma_pagamento = request.form.get('forma_pagamento')
        produto_ids = request.form.getlist('produto_ids[]')
        quantidades = request.form.getlist('quantidades[]')

        if not cliente_id or not vendedor_id or not forma_pagamento:
            flash('Cliente, vendedor e forma de pagamento são obrigatórios.', 'danger')
            return redirect(url_for('vendas.nova'))

        if not produto_ids:
            flash('Adicione pelo menos um produto à venda.', 'danger')
            return redirect(url_for('vendas.nova'))

        # Busca dados do cliente para verificar desconto
        cliente = db.execute('SELECT * FROM clientes WHERE id = ?', (cliente_id,)).fetchone()
        if cliente is None:
            flash('Cliente não encontrado.', 'danger')
            return redirect(url_for('vendas.nova'))

        tem_desconto = bool(cliente['torce_flamengo'] or cliente['assiste_one_piece'] or cliente['e_de_sousa'])
        desconto_pct = 0.10 if tem_desconto else 0.0

        itens = []
        subtotal = 0.0

        for pid, qty_str in zip(produto_ids, quantidades):
            produto = db.execute('SELECT * FROM produtos WHERE id = ?', (pid,)).fetchone()
            try:
                qty = int(qty_str)
                if qty <= 0:
                    raise ValueError
            except (ValueError, TypeError):
                nome_p = produto['nome'] if produto else f'ID {pid}'
                flash(f'Quantidade inválida para o produto "{nome_p}". Informe um número inteiro positivo.', 'danger')
                return redirect(url_for('vendas.nova'))
            if produto is None:
                flash(f'Produto ID {pid} não encontrado.', 'danger')
                return redirect(url_for('vendas.nova'))
            if produto['quantidade_estoque'] < qty:
                flash(f'Estoque insuficiente para "{produto["nome"]}". Disponível: {produto["quantidade_estoque"]}.', 'danger')
                return redirect(url_for('vendas.nova'))

            itens.append({'produto_id': int(pid), 'quantidade': qty, 'preco_unitario': produto['preco']})
            subtotal += produto['preco'] * qty

        desconto_valor = round(subtotal * desconto_pct, 2)
        total = round(subtotal - desconto_valor, 2)

        # Inserir venda
        cur = db.execute(
            'INSERT INTO vendas (cliente_id, vendedor_id, forma_pagamento, desconto, total) VALUES (?, ?, ?, ?, ?)',
            (cliente_id, vendedor_id, forma_pagamento, desconto_valor, total)
        )
        venda_id = cur.lastrowid

        # Inserir itens (trigger cuida do estoque)
        for item in itens:
            db.execute(
                'INSERT INTO itens_venda (venda_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)',
                (venda_id, item['produto_id'], item['quantidade'], item['preco_unitario'])
            )

        db.commit()
        flash('Venda registrada com sucesso!', 'success')
        return redirect(url_for('vendas.detail', id=venda_id))

    clientes = db.execute('SELECT * FROM clientes ORDER BY nome').fetchall()
    vendedores = db.execute('SELECT * FROM vendedores ORDER BY nome').fetchall()
    produtos = db.execute('SELECT * FROM produtos WHERE quantidade_estoque > 0 ORDER BY nome').fetchall()
    return render_template('vendas/nova.html', clientes=clientes, vendedores=vendedores, produtos=produtos)


@bp.route('/<int:id>')
def detail(id):
    db = get_db()
    venda = db.execute(
        '''SELECT v.*, c.nome AS cliente_nome, ve.nome AS vendedor_nome,
                  c.torce_flamengo, c.assiste_one_piece, c.e_de_sousa
           FROM vendas v
           JOIN clientes c ON c.id = v.cliente_id
           JOIN vendedores ve ON ve.id = v.vendedor_id
           WHERE v.id = ?''',
        (id,)
    ).fetchone()
    if venda is None:
        flash('Venda não encontrada.', 'warning')
        return redirect(url_for('vendas.list'))

    itens = db.execute(
        '''SELECT iv.*, p.nome AS produto_nome
           FROM itens_venda iv
           JOIN produtos p ON p.id = iv.produto_id
           WHERE iv.venda_id = ?''',
        (id,)
    ).fetchall()
    return render_template('vendas/detail.html', venda=venda, itens=itens)


@bp.route('/<int:id>/cancelar', methods=['POST'])
def cancelar(id):
    db = get_db()
    venda = db.execute('SELECT * FROM vendas WHERE id = ?', (id,)).fetchone()
    if venda is None:
        flash('Venda não encontrada.', 'warning')
        return redirect(url_for('vendas.list'))

    if venda['status_pagamento'] == 'cancelada':
        flash('Esta venda já foi cancelada.', 'warning')
        return redirect(url_for('vendas.detail', id=id))

    # Restaurar estoque manualmente
    itens = db.execute('SELECT * FROM itens_venda WHERE venda_id = ?', (id,)).fetchall()
    for item in itens:
        db.execute(
            'UPDATE produtos SET quantidade_estoque = quantidade_estoque + ? WHERE id = ?',
            (item['quantidade'], item['produto_id'])
        )

    db.execute("UPDATE vendas SET status_pagamento = 'cancelada' WHERE id = ?", (id,))
    db.commit()
    flash('Venda cancelada e estoque restaurado com sucesso!', 'success')
    return redirect(url_for('vendas.detail', id=id))
