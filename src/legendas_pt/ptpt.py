"""Adaptação de texto transcrito para português europeu (pt-PT).

O Whisper tende a produzir vocabulário e construções do português do Brasil,
mesmo quando o áudio é de Portugal. Este módulo aplica substituições seguras,
palavra a palavra, preservando maiúsculas e minúsculas.

As substituições são deliberadamente conservadoras: só entram pares em que a
forma brasileira é praticamente inexistente no uso europeu. Construções que
dependem do contexto (por exemplo "você" ou o gerúndio) ficam de fora por
omissão e podem ser ativadas à parte.
"""

from __future__ import annotations

import re
from typing import Dict, Iterable, Mapping

# Vocabulário: forma pt-BR -> forma pt-PT
VOCABULARIO: Dict[str, str] = {
    "ônibus": "autocarro",
    "trem": "comboio",
    "trens": "comboios",
    "metrô": "metro",
    "celular": "telemóvel",
    "celulares": "telemóveis",
    "geladeira": "frigorífico",
    "geladeiras": "frigoríficos",
    "banheiro": "casa de banho",
    "café da manhã": "pequeno-almoço",
    "sorvete": "gelado",
    "sorvetes": "gelados",
    "suco": "sumo",
    "sucos": "sumos",
    "xícara": "chávena",
    "xícaras": "chávenas",
    "goleiro": "guarda-redes",
    "mouse": "rato",
    "arquivo": "ficheiro",
    "arquivos": "ficheiros",
    "usuário": "utilizador",
    "usuários": "utilizadores",
    "usuária": "utilizadora",
    "usuárias": "utilizadoras",
    "aplicativo": "aplicação",
    "aplicativos": "aplicações",
    "esporte": "desporto",
    "esportes": "desportos",
    "pedágio": "portagem",
    "carona": "boleia",
    "açougue": "talho",
    "cardápio": "ementa",
    "garçom": "empregado de mesa",
    "camiseta": "t-shirt",
}

# Ortografia: formas que diferem entre as normas (pós-Acordo de 1990)
ORTOGRAFIA: Dict[str, str] = {
    "registro": "registo",
    "registros": "registos",
    "econômico": "económico",
    "econômica": "económica",
    "econômicos": "económicos",
    "econômicas": "económicas",
    "acadêmico": "académico",
    "acadêmica": "académica",
    "fenômeno": "fenómeno",
    "fenômenos": "fenómenos",
    "gênero": "género",
    "gêneros": "géneros",
    "prêmio": "prémio",
    "prêmios": "prémios",
    "tênis": "ténis",
    "bebê": "bebé",
    "bebês": "bebés",
    "judô": "judo",
    "Antônio": "António",
    "ônus": "ónus",
    "anônimo": "anónimo",
    "anônima": "anónima",
    "quilômetro": "quilómetro",
    "quilômetros": "quilómetros",
    "polêmica": "polémica",
    "polêmico": "polémico",
    "crônica": "crónica",
    "crônico": "crónico",
    "cômodo": "cómodo",
    "sêmen": "sémen",
    "Amazônia": "Amazónia",
    "eletrônico": "eletrónico",
    "eletrônica": "eletrónica",
    "eletrônicos": "eletrónicos",
    "atômico": "atómico",
}

# "fato" é ambíguo em pt-PT ("fato" = roupa; "facto" = acontecimento).
# Só convertemos a expressão inequívoca "de fato" e "o fato de".
EXPRESSOES: Dict[str, str] = {
    "de fato": "de facto",
    "o fato de": "o facto de",
    "pelo fato de": "pelo facto de",
}


def _preserva_caixa(original: str, novo: str) -> str:
    if original.isupper() and len(original) > 1:
        return novo.upper()
    if original[:1].isupper():
        return novo[:1].upper() + novo[1:]
    return novo


def _compila(pares: Mapping[str, str]) -> Iterable[tuple]:
    # Mais longas primeiro, para "café da manhã" ganhar a "café".
    for origem in sorted(pares, key=len, reverse=True):
        destino = pares[origem]
        if origem == destino:
            continue
        padrao = re.compile(
            r"(?<![\w-])" + re.escape(origem) + r"(?![\w-])", re.IGNORECASE
        )
        yield padrao, destino


_REGRAS = list(_compila({**VOCABULARIO, **ORTOGRAFIA, **EXPRESSOES}))


def adaptar(texto: str, extra: Mapping[str, str] | None = None) -> str:
    """Devolve ``texto`` adaptado a pt-PT.

    ``extra`` permite acrescentar substituições próprias, que têm prioridade.
    """
    regras = list(_compila(extra)) + _REGRAS if extra else _REGRAS
    for padrao, destino in regras:
        texto = padrao.sub(lambda m, d=destino: _preserva_caixa(m.group(0), d), texto)
    return texto


# Texto de arranque dado ao Whisper para o orientar para a norma europeia.
PROMPT_PT_PT = (
    "Transcrição em português de Portugal. Estou a fazer isto no telemóvel, "
    "apanhei o comboio e depois o autocarro. Ficheiro, ecrã, utilizador, equipa."
)
