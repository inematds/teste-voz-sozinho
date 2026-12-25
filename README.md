# Teste de voz que roda sem você

[![Teste de voz que roda sem você](guia/assets/banner.jpg)](https://inematds.github.io/teste-voz-sozinho/guia/)

[Português](README.md) · [English](README.en.md) · [Español](README.es.md)

## O que é

Uma bancada para quem cria bots de voz e precisa repetir uma conversa depois de cada mudança. O kit fala o roteiro, passa o áudio ao agente, transcreve a resposta e compara a fala, as chamadas de ferramentas e a memória com resultados esperados. Você abre um relatório com as duas pontas do áudio e o motivo de cada falha. O modo simulado usa Python e arquivos locais. O modo real usa uma instalação existente do inemavox, que gera fala e transforma áudio em texto.

**Três visões** · [Roadmap no guia](https://inematds.github.io/teste-voz-sozinho/guia/) · [Playbook de construção](PLAYBOOK.md) · Kit neste repositório.

## Quanto custa

O guia e o kit são gratuitos, e o ensaio roda no seu computador sem cobrança por uso. O teste com voz real também roda nele, mas exige placa gráfica, inemavox e modelos já baixados. Você só paga à parte se o seu bot usar serviço pago ou se quiser usar uma IA por assinatura.

- **🧠 IA:** Opcional: monta a bancada ou adapta seu bot com os pedidos do playbook, no Claude Code ou Codex. Isso gasta o limite do seu plano.
- **⚙️ Programa, sem IA:** Ensaio, comparação e relatório rodam sem IA. No modo real, a voz e a transcrição usam modelos de IA locais, sem gastar assinatura.
- **🔌 Serviço externo:** A bancada não chama API paga. Se o bot que você conectar usar um serviço externo, ele pode cobrar por uso. Confira o preço no site oficial.

## O que vem no kit

Este kit serve para repetir a mesma conversa com o seu bot de voz a cada mudança e ver se ele guardou a informação certa. Para isso, você recebe:

**As peças principais**

- **[Bancada de teste](bancada.py)**: passa cada fala ao bot, em arquivo de áudio, e compara ações, memória e resposta com o que você esperava.
- **[Modo ensaio, sem placa gráfica](bancada.py)**: simula a conversa com áudios em silêncio e textos prontos, para você conhecer o fluxo antes de usar voz.
- **[Modo com áudio real](bancada.py)**: usa o inemavox já instalado no computador para gerar a fala e transformar a resposta do bot em texto.
- **[Relatório de cada rodada](bancada.py)**: mostra cena por cena se passou ou falhou, com o motivo, a transcrição, o tempo e os dois áudios para ouvir.
- **[Conexão com o seu bot](bancada.py)**: chama, no modo real, um programa seu que leva o áudio ao bot e devolve a resposta, as ações e a memória.
- **[Roteiro de lembrete](cenas/lembrete.yaml)**: traz uma conversa de duas falas, com uma correção de data e o resultado esperado, para copiar e adaptar.

**O que vem junto**

- **[Bot de exemplo](bancada.py)**: responde ao roteiro de lembrete com regras fixas, para você testar a bancada antes de ligar o seu bot.
- **[Playbook de construção](PLAYBOOK.md)**: ensina a montar a bancada desde a pasta vazia, com dois pedidos prontos para copiar na sua IA.
- **[Testes automáticos](tests/test_bancada.py)**: conferem se a bancada acusa data errada, ação repetida e cenas com nome duplicado, sem placa gráfica.
- **[Rodadas medidas](MEDICAO.md)**: mostra o resultado e o tempo de duas rodadas com áudio real, incluindo a que falhou e o que foi corrigido.

## O processo, do início ao fim

1. 🧠 Clone o repositório e instale PyYAML em um ambiente virtual.

   ```bash
   git clone https://github.com/inematds/teste-voz-sozinho.git
   cd teste-voz-sozinho
   python3 -m venv .venv
   . .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

2. ⚙️ Rode os testes e o ensaio sem GPU.

   ```bash
   python -m unittest -v
   python bancada.py ensaio cenas/lembrete.yaml --saida rodadas/ensaio
   ```

   O ensaio de exemplo produz 2/2. Abra `rodadas/ensaio/relatorio.html`. Os WAVs simulados são silêncio e a transcrição vem de textos de teste.

3. 🧠 Edite uma cópia de [cenas/lembrete.yaml](cenas/lembrete.yaml). Mantenha os IDs exclusivos e use datas como texto entre aspas. A data base da cena fica fixa para o resultado ser repetível. Para conferir outro agente, preencha o gabarito com o registro que esse agente produz de fato.

4. ⚙️ Para usar áudio real, prepare o [inemavox](https://github.com/inematds/inemavox), o ambiente Python do Chatterbox e os arquivos dos modelos já baixados. Confira no seu ambiente qual interpretador inclui Chatterbox e Whisper. O modo real chama os dois processos localmente. Na máquina INEMA, acrescente a opção `--fila-gpu ~/projetos/wifi/scripts/fila-vaga` para respeitar a vez de cada tarefa da placa gráfica.

   ```bash
   python bancada.py teste cenas/lembrete.yaml --saida rodadas/real --real \
     --inemavox ~/projetos/inemavox \
     --python-vox ~/miniconda3/envs/chatterbox/bin/python3 \
     --whisper ~/.cache/whisper/large-v3.pt
   ```

   Abra o relatório local e ouça entrada e resposta. O JSON guarda as transcrições, as chamadas, a memória, o gabarito e os tempos. A saída é 0 quando tudo passa, 1 quando há falha de cena e 2 quando a configuração é inválida. Use uma pasta de saída nova em cada rodada.

## Conectar seu agente

Acrescente `--agent-cmd /caminho/do/adaptador argumento` no fim do comando real. A bancada executa o programa diretamente. A cada turno o programa lê um JSON na entrada padrão com `entrada` e `resposta` (caminhos absolutos de WAV), `sessao` (pasta exclusiva da rodada) e `hoje` (data ISO de referência). O adaptador consome a entrada em áudio, grava a resposta no caminho informado e escreve um único objeto JSON na saída padrão:

```json
{"chamadas":[{"ferramenta":"salvar_lembrete","argumentos":{"data":"2026-12-25","hora":"12:00"}}],"memoria":{"data":"2026-12-25","hora":"12:00"}}
```

A coleta precisa vir das chamadas executadas e da memória real do agente. Use a pasta de sessão para manter estado entre turnos. Logs vão para a saída de erro. Prefira ferramentas e dados de teste ao conectar um sistema. O adaptador é um programa escolhido por você, com as permissões do processo que o inicia.

## Alcance

O exemplo entende o roteiro de lembrete em português e usa memória em processo. As verificações comparam as chamadas na ordem em que ocorreram, o conteúdo da memória e trechos da transcrição. Chamadas extras, dados divergentes ou trechos ausentes reprovam a cena. O áudio entra por arquivo, o que deixa fora desta bancada eco, microfone, telefonia, latência de rede e interrupções em tempo real. A transcrição automática pode divergir do áudio, por isso ambos ficam no relatório. O modo ensaio repete o mesmo fluxo e serve para revisar uma demonstração antes da gravação.
