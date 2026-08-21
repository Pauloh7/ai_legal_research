# Resultados de avaliação de retrieval

Cada execução de `poetry run python tests/manual/eval_retrieval.py` grava um
arquivo JSON aqui em `results/`, nomeado por timestamp UTC e hash curto do
commit (`<timestamp>_<git_sha>.json`).

Os arquivos ficam versionados no git de propósito: o objetivo é poder olhar o
histórico de commits e comparar `recall@k`/`MRR` antes e depois de uma mudança
no chunking, no modelo de embeddings ou na estratégia de busca (ex: introdução
de busca híbrida).

Cada arquivo contém:

- `recall_at_k`: proporção de perguntas do golden set em que a fonte esperada
  apareceu entre os top-1/3/5/10 resultados recuperados;
- `mrr`: *mean reciprocal rank* — média de `1/posição` do primeiro acerto por
  pergunta (penaliza acertos que vêm em posições mais baixas, algo que
  `recall@k` sozinho não distingue);
- `per_question`: detalhamento por pergunta, útil para depurar uma regressão
  específica em vez de só ver a média cair.
