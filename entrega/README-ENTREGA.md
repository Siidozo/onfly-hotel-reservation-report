# Entrega — Onfly: Consolidador de Reservas de Hotel

## 1. Objetivo

Corrigir os defeitos do CLI responsável pela consolidação de reservas de hotel e geração de um relatório JSON, respeitando as regras de negócio, o contrato de saída e os requisitos definidos no README original.

## 2. Defeitos identificados e corrigidos

### 2.1. Conversão cambial incorreta

**Arquivo:** `src/onfly_report/services/currency_converter.py`

**Causa raiz:** a conversão utilizava divisão pela taxa de câmbio, quando a regra de negócio exige multiplicação pelo valor da taxa em BRL.

**Correção:** substituição da operação por `amount * rate`, mantendo os cálculos monetários com `Decimal`.

### 2.2. Cálculo incorreto de noites

**Arquivo:** `src/onfly_report/services/stay_calculator.py`

**Causa raiz:** o cálculo utilizava somente o dia do mês, sem considerar corretamente a diferença entre datas de meses ou anos diferentes.

**Correção:** utilização da diferença entre os objetos `date`, multiplicada pela quantidade de quartos:

`(checkout - checkin).days * rooms`

### 2.3. Política incorreta de faturamento por status

**Arquivo:** `src/onfly_report/services/status_policy.py`

**Causa raiz:** a regra considerava faturável qualquer reserva cujo status fosse diferente de `CANCELLED`, incluindo reservas `NO_SHOW`.

**Correção:** somente reservas com status `CONFIRMED` são consideradas faturáveis. Reservas canceladas e no-show permanecem nas contagens gerais, mas não participam dos totais financeiros, noites, agrupamentos mensais ou ranking de hotéis.

### 2.4. Ordenação incorreta do ranking de hotéis

**Arquivo:** `src/onfly_report/services/report_builder.py`

**Causa raiz:** o ranking era ordenado pelo valor total em ordem crescente.

**Correção:** ordenação pelo valor total em ordem decrescente, com desempate pelo identificador do hotel em ordem crescente.

Critério aplicado:

`(-total_brl, hotel_id)`

### 2.5. Tratamento de codificação dos arquivos CSV

**Arquivo:** `src/onfly_report/repositories/csv_reservation_repository.py`

**Causa raiz:** a leitura do CSV não contemplava explicitamente arquivos UTF-8 com BOM, o que poderia causar problemas na interpretação de cabeçalhos e caracteres.

**Correção:** utilização de `encoding="utf-8-sig"` na leitura do arquivo de reservas.

A integridade do nome `Hotel Madrid, Gran Vía` foi verificada diretamente com Python, por meio da leitura do JSON gerado.

## 3. Investigação e abordagem

A investigação foi conduzida em etapas:

1. Preparação do ambiente virtual com Python 3.11.
2. Instalação das dependências de desenvolvimento.
3. Execução inicial dos testes automatizados para identificar falhas.
4. Análise dos módulos responsáveis por conversão cambial, cálculo de noites, política de status e consolidação do relatório.
5. Correção das regras de negócio identificadas.
6. Execução da amostra `data/exemplo-validacao.csv`.
7. Comparação dos resultados com os valores de referência do README original.
8. Investigação da codificação dos arquivos CSV e do JSON gerado.
9. Execução final dos testes automatizados e análise estática com Ruff.

Os arquivos de testes fornecidos foram mantidos sem alterações. Os arquivos protegidos `data/reservas_hoteis.csv` e `data/taxas_cambio.csv` não foram modificados.

## 4. Como validar

Na raiz do projeto, utilizando PowerShell:

### Configurar o caminho do pacote

```powershell
$env:PYTHONPATH = "src"
```

### Executar os testes

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

### Executar o Ruff

```powershell
.\.venv\Scripts\ruff.exe check src tests
```

### Executar a amostra de validação

```powershell
.\.venv\Scripts\python.exe -m onfly_report `
    --input data/exemplo-validacao.csv `
    --rates data/taxas_cambio.csv `
    --output output/exemplo.json
```

### Executar o dataset principal

```powershell
.\.venv\Scripts\python.exe -m onfly_report `
    --input data/reservas_hoteis.csv `
    --rates data/taxas_cambio.csv `
    --output output/report.json `
    --top 5
```

## 5. Resultados da validação

### Testes automatizados

Resultado registrado:

```text
5 passed
```

### Análise estática

Resultado registrado:

```text
All checks passed!
```

### Amostra de validação

| Indicador | Resultado |
|---|---:|
| Total de reservas | 12 |
| Reservas confirmadas | 9 |
| Reservas canceladas | 2 |
| Reservas no-show | 1 |
| Total de noites | 28 |
| Total convertido para BRL | 7566.00 |
| Média por noite | 270.21 |

### Agrupamento mensal

| Mês | Reservas | Noites | Total BRL |
|---|---:|---:|---:|
| 2025-01 | 8 | 25 | 6684.00 |
| 2025-02 | 1 | 3 | 882.00 |

### Ranking de hotéis

| Hotel | Noites | Total BRL |
|---|---:|---:|
| H01 — Hotel Aurora Paulista | 3 | 1200.00 |
| H02 — Hotel Mirante | 2 | 1084.00 |
| H12 — Hotel Miami Beach | 1 | 1000.00 |
| H10 — Hotel Madrid, Gran Vía | 4 | 900.00 |
| H09 — Hotel Lisboa, Centro | 3 | 882.00 |

### Dataset principal

Resultado registrado durante a execução:

```text
Reservas: 200 | Confirmadas: 153 | Noites: 909 | Total BRL: 249543.79
```

## 6. Considerações finais

As correções foram validadas com os cinco testes fornecidos, a amostra de referência e a análise estática do código.

A amostra apresentou os totais, agrupamentos e ranking esperados. A integridade do nome com acentuação foi confirmada por leitura programática do JSON.

A utilização de assistência de inteligência artificial durante a investigação está documentada em `uso-de-ia/`, conforme solicitado pelo desafio.