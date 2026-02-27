from flask import Blueprint, render_template, request, redirect, url_for, flash
import sqlite3
from database import get_db

bp = Blueprint('clientes', __name__, url_prefix='/clientes')


@bp.route('/')
def list():
    db = get_db()
    nome = request.args.get('nome', '').strip()
    filters = []
    params = []
    if nome:
        filters.append('nome LIKE ?')
        params.append(f'%{nome}%')
    where = ('WHERE ' + ' AND '.join(filters)) if filters else ''
    clientes = db.execute(f'SELECT * FROM clientes {where} ORDER BY nome', params).fetchall()
    return render_template('clientes/list.html', clientes=clientes, filters={'nome': nome})


@bp.route('/novo', methods=['GET', 'POST'])
def novo():
    if request.method == 'POST':
        nome = request.form['nome'].strip()
        cpf = request.form.get('cpf', '').strip() or None
        email = request.form.get('email', '').strip() or None
        telefone = request.form.get('telefone', '').strip() or None
        torce_flamengo = 1 if request.form.get('torce_flamengo') else 0
        assiste_one_piece = 1 if request.form.get('assiste_one_piece') else 0
        e_de_sousa = 1 if request.form.get('e_de_sousa') else 0

        if not nome:
            flash('Nome é obrigatório.', 'danger')
            return render_template('clientes/form.html', cliente=None)

        db = get_db()
        try:
            db.execute(
                'INSERT INTO clientes (nome, cpf, email, telefone, torce_flamengo, assiste_one_piece, e_de_sousa) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (nome, cpf, email, telefone, torce_flamengo, assiste_one_piece, e_de_sousa)
            )
            db.commit()
            flash('Cliente cadastrado com sucesso!', 'success')
            return redirect(url_for('clientes.list'))
        except sqlite3.IntegrityError:
            flash('CPF já cadastrado.', 'danger')
            return render_template('clientes/form.html', cliente=None)

    return render_template('clientes/form.html', cliente=None)


@bp.route('/<int:id>')
def detail(id):
    db = get_db()
    cliente = db.execute('SELECT * FROM clientes WHERE id = ?', (id,)).fetchone()
    if cliente is None:
        flash('Cliente não encontrado.', 'warning')
        return redirect(url_for('clientes.list'))
    vendas = db.execute(
        '''SELECT v.*, ve.nome AS vendedor_nome FROM vendas v
           JOIN vendedores ve ON ve.id = v.vendedor_id
           WHERE v.cliente_id = ? ORDER BY v.data_venda DESC''',
        (id,)
    ).fetchall()
    return render_template('clientes/detail.html', cliente=cliente, vendas=vendas)


@bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    db = get_db()
    cliente = db.execute('SELECT * FROM clientes WHERE id = ?', (id,)).fetchone()
    if cliente is None:
        flash('Cliente não encontrado.', 'warning')
        return redirect(url_for('clientes.list'))

    if request.method == 'POST':
        nome = request.form['nome'].strip()
        cpf = request.form.get('cpf', '').strip() or None
        email = request.form.get('email', '').strip() or None
        telefone = request.form.get('telefone', '').strip() or None
        torce_flamengo = 1 if request.form.get('torce_flamengo') else 0
        assiste_one_piece = 1 if request.form.get('assiste_one_piece') else 0
        e_de_sousa = 1 if request.form.get('e_de_sousa') else 0

        if not nome:
            flash('Nome é obrigatório.', 'danger')
            return render_template('clientes/form.html', cliente=cliente)

        try:
            db.execute(
                'UPDATE clientes SET nome=?, cpf=?, email=?, telefone=?, torce_flamengo=?, assiste_one_piece=?, e_de_sousa=? WHERE id=?',
                (nome, cpf, email, telefone, torce_flamengo, assiste_one_piece, e_de_sousa, id)
            )
            db.commit()
            flash('Cliente atualizado com sucesso!', 'success')
            return redirect(url_for('clientes.detail', id=id))
        except sqlite3.IntegrityError:
            flash('CPF já cadastrado para outro cliente.', 'danger')
            return render_template('clientes/form.html', cliente=cliente)

    return render_template('clientes/form.html', cliente=cliente)


@bp.route('/<int:id>/remover', methods=['POST'])
def remover(id):
    db = get_db()
    cliente = db.execute('SELECT * FROM clientes WHERE id = ?', (id,)).fetchone()
    if cliente is None:
        flash('Cliente não encontrado.', 'warning')
        return redirect(url_for('clientes.list'))

    try:
        db.execute('DELETE FROM clientes WHERE id = ?', (id,))
        db.commit()
        flash('Cliente removido com sucesso!', 'success')
    except sqlite3.IntegrityError:
        flash('Não foi possível remover o cliente. Ele pode estar vinculado a vendas.', 'danger')

    return redirect(url_for('clientes.list'))
