# JurisRAG

[![CI](https://github.com/Pauloh7/ai_legal_research/actions/workflows/ci.yml/badge.svg)](https://github.com/Pauloh7/ai_legal_research/actions/workflows/ci.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/release/python-3120/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Sistema de RAG (*Retrieval-Augmented Generation*) jurídico: indexa ementas em um banco vetorial e responde perguntas em linguagem natural citando as fontes usadas, em vez de apenas "conversar" com um LLM sem apoio em dados reais.

Projeto de portfólio complementar ao [CrawlerJus](https://github.com/Pauloh7/CrawlerJus): lá o foco é coleta resiliente de dados processuais; aqui o foco é **busca semântica e geração com citação** sobre uma base documental.

---

## Sumário

- [Visão geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Stack](#stack)
- [Por que essas decisões](#por-que-essas-decisões)
- [Dados de exemplo](#dados-de-exemplo)
- [Executando o projeto](#executando-o-projeto)
- [API](#api)
- [Testes e avaliação](#testes-e-avaliação)
- [CI](#ci)
- [Limitações e próximos passos](#limitações-e-próximos-passos)
- [Licença](#licença)
- [Autor](#autor)

---

## Visão geral

O fluxo é dividido em duas etapas:

1. **Ingestão**: documentos (ementas) são divididos em chunks, transformados em embeddings e armazenados no PostgreSQL com a extensão `pgvector`.
2. **Consulta**: a pergunta do usuário é embedada, comparada por similaridade de cosseno contra os chunks indexados, e os trechos mais relevantes são enviados como contexto para um LLM local, que responde **citando o identificador da fonte usada**.

Toda a stack de IA roda localmente via Ollama — sem depender de API paga de LLM ou de embeddings.

---

## Arquitetura

```text
                    ┌─────────────────────┐
                    │       Cliente        │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │       FastAPI        │
                    │  /status   /ask      │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │        RAG           │
                    └───┬─────────────┬────┘
                        │             │
                        ▼             ▼
              ┌──────────────┐  ┌──────────────┐
              │  Retriever   │  │  Generation   │
              └──────┬───────┘  └──────┬────────┘
                     │                 │
                     ▼                 ▼
            ┌────────────────┐  ┌──────────────┐
            │ Postgres +     │  │ Ollama (Qwen) │
            │ pgvector       │  └──────────────┘
            └────────────────┘
                     ▲
                     │ embeddings (Ollama)
              ┌──────┴───────┐
              │  Ingestão     │
              │  (chunking)   │
              └───────────────┘
```

### Fluxo de ingestão

```text
scripts/ingest.py
       │
       ▼
carregar documentos (data/*.json)
       │
       ▼
dividir em chunks (com overlap)
       │
       ▼
gerar embedding por chunk (Ollama)
       │
       ▼
upsert no Postgres (pgvector)
```

### Fluxo de consulta

```text
POST /ask
    │
    ▼
embedar a pergunta
    │
    ├──► busca vetorial (similaridade de cosseno)   ──┐
    │                                                  ├──► Reciprocal Rank Fusion ──► top-10 (pool)
    └──► busca lexical (ts_rank_cd, full-text search) ─┘
              │
              ▼
        Qwen reordena o pool lendo pergunta + candidatos juntos ──► top-k
              │
              ├── nenhum chunk relevante ──► resposta explícita de "não encontrado"
              │
              └── chunks encontrados
                        │
                        ▼
                  montar contexto citável
                        │
                        ▼
                  Qwen (Ollama) gera resposta citando [source_id]
                        │
                        ▼
                      resposta + fontes
```

A busca é híbrida: os dois métodos rodam em paralelo sobre a base inteira e são combinados por posição no ranking (não por escore bruto — ver "Por que Reciprocal Rank Fusion" abaixo). O pool de 10 candidatos da fusão passa por um reranking antes de virar contexto — ver "Por que reranking com o próprio LLM" abaixo. Esse passo só entra no caminho de geração (`rag.ask`); a avaliação de retrieval (`eval_retrieval.py`/recall@k) mede a fusão híbrida crua, sem reranking.

---

## Stack

| Área | Tecnologia |
|---|---|
| Linguagem | Python 3.12 |
| API | FastAPI |
| Servidor ASGI | Uvicorn |
| Banco vetorial | PostgreSQL + `pgvector` |
| Driver PostgreSQL | Psycopg |
| Embeddings e LLM | Ollama (`nomic-embed-text` + `qwen3:8b`) |
| Containers | Docker / Docker Compose |
| Testes | Pytest |
| Lint | Ruff |
| CI | GitHub Actions |

---

## Por que essas decisões

### Por que pgvector em vez de um vector DB dedicado?

Evita introduzir mais uma peça de infraestrutura só para armazenar vetores — o Postgres já é um banco relacional maduro, e `pgvector` permite combinar filtro por metadados (SQL comum) com busca por similaridade na mesma query.

### Por que Ollama para embeddings e não uma API paga?

Mantém o projeto executável localmente sem custo e sem dependência de terceiros, seguindo a mesma filosofia self-hosted do CrawlerJus.

### Por que exigir citação de fonte na resposta?

Um RAG sem citação não é auditável: o usuário não consegue verificar se a resposta reflete o conteúdo real. O prompt de geração instrui o modelo a citar `[source_id]` e a admitir explicitamente quando o contexto recuperado é insuficiente, em vez de inventar uma resposta.

### Por que chunking próprio em vez de um text splitter de framework?

Chunking é o ponto que mais afeta a qualidade do retrieval. Implementar a divisão (com overlap e sem cortar palavras) explicitamente, em vez de importar um splitter genérico, deixa visível a lógica que decide como o texto é fatiado — o que também facilita ajustá-la para o domínio jurídico depois (ex: dividir por seção da ementa).

### Por que busca híbrida (vetorial + lexical) via Reciprocal Rank Fusion?

Similaridade semântica sozinha tende a falhar em termos jurídicos exatos — número de lei, súmula, nome de parte — porque o embedding captura sentido geral, não correspondência literal. A busca lexical usa o full-text search nativo do Postgres (`tsvector` + índice GIN + `ts_rank_cd`) em vez de uma lib de BM25 ou índice externo — mesma lógica de evitar nova peça de infraestrutura já usada na escolha do pgvector.

Os dois rankings são combinados por **Reciprocal Rank Fusion** (`jurisrag/retrieval/fusion.py`): cada chunk recebe `1/(k + posição)` em cada ranking em que aparece, e os escores são somados. Isso evita ter que normalizar escalas incompatíveis — similaridade de cosseno (0 a 1) e `ts_rank_cd` (sem limite superior fixo) não são comparáveis diretamente, mas a *posição* de um chunk em cada ranking é.

### Por que reranking com o próprio LLM em vez de um cross-encoder dedicado?

Ollama não expõe um endpoint de cross-encoder — só chat e embeddings. Um cross-encoder de verdade (ex: BAAI/bge-reranker) exigiria somar `sentence-transformers` + `torch` como dependência, contrariando a decisão de manter tudo em cima do Ollama já usado no resto do projeto.

Em vez disso, `jurisrag/retrieval/reranker.py` reaproveita o `qwen3:8b`: ele recebe a pergunta e os 10 candidatos da fusão RRF juntos, num único prompt, e devolve a ordem de relevância em JSON (`format="json"` do Ollama). Isso captura a mesma vantagem estrutural de um cross-encoder — julgar pergunta e candidato *em conjunto*, em vez de comparar cada um isoladamente contra um vetor de referência, como fazem a busca vetorial e a lexical — sem dependência nova. O trade-off: é mais lento (mais uma chamada ao LLM por pergunta) e, se o LLM devolver algo malformado, o reranking cai de volta para a ordem original do RRF (`_parse_ranking`, testado em `tests/unit/test_reranker.py`) em vez de quebrar a resposta.

---

## Dados de exemplo

Duas fontes de dados, ambas no mesmo formato JSON (`source_id`, `ementa`, `tribunal`, `classe`, `relator`, `data_julgamento`):

### Sample fictício (`data/sample_ementas.json`)

**6 ementas fictícias** (tribunal, relatores e teor inventados), usadas para demonstrar o pipeline de ponta a ponta sem depender de internet ou de uma base real. Não são decisões judiciais reais — é o dado padrão usado pelo `docker compose exec api python scripts/ingest.py` e pelo golden set de avaliação (`jurisrag/evaluation/golden_set.py`).

### Ementas reais do TJAL (`data/tjal_ementas.json`)

Um recorte de **decisões reais** do Tribunal de Justiça de Alagoas, gerado a partir do dataset público [`joelniklaus/brazilian_court_decisions`](https://huggingface.co/datasets/joelniklaus/brazilian_court_decisions) (4.043 ementas do TJAL, sem licença formal declarada pelo mantenedor — o próprio card do dataset orienta o uso conforme a legislação brasileira, já que decisões judiciais são atos processuais públicos; usado aqui apenas para fins de estudo/portfólio).

O dataset de origem não tem um campo de "classe processual" (ex: Apelação Cível); o campo `classe` deste JSON foi preenchido com o **órgão julgador** (ex: "1ª Câmara Cível"), o metadado mais próximo disponível — não é uma classe processual no sentido estrito.

Para gerar (ou regerar, com outro tamanho/split) esse arquivo:

```bash
poetry run python scripts/download_real_ementas.py --split test --limit 40
```

O golden set de avaliação (`jurisrag/evaluation/golden_set.py`) cobre os dois: 6 perguntas sobre o sample fictício, 7 sobre o corpus real do TJAL escritas em linguagem coloquial evitando o vocabulário exato da ementa (testam busca semântica de verdade, não só correspondência de palavras), e mais 2 perguntas "difíceis" deliberadas, cuja fonte certa fica enterrada nas posições 2-10 da fusão híbrida em vez de em 1º lugar — usadas especificamente para medir se o reranking (ver seção de avaliação abaixo) resgata esses casos. Resultados versionados em [`evals/results/`](evals/results/).

---

## Executando o projeto

### Pré-requisitos

- Docker e Docker Compose
- Git

Diferente do CrawlerJus, este Compose **não exige GPU** — o Ollama roda em CPU por padrão, com latência maior de inferência. Para acelerar com GPU NVIDIA, adicione o bloco `deploy.resources.reservations.devices` ao serviço `ollama` no `docker-compose.yml`.

### Subindo o ambiente

```bash
git clone git@github.com:Pauloh7/ai_legal_research.git
cd ai_legal_research
docker compose up -d
```

A API ficará disponível em `http://localhost:8001` (Swagger em `/docs`).

### Indexando os dados

```bash
# sample fictício (padrão)
docker compose exec api python scripts/ingest.py

# ementas reais do TJAL (já versionadas em data/tjal_ementas.json)
docker compose exec api python scripts/ingest.py data/tjal_ementas.json
```

Os dois podem ser indexados juntos (comandos independentes, `ON CONFLICT` por `source_id` evita duplicar se rodar de novo).

### Desenvolvimento local sem Docker

```bash
cp .env.example .env
poetry install
poetry run uvicorn api.router:app --reload
```

---

## API

### `GET /status`

```bash
curl "http://localhost:8001/status"
```

### `POST /ask`

```bash
curl -X POST "http://localhost:8001/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Cabe indenização por dano moral por inscrição indevida em cadastro de inadimplentes?",
    "top_k": 3
  }'
```

Resposta:

```json
{
  "answer": "Sim. Segundo [SAMPLE-0001], a inscrição indevida em cadastro de inadimplentes, sem comprovação de débito ou notificação prévia, configura dano moral in re ipsa, dispensando prova do prejuízo.",
  "sources": [
    {
      "source_id": "SAMPLE-0001",
      "chunk_index": 0,
      "tribunal": "Tribunal Fictício de Justiça",
      "classe": "Apelação Cível",
      "score": 0.8421
    }
  ]
}
```

---

## Testes e avaliação

### Unitários (sem dependências externas, rodam no CI)

```bash
poetry run pytest tests/unit -q
```

Cobrem chunking (limites, overlap, corte de palavra), carregamento de documentos e montagem do contexto citável.

### Avaliação de retrieval (manual, requer Postgres + Ollama rodando e dados indexados)

```bash
poetry run python tests/manual/eval_retrieval.py
```

Mede **recall@k** (em k=1,3,5,10) e **MRR** (*mean reciprocal rank*) contra um conjunto de perguntas com fonte esperada conhecida (`jurisrag/evaluation/golden_set.py`) — ou seja, valida se o chunk correto está entre os top-k recuperados, e em que posição, não apenas se a resposta "parece boa". Fica fora do CI por depender de embeddings e modelo reais.

Mede **duas etapas separadamente sobre o mesmo pool de 10 candidatos**: a fusão híbrida (RRF) crua, e o resultado depois do reranking via LLM (o mesmo passo que `rag.ask()` usa antes de gerar a resposta) — para responder objetivamente se o reranking ajuda, em vez de só supor pelo comportamento em algumas perguntas manuais.

Nas primeiras 13 perguntas do golden set, toda vez que a fonte certa aparecia entre os candidatos ela já vinha em 1º lugar no RRF puro — então o reranking nunca tinha chance de mudar nada, e a comparação dava empate técnico. Adicionei 2 perguntas "difíceis" deliberadas (achadas testando candidatas ao vivo até a fonte certa cair fora da 1ª posição) para dar ao reranking algo de fato para resgatar. Resultado, nas 15 perguntas:

| | recall@1 | recall@3 | recall@5 | recall@10 | MRR |
|---|---|---|---|---|---|
| híbrido puro | 80,0% | 86,7% | 86,7% | 100,0% | 0,8511 |
| híbrido + reranking | **93,3%** | **100,0%** | **100,0%** | 100,0% | **0,9667** |

O reranking corrigiu 2 casos: uma pergunta sobre reajuste salarial de professor municipal (fonte certa em 2º lugar → promovida a 1º) e, mais notavelmente, resgatou a falha histórica sobre usucapião de bem público (a ementa nunca usa a palavra "usucapião", só termos correlatos como "interdito proibitório") — que só passou a aparecer no pool de candidatos depois de um bug de determinismo ter sido corrigido (ver abaixo), e o reranking a promoveu direto para 1º lugar.

**Bug de determinismo encontrado durante esse teste:** `search()` e `search_lexical()` no `vector_store.py` não tinham desempate explícito no `ORDER BY` — em caso de empate de distância vetorial ou de `ts_rank_cd` (comum nesse último, já que o score é discreto), o Postgres não garante ordem estável entre execuções idênticas. Isso fazia o pool de candidatos passado à fusão RRF variar de uma execução para outra, inclusive fazendo um documento correto sumir do top 10 em algumas rodadas e aparecer em outras. Corrigido adicionando `id` como critério de desempate secundário em ambas as queries; validado rodando a mesma pergunta 3x seguidas e conferindo resultado idêntico.

Cada execução grava um JSON versionado em [`evals/results/`](evals/results/), nomeado por timestamp e hash do commit, para acompanhar a evolução do recall/MRR ao longo do tempo (ex: comparar antes/depois de uma mudança no chunking ou na estratégia de busca). As funções de cálculo das métricas (`jurisrag/evaluation/metrics.py`) são puras e têm testes unitários no CI — só a parte que consulta o Postgres/Ollama fica fora dele.

### Lint

```bash
poetry run ruff check .
```

---

## CI

Pipeline no GitHub Actions, executado em `push` e `pull_request`:

```text
poetry check
      ↓
poetry install
      ↓
ruff check .
      ↓
pytest tests/unit
      ↓
poetry build
```

---

## Limitações e próximos passos

Projeto voltado para estudo e portfólio, com um MVP funcional de ponta a ponta. Evoluções planejadas:

- filtros por metadado (tribunal, classe, período) combinados à busca híbrida;
- observabilidade (request id, duração por etapa) nos mesmos moldes do CrawlerJus;
- a busca lexical hoje usa `ts_rank_cd` do Postgres (não o Okapi BM25 literal) e o pool de candidatos por método é fixo em 20 — passar a medir isso separadamente em `evals/` (recall vetorial-só vs. híbrido) ajudaria a validar se vale a pena trocar por algo mais sofisticado;
- o reranking mostrou ganho real (recall@1 80%→93,3%, MRR 0,85→0,97) mas soma uma chamada ao LLM por pergunta — falta medir a latência adicional em produção pra decidir se o trade-off vale a pena, e o golden set ainda é pequeno (15 perguntas, 2 delas "difíceis") pra generalizar a conclusão com confiança;
- ingestão incremental (hoje `scripts/ingest.py`/`scripts/download_real_ementas.py` são execuções pontuais) a partir de uma fonte real de jurisprudência com atualização contínua, possivelmente reaproveitando a camada de coleta do CrawlerJus para outros tribunais além do TJAL.

---

## Licença

Este projeto está licenciado sob os termos da [licença MIT](LICENSE).

---

## Autor

**Paulo Henrique De Souza Gomes**

[LinkedIn](https://www.linkedin.com/in/paulo-henrique-4a849139/)

---

## Observação

Os dados usados neste repositório (`data/sample_ementas.json`) são fictícios e servem apenas para demonstrar o pipeline. O projeto foi desenvolvido com finalidade de estudo, demonstração técnica e portfólio.
