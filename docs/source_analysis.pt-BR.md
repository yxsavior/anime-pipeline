# Análise da fonte

[English version](source_analysis.md)

## Fonte dos dados

**API:** Tenrai API, que fornece dados do MyAnimeList

**URL base:**
https://api.tenrai.org/v1

## Troca de fonte: da Jikan para a Tenrai

O projeto começou com a Jikan API (`https://api.jikan.moe/v4`). Depois de vários dias de falhas na extração, uma issue no GitHub indicou que a Jikan tinha sido abandonada e recomendou a Tenrai.

## Por que esta fonte?

- API pública e gratuita.
- Não exige autenticação.
- Devolve os dados em JSON.
- Tem paginação.
- Fornece várias entidades relacionadas.
- Permite demonstrar ingestão, transformação, modelagem relacional e carga em banco de dados.

## Endpoint

**GET /top/anime**

Devolve, em páginas, a lista dos animes mais bem classificados do MyAnimeList.

Foi escolhido porque traz em uma única resposta todas as entidades necessárias para o MVP:

- Animes
- Gêneros
- Estúdios
- Temas

Isso evita milhares de requisições individuais a `/anime/{id}`.

## Estrutura da resposta

Cada resposta tem duas partes principais:

- **data**: lista de animes da página atual.
- **pagination**: informações necessárias para buscar as demais páginas.

## Paginação

Cada página tem 25 animes. O pipeline continua pedindo páginas enquanto:

`pagination.has_next_page == true`

Ele para em 40 páginas (`MAX_PAGES`), cerca de 1000 animes. O ranking completo é bem maior: 1240 páginas e 30990 itens em 23/12/2026.

Os arquivos só são gravados depois que todas as páginas foram baixadas. Na leitura, o pipeline rejeita uma coleta com páginas faltando.

O ranking pode mudar enquanto as páginas são pedidas. Um anime repetido entre páginas é salvo uma vez só, mas um anime que passe para uma página já lida pode ficar de fora.

## Limite de requisições

O limite público é de 4 requisições por segundo e 120 por minuto. O pipeline espera 1 segundo entre as páginas, o que o mantém abaixo dos dois.

Falhas de conexão e erros temporários (HTTP 429, 500, 502, 503 e 504) têm até 3 novas tentativas, com esperas crescentes. Outros erros interrompem o pipeline.

## Dados históricos

A API só devolve dados atuais. Um dia sem coleta não pode ser recuperado depois, por isso o pipeline se recusa a extrair dados para uma data diferente de hoje.

## Entidades

| Entidade | Caminho no JSON |
| -------- | --------------- |
| Anime    | `data[]` |
| Gênero   | `data[].genres[]` |
| Estúdio  | `data[].studios[]` |
| Tema     | `data[].themes[]` |

## Campos usados

### Anime

- mal_id
- title
- type
- episodes
- status
- score
- scored_by
- season
- year
- rating

### Snapshot diário

- score
- scored_by
- rank
- popularity
- members
- favorites

### Gênero

- mal_id
- name

### Estúdio

- mal_id
- name

### Tema

- mal_id
- name

## Fora do escopo

Estes campos ficam no JSON bruto, mas não são carregados no banco (principais exemplos):

- images
- trailer
- synopsis
- background
- broadcast
- source
- producers
- licensors
- demographics
- explicit_genres

Motivos:

- Não fazem parte do modelo relacional proposto.
- Não são necessários para as consultas analíticas planejadas.
- Aumentam a complexidade sem contribuir para os objetivos de aprendizado.

## Observações

Os valores de `mal_id` não são sequenciais: vários IDs não existem e devolvem HTTP 404. Na Tenrai, por exemplo, `/anime/1` existe e `/anime/10` não.

Por isso, o pipeline busca os dados em `/top/anime`, com paginação, em vez de percorrer os IDs um a um.

## Decisões de projeto

- Usar `/top/anime` como fonte da ingestão.
- Buscar os dados com paginação.
- Preservar as respostas JSON originais na camada Bronze.
- Usar `mal_id` como chave natural.
- Modelar animes, gêneros, estúdios, temas, seus relacionamentos e um snapshot diário das métricas.
- Deixar personagens, resenhas, recomendações e outras entidades fora do MVP.
- Armazenar o modelo relacional no PostgreSQL (camada Silver).
- Fazer as consultas analíticas diretamente em SQL (camada Gold, planejada).
