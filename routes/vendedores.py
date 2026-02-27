from flask import Blueprint, render_template, request, redirect, url_for, flash
import sqlite3
from werkzeug.security import generate_password_hash
from database import get_db

bp = Blueprint('vendedores', __name__, url_prefix='/vendedores')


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
    vendedores = db.execute(f'SELECT * FROM vendedores {where} ORDER BY nome', params).fetchall()
    return render_template('vendedores/list.html', vendedores=vendedores, filters={'nome': nome})


@bp.route('/novo', methods=['GET', 'POST'])
def novo():
    if request.method == 'POST':
        nome = request.form['nome'].strip()
        cpf = request.form.get('cpf', '').strip() or None
        email = request.form.get('email', '').strip() or None
        telefone = request.form.get('telefone', '').strip() or None
        senha = request.form.get('senha', '').strip()

        if not nome:
            flash('Nome é obrigatório.', 'danger')
            return render_template('vendedores/form.html', vendedor=None)
        if not senha:
            flash('Senha é obrigatória.', 'danger')
            return render_template('vendedores/form.html', vendedor=None)

        db = get_db()
        try:
            db.execute(
                'INSERT INTO vendedores (nome, cpf, email, telefone, senha) VALUES (?, ?, ?, ?, ?)',
                (nome, cpf, email, telefone, generate_password_hash(senha))
            )
            db.commit()
            flash('Vendedor cadastrado com sucesso!', 'success')
            return redirect(url_for('vendedores.list'))
        except sqlite3.IntegrityError:
            flash('CPF já cadastrado.', 'danger')
            return render_template('vendedores/form.html', vendedor=None)

    return render_template('vendedores/form.html', vendedor=None)


@bp.route('/<int:id>')
def detail(id):
    db = get_db()
    vendedor = db.execute('SELECT * FROM vendedores WHERE id = ?', (id,)).fetchone()
    if vendedor is None:
        flash('Vendedor não encontrado.', 'warning')
        return redirect(url_for('vendedores.list'))
    vendas = db.execute(
        '''SELECT v.*, c.nome AS cliente_nome FROM vendas v
           JOIN clientes c ON c.id = v.cliente_id
           WHERE v.vendedor_id = ? ORDER BY v.data_venda DESC''',
        (id,)
    ).fetchall()
    return render_template('vendedores/detail.html', vendedor=vendedor, vendas=vendas)


@bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    db = get_db()
    vendedor = db.execute('SELECT * FROM vendedores WHERE id = ?', (id,)).fetchone()
    if vendedor is None:
        flash('Vendedor não encontrado.', 'warning')
        return redirect(url_for('vendedores.list'))

    if request.method == 'POST':
        nome = request.form['nome'].strip()
        cpf = request.form.get('cpf', '').strip() or None
        email = request.form.get('email', '').strip() or None
        telefone = request.form.get('telefone', '').strip() or None
        senha = request.form.get('senha', '').strip()

        if not nome:
            flash('Nome é obrigatório.', 'danger')
            return render_template('vendedores/form.html', vendedor=vendedor)

        try:
            if senha:
                db.execute(
                    'UPDATE vendedores SET nome=?, cpf=?, email=?, telefone=?, senha=? WHERE id=?',
                    (nome, cpf, email, telefone, generate_password_hash(senha), id)
                )
            else:
                db.execute(
                    'UPDATE vendedores SET nome=?, cpf=?, email=?, telefone=? WHERE id=?',
                    (nome, cpf, email, telefone, id)
                )
            db.commit()
            flash('Vendedor atualizado com sucesso!', 'success')
            return redirect(url_for('vendedores.detail', id=id))
        except sqlite3.IntegrityError:
            flash('CPF já cadastrado para outro vendedor.', 'danger')
            return render_template('vendedores/form.html', vendedor=vendedor)

    return render_template('vendedores/form.html', vendedor=vendedor)


@bp.route('/<int:id>/remover', methods=['POST'])
def remover(id):
    db = get_db()
    vendedor = db.execute('SELECT * FROM vendedores WHERE id = ?', (id,)).fetchone()
    if vendedor is None:
        flash('Vendedor não encontrado.', 'warning')
        return redirect(url_for('vendedores.list'))

    try:
        db.execute('DELETE FROM vendedores WHERE id = ?', (id,))
        db.commit()
        flash('Vendedor removido com sucesso!', 'success')
    except sqlite3.IntegrityError:
        flash('Não foi possível remover o vendedor. Ele pode estar vinculado a vendas.', 'danger')

    return redirect(url_for('vendedores.list'))
