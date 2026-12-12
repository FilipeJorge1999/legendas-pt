"""Divisão de texto com tempos em legendas legíveis.

Regras por omissão, próximas das usadas na legendagem profissional:

* no máximo 2 linhas por legenda;
* no máximo 42 caracteres por linha;
* no máximo 17 caracteres por segundo (velocidade de leitura);
* cada legenda fica no ecrã entre 1 e 7 segundos.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, List, Sequence


@dataclass
class Palavra:
    texto: str
    inicio: float
    fim: float


@dataclass
class Legenda:
    inicio: float
    fim: float
    linhas: List[str] = field(default_factory=list)

    @property
    def texto(self) -> str:
        return "\n".join(self.linhas)


@dataclass
class Regras:
    max_linhas: int = 2
    max_caracteres: int = 42
    max_cps: float = 17.0
    duracao_min: float = 1.0
    duracao_max: float = 7.0
    intervalo_min: float = 0.08


_FIM_DE_FRASE = (".", "!", "?", "…")


def _quebra_em_linhas(palavras: Sequence[str], largura: int) -> List[str]:
    """Quebra palavras em linhas, equilibrando o comprimento quando há duas."""
    texto = " ".join(palavras)
    if len(texto) <= largura:
        return [texto]
    melhor = None
    for i in range(1, len(palavras)):
        a, b = " ".join(palavras[:i]), " ".join(palavras[i:])
        if len(a) > largura or len(b) > largura:
            continue
        # Prefere linhas equilibradas e quebras depois de pontuação.
        custo = abs(len(a) - len(b))
        if a.endswith((",", ";", ":")):
            custo -= 8
        if melhor is None or custo < melhor[0]:
            melhor = (custo, [a, b])
    if melhor:
        return melhor[1]
    # Não cabe em duas linhas: corte simples (o chamador evita este caso).
    linhas, atual = [], ""
    for p in palavras:
        if atual and len(atual) + 1 + len(p) > largura:
            linhas.append(atual)
            atual = p
        else:
            atual = f"{atual} {p}".strip()
    linhas.append(atual)
    return linhas


def _cabe(palavras: Sequence[Palavra], regras: Regras) -> bool:
    textos = [p.texto for p in palavras]
    linhas = _quebra_em_linhas(textos, regras.max_caracteres)
    if len(linhas) > regras.max_linhas or any(
        len(l) > regras.max_caracteres for l in linhas
    ):
        return False
    return palavras[-1].fim - palavras[0].inicio <= regras.duracao_max


def segmentar(palavras: Iterable[Palavra], regras: Regras | None = None) -> List[Legenda]:
    """Agrupa palavras com tempos em legendas que respeitam ``regras``."""
    regras = regras or Regras()
    palavras = [p for p in palavras if p.texto.strip()]
    grupos: List[List[Palavra]] = []
    atual: List[Palavra] = []
    for p in palavras:
        candidato = atual + [p]
        if atual and not _cabe(candidato, regras):
            grupos.append(atual)
            atual = [p]
        else:
            atual = candidato
        # Fecha a legenda no fim de uma frase se já tiver texto suficiente.
        if p.texto.endswith(_FIM_DE_FRASE) and len(" ".join(w.texto for w in atual)) >= 20:
            grupos.append(atual)
            atual = []
    if atual:
        grupos.append(atual)

    legendas: List[Legenda] = []
    for grupo in grupos:
        linhas = _quebra_em_linhas([w.texto for w in grupo], regras.max_caracteres)
        caracteres = sum(len(l) for l in linhas)
        inicio, fim = grupo[0].inicio, grupo[-1].fim
        # Estende a duração para cumprir o mínimo e a velocidade de leitura.
        necessaria = max(regras.duracao_min, caracteres / regras.max_cps)
        fim = max(fim, inicio + min(necessaria, regras.duracao_max))
        legendas.append(Legenda(inicio, fim, linhas))

    # Evita sobreposições, mantendo um pequeno intervalo entre legendas.
    for a, b in zip(legendas, legendas[1:]):
        limite = b.inicio - regras.intervalo_min
        if a.fim > limite:
            a.fim = max(a.inicio + 0.3, limite)
    return legendas
