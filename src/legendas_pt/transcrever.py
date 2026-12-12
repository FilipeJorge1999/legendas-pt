"""Transcrição de áudio/vídeo com faster-whisper, com tempos por palavra."""

from __future__ import annotations

from typing import List

from .ptpt import PROMPT_PT_PT
from .segmentar import Palavra


def transcrever(
    caminho: str,
    modelo: str = "small",
    dispositivo: str = "auto",
    usar_prompt: bool = True,
) -> List[Palavra]:
    """Transcreve ``caminho`` e devolve a lista de palavras com tempos.

    O faster-whisper lê diretamente ficheiros de vídeo (usa o FFmpeg
    incluído no PyAV), por isso não é preciso extrair o áudio antes.
    """
    try:
        from faster_whisper import WhisperModel
    except ImportError as erro:  # pragma: no cover - depende da instalação
        raise SystemExit(
            "Falta o faster-whisper. Instale com: pip install 'legendas-pt[whisper]'"
        ) from erro

    tipo = "int8" if dispositivo in ("cpu", "auto") else "float16"
    whisper = WhisperModel(modelo, device=dispositivo, compute_type=tipo)
    segmentos, _info = whisper.transcribe(
        caminho,
        language="pt",
        word_timestamps=True,
        vad_filter=True,
        initial_prompt=PROMPT_PT_PT if usar_prompt else None,
    )
    palavras: List[Palavra] = []
    for seg in segmentos:
        for w in seg.words or []:
            texto = w.word.strip()
            if texto:
                palavras.append(Palavra(texto, w.start, w.end))
    return palavras
