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
]
