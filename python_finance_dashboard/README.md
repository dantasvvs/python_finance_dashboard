# Controle Financeiro Pessoal

Sistema desktop em Python 3 com interface grafica em Tkinter para controle financeiro pessoal.

## O que o sistema faz

- Login local com usuarios salvos em JSON
- CRUD completo de lancamentos financeiros
- Busca em tempo real por descricao ou categoria
- Dashboard com graficos usando matplotlib
- Feedback visual com alertas e validacoes

## Estrutura do projeto

```text
python_finance_dashboard/
|-- data/
|   |-- transactions.json
|   `-- users.json
|-- app/
|   |-- auth.py
|   |-- data_manager.py
|   `-- ui.py
|-- main.py
|-- requirements.txt
`-- README.md
```

## Como executar

1. Abra o terminal na pasta do projeto:

```bash
cd python_finance_dashboard
```

2. Instale a dependencia necessaria:

```bash
pip install -r requirements.txt
```

3. Rode o sistema:

```bash
python main.py
```

## Login padrao

- Usuario: `admin`
- Senha: `1234`

## Tema escolhido

O sistema foi desenvolvido como um **Controle Financeiro Pessoal**, porque ajuda a acompanhar receitas e despesas de forma simples e util.

## Observacoes

- Todos os dados ficam salvos localmente em arquivos JSON
- O sistema foi mantido em nivel moderado para facilitar estudo e apresentacao
- O layout usa cores modernas e componentes organizados para causar boa impressao visual

