from legendas_pt.ptpt import adaptar


def test_vocabulario():
    assert adaptar("Apanhei o ônibus e depois o trem.") == "Apanhei o autocarro e depois o comboio."


def test_preserva_maiusculas():
    assert adaptar("Celular novo") == "Telemóvel novo"
    assert adaptar("ARQUIVO") == "FICHEIRO"


def test_expressao_mais_longa_primeiro():
    assert adaptar("Tomei café da manhã cedo") == "Tomei pequeno-almoço cedo"


def test_nao_altera_partes_de_palavras():
    # "trem" não pode mexer em "tremor" nem "extremo"
    assert adaptar("um tremor extremo") == "um tremor extremo"


def test_fato_so_em_expressoes_inequivocas():
    assert adaptar("De fato, comprei um fato novo.") == "De facto, comprei um fato novo."


def test_ortografia():
    assert adaptar("o prêmio econômico") == "o prémio económico"


def test_dicionario_extra_tem_prioridade():
    assert adaptar("o trem", {"trem": "combóio"}) == "o combóio"
