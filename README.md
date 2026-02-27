# Sistema de Gestão para Farmácia

Sistema web completo para gerenciamento de farmácia, desenvolvido com Python Flask e SQLite. Permite o cadastro e gestão de produtos, clientes, vendedores e vendas, com relatórios integrados.

## Funcionalidades

- **Produtos**: CRUD completo com filtros por nome, categoria, faixa de preço, fabricado em Marí e estoque baixo
- **Clientes**: Cadastro com flags especiais (torce pro Flamengo, assiste One Piece, é de Sousa) que geram 10% de desconto automático nas vendas
- **Vendedores**: Cadastro e gerenciamento de funcionários
- **Vendas**: Registro de vendas com múltiplos itens, controle de estoque automático via trigger, cancelamento com restauração de estoque
- **Relatórios**: Vendas mensais por vendedor, situação do estoque e ranking de clientes
- **Dashboard**: Painel inicial com contadores e ações rápidas

## Tecnologias Utilizadas

- **Backend**: Python 3 + Flask 3.0
- **Banco de Dados**: SQLite (com triggers e views)
- **Frontend**: Bootstrap 5 (CDN) + Bootstrap Icons
- **Padrão**: PRG (Post/Redirect/Get) para formulários

## Instalação e Execução

```bash
# Clone o repositório
git clone <url-do-repo>
cd projetoDB

# Crie um ambiente virtual (recomendado)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Instale as dependências
pip install -r requirements.txt

# Execute a aplicação
python app.py
```

Acesse em: [http://localhost:5000](http://localhost:5000)

> O banco de dados (`farmacia.db`) é criado automaticamente na primeira execução com dados de exemplo.

## Estrutura do Projeto

```
projetoDB/
├── app.py                  # Fábrica da aplicação Flask
├── database.py             # Gerenciamento da conexão SQLite
├── schema.sql              # Schema do banco com dados de exemplo
├── requirements.txt        # Dependências Python
├── uml_diagram.md          # Diagrama UML em PlantUML
├── routes/
│   ├── produtos.py         # Blueprint de produtos
│   ├── clientes.py         # Blueprint de clientes
│   ├── vendedores.py       # Blueprint de vendedores
│   ├── vendas.py           # Blueprint de vendas
│   └── relatorios.py       # Blueprint de relatórios
└── templates/
    ├── base.html           # Template base com navbar
    ├── index.html          # Dashboard principal
    ├── produtos/           # Templates de produtos
    ├── clientes/           # Templates de clientes
    ├── vendedores/         # Templates de vendedores
    ├── vendas/             # Templates de vendas
    └── relatorios/         # Templates de relatórios
```

## Schema do Banco de Dados

| Tabela | Descrição |
|---|---|
| `produtos` | Catálogo de produtos com preço, estoque, categoria e validade |
| `clientes` | Clientes com flags para desconto especial |
| `vendedores` | Funcionários da farmácia |
| `vendas` | Registro de vendas com forma de pagamento e total |
| `itens_venda` | Itens individuais de cada venda |

**Views**: `v_relatorio_vendas_mensais`, `v_produtos_estoque_baixo`

**Trigger**: `trg_atualiza_estoque` — atualiza automaticamente o estoque ao registrar um item de venda

## Diagrama UML

Consulte o arquivo [`uml_diagram.md`](uml_diagram.md) para o diagrama de classes em notação PlantUML.

## Regras de Negócio

- Clientes com `torce_flamengo`, `assiste_one_piece` ou `e_de_sousa` recebem **10% de desconto** automático
- Produtos com estoque < 5 são destacados em vermelho na interface
- Formas de pagamento aceitas: `dinheiro`, `cartao`, `boleto`, `pix`, `berries`
- Cancelamento de venda restaura o estoque automaticamente

## Licença

MIT License — livre para uso, modificação e distribuição.