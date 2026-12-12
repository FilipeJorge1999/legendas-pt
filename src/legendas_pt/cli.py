"""Linha de comandos: legendas-pt video.mp4"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List, Optional

from . import __version__
from .formatos import FORMATOS
from .ptpt import adaptar
from .segmentar import Palavra, Regras, segmentar


def _carregar_extra(caminho: Optional[str]):
    if not caminho:
        return None
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def gerar(
    palavras: List[Palavra],
    formato: str = "srt",
    regras: Optional[Regras] = None,
    adaptar_pt: bool = True,
    extra=None,
) -> str:
    """Do texto com tempos ao ficheiro de legendas, sem passar pelo Whisper."""
    legendas = segmentar(palavras, regras)
    if adaptar_pt:
        for leg in legendas:
            leg.linhas = [adaptar(l, extra) for l in leg.linhas]
    return FORMATOS[formato](legendas)


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(
        prog="legendas-pt",
        description="Gera legendas em português de Portugal a partir de vídeo ou áudio.",
    )
    p.add_argument("entrada", help="ficheiro de vídeo ou áudio")
    p.add_argument("-o", "--saida", help="ficheiro de saída (por omissão, ao lado da entrada)")
    p.add_argument("-f", "--formato", choices=sorted(FORMATOS), default="srt")
    p.add_argument("-m", "--modelo", default="small",
                   help="modelo Whisper: tiny, base, small, medium, large-v3 (por omissão: small)")
    p.add_argument("--dispositivo", default="auto", help="auto, cpu ou cuda")
    p.add_argument("--max-caracteres", type=int, default=42, help="caracteres por linha")
    p.add_argument("--max-linhas", type=int, default=2, help="linhas por legenda")
    p.add_argument("--max-cps", type=float, default=17.0, help="caracteres por segundo")
    p.add_argument("--sem-adaptacao", action="store_true",
                   help="não converter vocabulário pt-BR para pt-PT")
    p.add_argument("--dicionario", help="JSON com substituições próprias {\"de\": \"para\"}")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = p.parse_args(argv)

    from .transcrever import transcrever

    palavras = transcrever(args.entrada, args.modelo, args.dispositivo)
    regras = Regras(
        max_linhas=args.max_linhas,
        max_caracteres=args.max_caracteres,
        max_cps=args.max_cps,
    )
    conteudo = gerar(
        palavras,
        args.formato,
        regras,
        adaptar_pt=not args.sem_adaptacao,
        extra=_carregar_extra(args.dicionario),
    )
    saida = Path(args.saida) if args.saida else Path(args.entrada).with_suffix(f".{args.formato}")
    saida.write_text(conteudo, encoding="utf-8")
    print(f"Legendas guardadas em {saida}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
