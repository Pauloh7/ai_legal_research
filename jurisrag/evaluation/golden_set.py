GOLDEN_SET = [
    {
        "question": "Cabe indenização por dano moral por inscrição indevida em cadastro de inadimplentes?",
        "expected_source_id": "SAMPLE-0001",
    },
    {
        "question": "Multa por rescisão antecipada de contrato de prestação de serviços pode ser considerada abusiva?",
        "expected_source_id": "SAMPLE-0002",
    },
    {
        "question": "É possível conceder tutela de urgência para fornecimento de medicamento?",
        "expected_source_id": "SAMPLE-0003",
    },
    {
        "question": "Como funciona a revisão do valor da pensão alimentícia?",
        "expected_source_id": "SAMPLE-0004",
    },
    {
        "question": "Quais os requisitos para reconhecimento de usucapião extraordinária?",
        "expected_source_id": "SAMPLE-0005",
    },
    {
        "question": "Quais requisitos para ação renovatória de contrato de locação comercial?",
        "expected_source_id": "SAMPLE-0006",
    },
    # A partir daqui, perguntas sobre o corpus real (data/tjal_ementas.json),
    # escritas em linguagem coloquial e evitando reaproveitar o vocabulário
    # exato da ementa — testam a busca semântica de fato, não só correspondência
    # de palavras. Cada uma mira um documento com tema suficientemente distinto
    # dos outros 39 para não haver ambiguidade sobre qual é a fonte esperada.
    {
        "question": "Um devedor consegue recuperar um carro apreendido numa ação de busca e apreensão se pagar a dívida toda, incluindo custas e honorários?",
        "expected_source_id": "0806267-94.2018.8.02.0000",
    },
    {
        "question": "Uma funcionária pública que nunca fez concurso e trabalhou em caráter temporário pode ser reintegrada ao cargo pela Justiça?",
        "expected_source_id": "0700303-14.2017.8.02.0044",
    },
    {
        "question": "Bater no cônjuge estando embriagado conta como motivo fútil para aumentar a pena?",
        "expected_source_id": "0701837-82.2016.8.02.0058",
    },
    {
        "question": "Posso processar o Distrito Federal na minha própria cidade, sem precisar ir a Brasília?",
        "expected_source_id": "0804151-86.2016.8.02.0000",
    },
    {
        "question": "Dá pra usucapir uma praça ou rua pública só por ocupar o espaço por muito tempo?",
        "expected_source_id": "0000176-37.2013.8.02.0019",
    },
    {
        "question": "Uma prefeitura pode negar passe livre de ônibus pra uma pessoa com síndrome de Down só porque ela não cumpre certos requisitos extras da lei municipal?",
        "expected_source_id": "0802135-62.2016.8.02.0000",
    },
    {
        "question": "Existe prazo para um agente penitenciário pedir na Justiça uma gratificação que deixou de receber há anos?",
        "expected_source_id": "0733861-43.2016.8.02.0001",
    },
    # Perguntas "difíceis" deliberadas: nas 13 anteriores, toda vez que a fonte
    # certa aparecia entre os candidatos, ela já vinha em 1º lugar na fusão
    # híbrida (RRF) — então o reranking via LLM nunca tinha chance de mudar
    # nada (não tem como promover algo que já está no topo). Testando várias
    # perguntas candidatas ao vivo, achei estas duas cuja fonte certa aparece
    # nos candidatos mas fora da 1ª posição — servem pra medir se o reranking
    # de fato resgata um acerto "enterrado" ou não.
    {
        "question": "Professor municipal pode cobrar diferença salarial de reajuste previsto em lei?",
        "expected_source_id": "0700453-65.2016.8.02.0032",
        # rank 2 na fusão híbrida pura (na frente: 0700341-48, outro caso de
        # revisão de remuneração de servidor, mas sobre URV, não sobre lei
        # municipal de reajuste do magistério)
    },
    {
        "question": "Pode aumentar os honorários do advogado quando o recurso não é aceito?",
        "expected_source_id": "0733861-43.2016.8.02.0001",
        # rank 10 (última posição do pool) na fusão híbrida pura, estável
        # entre execuções — o caso é majoritariamente sobre prescrição de uma
        # gratificação de agente penitenciário; a majoração de honorários é
        # só um dos pontos da ementa, então tanto a vetorial quanto a lexical
        # dão pouco peso a esse aspecto específico.
    },
]
