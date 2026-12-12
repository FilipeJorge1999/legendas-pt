"""Exportação de legendas para SRT e WebVTT."""

from __future__ import annotations

from typing import Iterable

from .segmentar import Legenda


def _tempo(segundos: float, separador: str) -> str:
    ms_total = max(0, int(round(segundos * 1000)))
    h, resto = divmod(ms_total, 3_600_000)
    m, resto = divmod(resto, 60_000)
    s, ms = divmod(resto, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{separador}{ms:03d}"


def para_srt(legendas: Iterable[Legenda]) -> str:
    blocos = []
    for i, leg in enumerate(legendas, start=1):
        blocos.append(
            f"{i}\n{_tempo(leg.inicio, ',')} --> {_tempo(leg.fim, ',')}\n{leg.texto}\n"
        )
    return "\n".join(blocos)


def para_vtt(legendas: Iterable[Legenda]) -> str:
    blocos = ["WEBVTT\n"]
    for leg in legendas:
        blocos.append(f"{_tempo(leg.inicio, '.')} --> {_tempo(leg.fim, '.')}\n{leg.texto}\n")
    return "\n".join(blocos)


FORMATOS = {"srt": para_srt, "vtt": para_vtt}
