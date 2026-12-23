# Anime Pipeline

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

Pipeline de engenharia de dados em Python que coleta o ranking de animes da Tenrai API, valida os dados, carrega no PostgreSQL e guarda um histórico diário das métricas.

## Arquitetura

![Arquitetura do pipeline: Tenrai API, extração, JSON bruto (Bronze), transformação, validação, JSON processado, carga e PostgreSQL (Silver)](docs/images/architecture.png)

## O que o pipeline faz

- Extrai até 40 páginas do ranking (cerca de 1000 animes), com retry em erros temporários
- Preserva o JSON bruto por data de coleta
- Remove animes repetidos entre páginas
- Interrompe a execução se a coleta estiver incompleta, tiver menos de 900 animes ou contiver dados inválidos
- Atualiza os registros existentes (upsert) e substitui os vínculos de cada anime
- Guarda um snapshot diário de nota, votos, posição, popularidade, membros e favoritos

## Como executar

Requisitos: Git e Docker, com o Docker aberto.

```bash
git clone https://github.com/yxsavior/anime-pipeline.git
cd anime-pipeline
docker compose up --build
```

O comando cria o banco com as tabelas, espera ele ficar pronto e roda o pipeline, que leva cerca de um minuto. Não é preciso instalar Python, criar o `.env` nem ter conta em algum serviço: os dados ficam em um PostgreSQL local.

Quando aparecer `Pipeline completed successfully`, consulte os dados em outro terminal:

```bash
docker compose exec postgres psql -U anime -d anime_db -c "SELECT title, score FROM anime ORDER BY score DESC NULLS LAST LIMIT 10;"
```

Os arquivos JSON ficam em `data/`. Para encerrar, use `Ctrl+C`; para remover também o banco e seus dados, `docker compose down -v`.

### Desenvolvimento

Para rodar o código direto na máquina, com Python 3.12+ e só o banco no Docker:

```bash
python -m venv .venv
source .venv/bin/activate       # Windows (PowerShell): .venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
cp .env.example .env
docker compose up -d postgres
python -m src.main
```

Para reprocessar uma coleta já salva, sem chamar a API:

```bash
python -m src.main --date AAAA-MM-DD --skip-extract
```

Reprocessar uma data antiga grava os snapshots daquele dia sem sobrescrever os animes e vínculos que já têm dados mais recentes no banco.

Se o volume do banco for anterior a uma mudança no schema, aplique-o novamente (cria apenas as tabelas que faltam):

```bash
docker compose exec postgres psql -U anime -d anime_db -f /docker-entrypoint-initdb.d/schema.sql
```

## Coleta diária

O workflow [`collect.yml`](.github/workflows/collect.yml) roda o pipeline no GitHub Actions duas vezes por dia, às 09:17 e às 17:17 (horário de Brasília), e carrega os dados em um PostgreSQL no Neon. A segunda execução atualiza o snapshot do dia. Esse banco é separado do local, criado pelo Docker Compose, e quem clona o projeto não tem acesso a ele: as credenciais ficam nos secrets do repositório.

Para ter a sua própria coleta diária, faça um fork, crie um banco no Neon, aplique o `sql/schema.sql`, cadastre os secrets `NEON_HOST`, `NEON_DB`, `NEON_USER` e `NEON_PASSWORD` e habilite o workflow na aba Actions.

Para conferir as coletas, no SQL Editor do Neon:

```sql
SELECT snapshot_date, COUNT(*) AS animes
FROM anime_snapshot
GROUP BY snapshot_date
ORDER BY snapshot_date DESC;
```

O JSON bruto fica guardado por 90 dias, como artifact da execução. Para reprocessar um desses dias, baixe o artifact e extraia o conteúdo em `data/raw/`.

## Testes e qualidade

```bash
python -m pytest                          # todos (exige o banco ligado)
python -m pytest -m "not integration"     # sem os testes de banco
python -m ruff check .
python -m ruff format --check .
```

## Estrutura

```text
anime-pipeline/
├── .github/workflows/    # CI e coleta diária
├── sql/schema.sql        # tabelas
├── Dockerfile            # imagem do pipeline
├── src/
│   ├── main.py           # orquestra as etapas
│   ├── config.py         # configuração e variáveis de ambiente
│   ├── ingestion/        # API e extração
│   ├── transformation/   # transformação e validação
│   ├── loading/          # carga no PostgreSQL
│   └── utils/            # escrita de arquivos
├── tests/
├── docs/                 # análise da fonte e dicionário de dados
└── notebooks/            # exploração inicial da API
```

## Documentação

- [Análise da fonte](docs/source_analysis.md): por que a Tenrai, paginação, limites e campos usados
- [Dicionário de dados](docs/data_dictionary.md): tabelas e colunas do banco
- [Exploração da API](notebooks/api_exploration.ipynb): notebook com as respostas reais

## Limitações conhecidas

- A API só devolve dados atuais: um dia sem coleta não pode ser recuperado
- Um tipo de anime que não esteja previsto no schema interrompe a carga, sem gravar nada
- Um anime que mude de página durante a coleta pode ficar de fora naquele dia
- Os 1000 animes seguem a ordem da API (nota e, no empate, `mal_id`), então alguns com a nota de corte podem ficar de fora
- Em dias com duas coletas, o snapshot mantém todos os animes vistos no dia e pode ter mais de 1000 linhas
- Se o agendamento do GitHub atrasar para depois da meia-noite, a coleta recebe a data do dia seguinte
- O GitHub desativa o agendamento após 60 dias sem atividade no repositório; para retomar a coleta, é preciso reativar o workflow na aba Actions
- Reprocessar uma data antiga pode restaurar nomes antigos de gêneros, temas e estúdios
- Mudanças em tabelas já existentes são manuais, sem ferramenta de migração

## Próximas etapas

- Camada Gold com análises em SQL
