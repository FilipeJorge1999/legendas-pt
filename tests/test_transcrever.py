import sys
import types
from types import SimpleNamespace as NS

from legendas_pt.transcrever import transcrever


def test_transcrever_le_palavras_com_tempos(monkeypatch):
    chamadas = {}

    class ModeloFalso:
        def __init__(self, nome, device, compute_type):
            chamadas["modelo"] = (nome, device, compute_type)

        def transcribe(self, caminho, **kwargs):
            chamadas["kwargs"] = kwargs
            seg = NS(words=[NS(word=" Olá", start=0.0, end=0.4),
                            NS(word=" mundo.", start=0.4, end=0.9)])
            return iter([seg]), NS(language="pt")

    monkeypatch.setitem(sys.modules, "faster_whisper",
                        types.SimpleNamespace(WhisperModel=ModeloFalso))
    palavras = transcrever("video.mp4", modelo="tiny", dispositivo="cpu")

    assert [p.texto for p in palavras] == ["Olá", "mundo."]
    assert palavras[1].fim == 0.9
    assert chamadas["kwargs"]["language"] == "pt"
    assert chamadas["kwargs"]["word_timestamps"] is True
    assert "Portugal" in chamadas["kwargs"]["initial_prompt"]
