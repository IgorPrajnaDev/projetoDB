# UML Class Diagram — Sistema de Gestão para Farmácia

```plantuml
@startuml FarmaciaDB

skinparam classAttributeIconSize 0
skinparam class {
    BackgroundColor White
    BorderColor Black
}

class Produto {
    +id: INTEGER <<PK>>
    +nome: TEXT
    +descricao: TEXT
    +preco: REAL
    +quantidade_estoque: INTEGER
    +categoria: TEXT
    +fabricado_em_mari: BOOLEAN
    +data_validade: TEXT
    +created_at: TEXT
}

class Cliente {
    +id: INTEGER <<PK>>
    +nome: TEXT
    +cpf: TEXT <<UNIQUE>>
    +email: TEXT
    +telefone: TEXT
    +torce_flamengo: BOOLEAN
    +assiste_one_piece: BOOLEAN
    +e_de_sousa: BOOLEAN
    +created_at: TEXT
}

class Vendedor {
    +id: INTEGER <<PK>>
    +nome: TEXT
    +cpf: TEXT <<UNIQUE>>
    +email: TEXT
    +telefone: TEXT
    +senha: TEXT
    +created_at: TEXT
}

class Venda {
    +id: INTEGER <<PK>>
    +cliente_id: INTEGER <<FK>>
    +vendedor_id: INTEGER <<FK>>
    +data_venda: TEXT
    +forma_pagamento: TEXT
    +status_pagamento: TEXT
    +desconto: REAL
    +total: REAL
    +created_at: TEXT
}

class ItemVenda {
    +id: INTEGER <<PK>>
    +venda_id: INTEGER <<FK>>
    +produto_id: INTEGER <<FK>>
    +quantidade: INTEGER
    +preco_unitario: REAL
}

' Views
class v_relatorio_vendas_mensais <<View>> {
    +vendedor_id: INTEGER
    +vendedor_nome: TEXT
    +mes: TEXT
    +total_vendas: INTEGER
    +total_faturado: REAL
}

class v_produtos_estoque_baixo <<View>> {
    +id: INTEGER
    +nome: TEXT
    +quantidade_estoque: INTEGER
    +...: TEXT
}

' Trigger
note "TRIGGER trg_atualiza_estoque\nAFTER INSERT ON itens_venda\nDecrementa quantidade_estoque\nem produtos" as TrigNote

' Relationships
Cliente "1" -- "0..*" Venda : realiza >
Vendedor "1" -- "0..*" Venda : realiza >
Venda "1" *-- "1..*" ItemVenda : contém >
Produto "1" -- "0..*" ItemVenda : incluso em >

Venda ..> v_relatorio_vendas_mensais : alimenta
Produto ..> v_produtos_estoque_baixo : filtrado em
ItemVenda .. TrigNote

@enduml
```

## Descrição das Entidades

| Entidade | Descrição |
|---|---|
| `produtos` | Catálogo de medicamentos e produtos da farmácia |
| `clientes` | Clientes com flags especiais para desconto de 10% |
| `vendedores` | Funcionários responsáveis pelas vendas |
| `vendas` | Registro de cada venda, com pagamento e status |
| `itens_venda` | Itens individuais de cada venda (N:M entre vendas e produtos) |

## Regras de Negócio

- Clientes com `torce_flamengo`, `assiste_one_piece` ou `e_de_sousa = 1` recebem **10% de desconto** automático.
- O trigger `trg_atualiza_estoque` decrementa `quantidade_estoque` automaticamente ao inserir um `item_venda`.
- Ao **cancelar** uma venda, o estoque é restaurado manualmente via aplicação.
- `forma_pagamento` aceita: `dinheiro`, `cartao`, `boleto`, `pix`, `berries`.
- Produtos com `quantidade_estoque < 5` aparecem na view `v_produtos_estoque_baixo`.
