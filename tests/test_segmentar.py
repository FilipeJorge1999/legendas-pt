from legendas_pt.cli import gerar
from legendas_pt.segmentar import Palavra, Regras, segmentar


def _frase(texto, inicio=0.0, passo=0.3):
    palavras = []
    t = inicio
    for w in texto.split():
        palavras.append(Palavra(w, t, t + passo - 0.05))
        t += passo
    return palavras


def test_respeita_largura_e_linhas():
    texto = ("Hoje vamos ver como gerar legendas automáticas em português de "
             "Portugal sem pagar nada e com qualidade profissional para o YouTube.")
    regras = Regras()
    for leg in segmentar(_frase(texto), regras):
        assert len(leg.linhas) <= regras.max_linhas
        assert all(len(l) <= regras.max_caracteres for l in leg.linhas)


def test_sem_sobreposicoes_e_duracao_minima():
    legendas = segmentar(_frase("Olá. Tudo bem? Sim. Ótimo, vamos começar então."))
    for a, b in zip(legendas, legendas[1:]):
        assert a.fim <= b.inicio
    assert all(l.fim - l.inicio >= 0.3 for l in legendas)


def test_todas_as_palavras_aparecem_por_ordem():
    texto = "um dois três quatro cinco seis sete oito nove dez " * 6
    legendas = segmentar(_frase(texto.strip()))
    juntas = " ".join(" ".join(l.linhas) for l in legendas)
    assert juntas.split() == texto.split()


def test_gerar_srt_com_adaptacao():
    srt = gerar(_frase("Peguei o ônibus com o celular."), "srt")
    assert srt.startswith("1\n00:00:00,000 --> ")
    assert "autocarro" in srt and "telemóvel" in srt


def test_gerar_vtt():
    vtt = gerar(_frase("Olá a todos."), "vtt")
    assert vtt.startswith("WEBVTT")
    assert "00:00:00.000 --> " in vtt
