# Sistema de Captura de Áudio Interno do PC

Sistema inteligente para capturar e gravar o áudio interno do computador com detecção automática de som e silêncio.

## Funcionalidades

- Captura o áudio interno do PC (loopback)
- **Detecção inteligente de som** - inicia gravação automaticamente quando detecta áudio
- **Detecção de silêncio** - para a gravação após período configurável sem som
- **Retomada automática** - se o som voltar durante o período de silêncio, continua gravando
- Gravação dinâmica - cada arquivo tem a duração exata do áudio capturado
- Salva arquivos WAV com timestamp
- Configurável (taxa de amostragem, limiar de detecção, tempo de silêncio, pasta de saída)
- Organização automática dos arquivos

## Requisitos

- Python 3.7+
- Bibliotecas (instaladas via requirements.txt):
  - soundcard
  - soundfile
  - numpy

## Instalação

1. Clone ou baixe o projeto
2. Instale as dependências:
```bash
pip install -r requirements.txt
```

## Uso

Execute o arquivo principal:
```bash
python main.py
```

Para parar a gravação, pressione `Ctrl+C`.

## Configurações

No arquivo [main.py](main.py), você pode ajustar:

- `OUTPUT_FOLDER`: Pasta onde os áudios serão salvos (padrão: "gravacoes")
- `SAMPLERATE`: Taxa de amostragem em Hz (padrão: 48000)
- `THRESHOLD`: Limiar de detecção de som, de 0.0 a 1.0 (padrão: 0.01)
  - Valores menores = mais sensível (detecta sons mais baixos)
  - Valores maiores = menos sensível (só detecta sons mais altos)
- `CHECK_INTERVAL`: Intervalo de verificação em segundos (padrão: 0.5)
- `SILENCE_DURATION`: Tempo de silêncio em segundos antes de parar a gravação (padrão: 5.0)

## Estrutura dos Arquivos

Os arquivos são salvos com o seguinte padrão:
```
gravacoes/
  ├── audio_20260114_102830.wav
  ├── audio_20260114_102930.wav
  └── audio_20260114_103030.wav
```

## Como Funciona

1. O sistema detecta o dispositivo de áudio de loopback (áudio interno do sistema)
2. Monitora continuamente o áudio, aguardando detecção de som
3. Quando detecta som acima do limiar configurado, **inicia a gravação**
4. Durante a gravação:
   - `.` = Som detectado (continua gravando)
   - `_` = Silêncio detectado (contando tempo de pausa)
5. Se o som parar:
   - Aguarda o tempo configurado (padrão: 5 segundos)
   - Se o som **voltar** durante a pausa: **continua gravando** no mesmo arquivo
   - Se **não voltar som**: **salva o arquivo** e volta a monitorar
6. Cada gravação é salva como um arquivo WAV com a duração exata do áudio
7. O processo continua automaticamente até ser interrompido manualmente
8. Em caso de erro, o sistema tenta reconectar após 5 segundos

### Exemplo de Uso

```
[Monitora] → [Som detectado] → [Grava: .....____...] → [Som voltou!] → [Grava: ....] → [5s silêncio] → [Salva arquivo] → [Monitora]
```

## Observações

- Os arquivos WAV podem ocupar bastante espaço em disco
- Certifique-se de ter espaço suficiente disponível
- A qualidade do áudio depende da taxa de amostragem configurada
