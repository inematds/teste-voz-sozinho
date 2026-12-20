# Rodadas medidas

Em 20/12/2026, a bancada executou o roteiro de lembrete nesta máquina Linux com GPU NVIDIA GB10, Chatterbox multilíngue e Whisper large-v3 locais. Cada subprocesso de mídia passou pela fila de GPU instalada na máquina.

| Rodada | Resultado | Correção | Consulta | Total |
|---|---:|---:|---:|---:|
| Áudio real, commit `813da67` | 1/2 | 78,43 s | 63,72 s | 142,14 s |
| Áudio real, commit `2f6cb98` | 2/2 | 226,95 s | 59,84 s | 286,79 s |

Ao ouvir a correção, o bot chamou `salvar_lembrete` uma vez, com 25/12/2026 às 12h. Na consulta, o Whisper escreveu “lembete” e o agente respondeu “Pode repetir o pedido?”. O juiz registrou a ausência da chamada de consulta e da resposta esperada. O commit `2f6cb98` cobre essa variante no agente de exemplo e no teste de regressão.

Na segunda rodada, o agente salvou o mesmo horário com uma chamada e recuperou sexta ao meio-dia. O Whisper acrescentou palavras na transcrição das falas. O resultado 2/2 confirma os trechos esperados e o estado observado no roteiro.

O ensaio sem GPU passou em duas cenas. A suíte após a correção passou em seis testes. O tempo real acima inclui a espera da fila e o processamento de cada turno. O teste usa arquivos de áudio e um agente de exemplo com memória em processo.
