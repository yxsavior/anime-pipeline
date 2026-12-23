# Dicionário de dados

[English version](data_dictionary.md)

Este documento descreve o modelo relacional da camada Silver, definido em [`sql/schema.sql`](../sql/schema.sql). A camada Bronze preserva o JSON bruto recebido da Tenrai API. A camada Gold (consultas analíticas em SQL) está planejada e ainda não foi implementada.

- `anime` guarda a versão mais recente de cada anime. Um anime que sai do ranking coletado continua na tabela, com os últimos valores conhecidos.
- `anime_snapshot` guarda o histórico diário das métricas.

## anime

Uma linha por anime.

| Coluna      | Tipo         | Descrição |
| ----------- | ------------ | --------- |
| `mal_id`    | INTEGER      | Identificador único do MyAnimeList. Chave natural da tabela |
| `title`     | TEXT         | Título principal do anime. Obrigatório |
| `episodes`  | INTEGER      | Total de episódios. Pode ser nulo em animes em exibição |
| `score`     | NUMERIC(4,2) | Nota média dos usuários, de 0 a 10 |
| `scored_by` | INTEGER      | Número de usuários que deram nota |
| `year`      | INTEGER      | Ano de lançamento, a partir de 1960 |
| `season`    | TEXT         | Temporada de lançamento (`winter`, `spring`, `summer` ou `fall`) |
| `type`      | TEXT         | Formato: `TV`, `Movie`, `OVA`, `ONA`, `Special`, `TV Special`, `Music`, `CM` ou `PV`. Obrigatório; o banco rejeita qualquer outro valor |
| `status`    | TEXT         | Situação da exibição (ex.: `Finished Airing`, `Currently Airing`). Obrigatório |
| `rating`    | TEXT         | Classificação indicativa (ex.: `PG-13 - Teens 13 or older`) |

## anime_snapshot

Uma linha por anime por data de coleta. A chave primária é (`anime_mal_id`, `snapshot_date`): uma segunda coleta no mesmo dia atualiza a linha existente.

| Coluna          | Tipo         | Descrição |
| --------------- | ------------ | --------- |
| `anime_mal_id`  | INTEGER      | Chave estrangeira para `anime.mal_id` |
| `snapshot_date` | DATE         | Data da coleta |
| `score`         | NUMERIC(4,2) | Nota média dos usuários naquele dia |
| `scored_by`     | INTEGER      | Número de usuários que tinham dado nota |
| `rank`          | INTEGER      | Posição no ranking por nota. Pode ser nulo (veja abaixo) |
| `popularity`    | INTEGER      | Posição no ranking de popularidade (1 é o mais popular) |
| `members`       | INTEGER      | Número de usuários que têm o anime na lista |
| `favorites`     | INTEGER      | Número de usuários que marcaram o anime como favorito |

`rank` é nulo quando a API devolve o anime sem posição. Na coleta de 23/12/2026 foram 14 de 1000: todos os `Music`, `PV` e `CM`, mais um `OVA`.

## genre

| Coluna   | Tipo    | Descrição |
| -------- | ------- | --------- |
| `mal_id` | INTEGER | Identificador único do MyAnimeList. Chave natural da tabela |
| `name`   | TEXT    | Nome do gênero |

## theme

| Coluna   | Tipo    | Descrição |
| -------- | ------- | --------- |
| `mal_id` | INTEGER | Identificador único do MyAnimeList. Chave natural da tabela |
| `name`   | TEXT    | Nome do tema |

## studio

| Coluna   | Tipo    | Descrição |
| -------- | ------- | --------- |
| `mal_id` | INTEGER | Identificador único do MyAnimeList. Chave natural da tabela |
| `name`   | TEXT    | Nome do estúdio de animação |

## Tabelas de relacionamento

Um anime pode ter vários gêneros, temas e estúdios, e cada um deles pode pertencer a vários animes. A chave primária de cada tabela é o par de colunas. Os vínculos de um anime são substituídos a cada carga: um gênero removido na fonte também é removido aqui.

### anime_genre

| Coluna         | Tipo    | Descrição |
| -------------- | ------- | --------- |
| `anime_mal_id` | INTEGER | Chave estrangeira para `anime.mal_id` |
| `genre_mal_id` | INTEGER | Chave estrangeira para `genre.mal_id` |

### anime_theme

| Coluna         | Tipo    | Descrição |
| -------------- | ------- | --------- |
| `anime_mal_id` | INTEGER | Chave estrangeira para `anime.mal_id` |
| `theme_mal_id` | INTEGER | Chave estrangeira para `theme.mal_id` |

### anime_studio

| Coluna          | Tipo    | Descrição |
| --------------- | ------- | --------- |
| `anime_mal_id`  | INTEGER | Chave estrangeira para `anime.mal_id` |
| `studio_mal_id` | INTEGER | Chave estrangeira para `studio.mal_id` |
