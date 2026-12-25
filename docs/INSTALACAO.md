# Instalação e carregamento

Testado em Windows 10 com 4 GB de memória. Versões usadas: Python 3.13.17, PostgreSQL 17.12, Git 2.56.1, Power BI Desktop de dezembro de 2026.

## Primeira vez

1. Instalar o Python 3.13 e o PostgreSQL 17 (porta 5432). Escolher a palavra-passe do utilizador `postgres`.
2. Abrir o PowerShell na pasta do projeto e criar o ambiente:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. Criar a base de dados. O script pede a palavra-passe do `postgres` e não a guarda:

```powershell
powershell -ExecutionPolicy Bypass -File .\preparar_bd.ps1
```

## Gerar, carregar e testar

Trocar `completo` por `reduzido` para trabalhar com menos dados.

```powershell
.\.venv\Scripts\python.exe -m src.gerador config\completo.json
.\.venv\Scripts\python.exe -m src.carregar completo
$env:CONJUNTO='completo'; .\.venv\Scripts\python.exe -m pytest
```

O carregamento apaga e refaz os esquemas `staging`, `quality` e `core`. Se falhar a meio, fica tudo como estava.

## Tempos medidos

| | Reduzido | Completo |
|---|---|---|
| Vendas | 5 487 | 110 344 |
| Gerar | 5 s | 25 s |
| Carregar e validar | 27 s | 113 s |

A base de dados completa ocupa 215 MB. O gerador chegou a usar 631 MB de memória.

## Ligação

| Variável | Valor por omissão |
|---|---|
| PGHOST, PGPORT | localhost, 5432 |
| PGDATABASE, PGUSER | bpi, bpi |
| PGPASSFILE | `%USERPROFILE%\.bpi\pgpass.conf` |

A palavra-passe do utilizador `bpi` está nesse ficheiro, em texto simples e fora do projeto. Não o copiar para o repositório.

O PostgreSQL ficou com as definições de origem. O plano previa arranque manual e menos ligações; isso está por fazer e só é preciso se faltar memória com o Power BI.

## Estrela e modelo do Power BI

Depois de carregar os dados, com o Power BI fechado:

```powershell
.\.venv\Scripts\python.exe -m src.modelar
powershell -ExecutionPolicy Bypass -File .\reabrir_powerbi.ps1
```

O segundo comando escreve o modelo e as páginas, valida os dois e abre o Power BI. Se os dados mudaram, carregar em Base > Atualizar. Na primeira vez é pedida a palavra-passe do utilizador `bpi`.

Com o relatório aberto e atualizado, comparar as medidas com o SQL:

```powershell
powershell -ExecutionPolicy Bypass -File .\tests\reconciliar_dax.ps1
```

Criar a estrela com o conjunto completo demorou 116 segundos.
