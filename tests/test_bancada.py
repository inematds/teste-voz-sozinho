import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

from bancada import AgenteExemplo, MidiaSimulada, carregar, julgar

ROTEIRO = Path("cenas/lembrete.yaml")


class TesteDeVoz(unittest.TestCase):
    def test_cli_ensaio_com_memoria_e_audios(self):
        with tempfile.TemporaryDirectory() as tmp:
            saida = Path(tmp) / "ensaio"
            processo = subprocess.run(
                [sys.executable, "bancada.py", "ensaio", str(ROTEIRO), "--saida", str(saida)],
                capture_output=True, text=True, check=True)
            self.assertIn("2/2", processo.stdout)
            dados = json.loads((saida / "resultado.json").read_text())
            self.assertEqual(dados["modo"], "simulado")
            self.assertEqual(dados["cenas"][1]["evidencia"]["memoria"]["hora"], "12:00")
            for cena in dados["cenas"]:
                for lado in ("entrada", "resposta"):
                    with wave.open(str(saida / cena["id"] / f"{lado}.wav")) as audio:
                        self.assertGreater(audio.getnframes(), 0)
            self.assertIn("<audio", (saida / "relatorio.html").read_text())

    def test_juiz_detecta_dupla_acao_e_data_errada(self):
        espera = carregar(ROTEIRO)["cenas"][0]["espera"]
        evidencia = {"chamadas": espera["chamadas"] * 2,
                     "memoria": {"data": "2026-12-21", "hora": "12:00"}}
        self.assertEqual(len(julgar(espera, evidencia, "Sexta ao meio dia.")), 2)
        self.assertEqual(julgar(espera, espera, "Sexta ao meio dia."), [])

    def test_juiz_nao_confunde_frases_parecidas(self):
        espera = carregar(ROTEIRO)["cenas"][0]["espera"]
        self.assertEqual(len(julgar(espera, espera, "Sextavada ao meio dia.")), 1)

    def test_cli_falha_com_relatorio(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            roteiro = raiz / "falha.yaml"
            roteiro.write_text(ROTEIRO.read_text().replace("2026-12-25", "2026-12-26"))
            saida = raiz / "teste"
            processo = subprocess.run(
                [sys.executable, "bancada.py", "teste", str(roteiro), "--saida", str(saida)],
                capture_output=True, text=True)
            self.assertEqual(processo.returncode, 1)
            self.assertIn("0/2", processo.stdout)
            self.assertTrue((saida / "relatorio.html").is_file())

    def test_consulta_com_variante_observada_no_whisper(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            midia = MidiaSimulada()
            agente = AgenteExemplo(midia, "2026-12-20")
            entrada, resposta = pasta / "entrada.wav", pasta / "resposta.wav"
            midia.falar("Me lembra amanhã. Não, sexta ao meio-dia.", entrada)
            agente.responder(entrada, resposta)
            midia.falar("Que dia e hora ficou o lembete?", entrada)
            evidencia = agente.responder(entrada, resposta)
            self.assertEqual(evidencia["chamadas"][0]["ferramenta"], "consultar_lembrete")
            self.assertEqual(evidencia["memoria"], {"data": "2026-12-25", "hora": "12:00"})

    def test_ids_duplicados_barrados(self):
        with tempfile.TemporaryDirectory() as tmp:
            roteiro = Path(tmp) / "roteiro.yaml"
            roteiro.write_text(ROTEIRO.read_text().replace("id: memoria", "id: correcao"))
            with self.assertRaisesRegex(ValueError, "repetido"):
                carregar(roteiro)


if __name__ == "__main__":
    unittest.main()
