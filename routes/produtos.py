from flask import Blueprint, render_template, request, redirect, url_for, flash
import sqlite3
from database import get_db

bp = Blueprint('produtos', __name__, url_prefix='/produtos')


@bp.route('/')
def list():
    db = get_db()
    filters = []
    params = []

    nome = request.args.get('nome', '').strip()
    categoria = request.args.get('categoria', '').strip()
    preco_min = request.args.get('preco_min', '').strip()
    preco_max = request.args.get('preco_max', '').strip()
    fabricado_em_mari = request.args.get('fabricado_em_mari', '')
    estoque_baixo = request.args.get('estoque_baixo', '')

    if nome:
        filters.append('nome LIKE ?')
        params.append(f'%{nome}%')
    if categoria:
        filters.append('categoria = ?')
        params.append(categoria)
    if preco_min:
        filters.append('preco >= ?')
        params.append(float(preco_min))
    if preco_max:
        filters.append('preco <= ?')
        params.append(float(preco_max))
    if fabricado_em_mari == '1':
        filters.append('fabricado_em_mari = 1')
    if estoque_baixo == '1':
        filters.append('quantidade_estoque < 5')

    where = ('WHERE ' + ' AND '.join(filters)) if filters else ''
    produtos = db.execute(f'SELECT * FROM produtos {where} ORDER BY nome', params).fetchall()
    categorias = db.execute('SELECT DISTINCT categoria FROM produtos WHERE categoria IS NOT NULL ORDER BY categoria').fetchall()

    return render_template('produtos/list.html', produtos=produtos, categorias=categorias,
                           filters={'nome': nome, 'categoria': categoria, 'preco_min': preco_min,
                                    'preco_max': preco_max, 'fabricado_em_mari': fabricado_em_mari,
                                    'estoque_baixo': estoque_baixo})


@bp.route('/novo', methods=['GET', 'POST'])
def novo():
    if request.method == 'POST':
        nome = request.form['nome'].strip()
        descricao = request.form.get('descricao', '').strip()
        preco = request.form['preco']
        quantidade_estoque = request.form.get('quantidade_estoque', 0)
        categoria = request.form.get('categoria', '').strip()
        fabricado_em_mari = 1 if request.form.get('fabricado_em_mari') else 0
        data_validade = request.form.get('data_validade', '').strip() or None

        if not nome:
            flash('Nome é obrigatório.', 'danger')
            return render_template('produtos/form.html', produto=None)
        try:
            preco = float(preco)
            if preco <= 0:
                raise ValueError
        except (ValueError, TypeError):
            flash('Preço deve ser um número positivo.', 'danger')
            return render_template('produtos/form.html', produto=None)

        db = get_db()
        db.execute(
            'INSERT INTO produtos (nome, descricao, preco, quantidade_estoque, categoria, fabricado_em_mari, data_validade) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (nome, descricao, preco, int(quantidade_estoque), categoria or None, fabricado_em_mari, data_validade)
        )
        db.commit()
        flash('Produto cadastrado com sucesso!', 'success')
        return redirect(url_for('produtos.list'))

    return render_template('produtos/form.html', produto=None)


@bp.route('/<int:id>')
def detail(id):
    db = get_db()
    produto = db.execute('SELECT * FROM produtos WHERE id = ?', (id,)).fetchone()
    if produto is None:
        flash('Produto não encontrado.', 'warning')
        return redirect(url_for('produtos.list'))
    return render_template('produtos/detail.html', produto=produto)


@bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    db = get_db()
    produto = db.execute('SELECT * FROM produtos WHERE id = ?', (id,)).fetchone()
    if produto is None:
        flash('Produto não encontrado.', 'warning')
        return redirect(url_for('produtos.list'))

    if request.method == 'POST':
        nome = request.form['nome'].strip()
        descricao = request.form.get('descricao', '').strip()
        preco = request.form['preco']
        quantidade_estoque = request.form.get('quantidade_estoque', 0)
        categoria = request.form.get('categoria', '').strip()
        fabricado_em_mari = 1 if request.form.get('fabricado_em_mari') else 0
        data_validade = request.form.get('data_validade', '').strip() or None

        if not nome:
            flash('Nome é obrigatório.', 'danger')
            return render_template('produtos/form.html', produto=produto)
        try:
            preco = float(preco)
            if preco <= 0:
                raise ValueError
        except (ValueError, TypeError):
            flash('Preço deve ser um número positivo.', 'danger')
            return render_template('produtos/form.html', produto=produto)

        db.execute(
            'UPDATE produtos SET nome=?, descricao=?, preco=?, quantidade_estoque=?, categoria=?, fabricado_em_mari=?, data_validade=? WHERE id=?',
            (nome, descricao, preco, int(quantidade_estoque), categoria or None, fabricado_em_mari, data_validade, id)
        )
        db.commit()
        flash('Produto atualizado com sucesso!', 'success')
        return redirect(url_for('produtos.detail', id=id))

    return render_template('produtos/form.html', produto=produto)


@bp.route('/<int:id>/remover', methods=['POST'])
def remover(id):
    db = get_db()
    produto = db.execute('SELECT * FROM produtos WHERE id = ?', (id,)).fetchone()
    if produto is None:
        flash('Produto não encontrado.', 'warning')
        return redirect(url_for('produtos.list'))

    try:
        db.execute('DELETE FROM produtos WHERE id = ?', (id,))
        db.commit()
        flash('Produto removido com sucesso!', 'success')
    except sqlite3.IntegrityError:
        flash('Não foi possível remover o produto. Ele pode estar vinculado a vendas.', 'danger')

    return redirect(url_for('produtos.list'))
