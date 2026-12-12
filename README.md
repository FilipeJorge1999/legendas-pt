# legendas-pt

Legendas automáticas em **português de Portugal**, a partir de qualquer vídeo ou áudio.

A maioria das ferramentas de legendagem automática trata o português como se fosse só o do Brasil. O resultado são legendas com "ônibus", "celular" e "arquivo" em vídeos gravados em Lisboa ou no Porto. O `legendas-pt` usa o [Whisper](https://github.com/SYSTRAN/faster-whisper) para transcrever e depois:

- **adapta o texto à norma europeia** (autocarro, telemóvel, ficheiro, prémio, económico…);
- **divide as legendas segundo regras de legendagem profissional**: até 2 linhas, até 42 caracteres por linha, velocidade de leitura de 17 caracteres por segundo, sem sobreposições;
- **exporta SRT ou VTT**, prontos para o YouTube, o Premiere, o DaVinci Resolve ou o CapCut.

Tudo corre no seu computador: sem contas, sem envio de vídeos para servidores, sem custos.

## Instalação

```bash
pip install "legendas-pt[whisper] @ git+https://github.com/FilipeJorge1999/legendas-pt"
```

## Utilização

```bash
legendas-pt video.mp4                 # cria video.srt
legendas-pt video.mp4 -f vtt          # cria video.vtt
legendas-pt video.mp4 -m medium       # modelo maior, mais preciso e mais lento
legendas-pt video.mp4 --max-caracteres 32 --max-linhas 1   # formato vertical (Shorts, Reels, TikTok)
```

### Dicionário próprio

Para nomes, marcas ou termos que o Whisper erra sempre, crie um JSON:

```json
{ "Vasco da Gamma": "Vasco da Gama", "porto": "Porto" }
```

```bash
legendas-pt video.mp4 --dicionario meu-dicionario.json
```

### Em Python

```python
from legendas_pt import adaptar

adaptar("Peguei o ônibus e esqueci o celular.")
# 'Peguei o autocarro e esqueci o telemóvel.'
```

## Opções

| Opção | Por omissão | Descrição |
|---|---|---|
| `-f`, `--formato` | `srt` | `srt` ou `vtt` |
| `-m`, `--modelo` | `small` | `tiny`, `base`, `small`, `medium`, `large-v3` |
| `--dispositivo` | `auto` | `auto`, `cpu` ou `cuda` |
| `--max-caracteres` | `42` | caracteres por linha |
| `--max-linhas` | `2` | linhas por legenda |
| `--max-cps` | `17` | caracteres por segundo |
| `--sem-adaptacao` | — | mantém o texto tal como o Whisper o deu |
| `--dicionario` | — | JSON com substituições próprias |

## Limitações

A adaptação é feita palavra a palavra e é conservadora de propósito: só converte termos que quase nunca se usam em Portugal. Construções como "estou fazendo" → "estou a fazer" ou "você" → tratamento europeu dependem do contexto e ainda não são convertidas. Reveja sempre as legendas antes de publicar.

## Contribuir

Contribuições são muito bem-vindas, sobretudo:

- novos pares de vocabulário pt-BR → pt-PT (em `src/legendas_pt/ptpt.py`), com um teste;
- exemplos de erros reais de transcrição com sotaques portugueses (abra uma issue);
- suporte para mais formatos (ASS, TTML).

```bash
pip install -e ".[dev]"
pytest
```

## Licença

MIT

---

*English: `legendas-pt` generates subtitles in European Portuguese (pt-PT) using Whisper, converting Brazilian vocabulary and spelling to the European norm and splitting cues by professional subtitling rules. Exports SRT and VTT.*
