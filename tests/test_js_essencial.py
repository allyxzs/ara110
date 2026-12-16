import json
import sys
import threading
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from js_essencial import core
from js_essencial.server import criar_servidor


class TestNucleo(unittest.TestCase):
    def test_tipos_e_formatacao(self):
        self.assertEqual(core.tipo_js(3), "number")
        self.assertEqual(core.tipo_js("oi"), "string")
        self.assertEqual(core.tipo_js(True), "boolean")
        self.assertEqual(core.tipo_js([1]), "array")
        self.assertEqual(core.formatar(True), "true")
        self.assertEqual(core.formatar([1, "a"]), "[1, a]")

    def test_demo_valores_conferidos(self):
        d = core.demo()
        self.assertEqual(d["total_minutos"], 160)
        r = d["resultado"]
        self.assertEqual(r["variaveis"]["anoQueVem"]["valor"], 18)
        self.assertEqual(r["variaveis"]["totalNotas"]["valor"], 24)
        self.assertEqual(r["dom"]["#titulo"]["textContent"], "Bem-vinda, Ana!")
        self.assertEqual(d, core.demo())  # determinística

    def test_const_nao_reatribui(self):
        with self.assertRaises(core.ErroJS):
            core.executar_passos([
                {"tipo": "variavel", "nome": "x", "valor": 1, "constante": True},
                {"tipo": "reatribuir", "nome": "x", "valor": 2},
            ])

    def test_referencia_desconhecida(self):
        with self.assertRaises(core.ErroJS):
            core.executar_passos([{"tipo": "console", "modelo": "oi {ninguem}"}])

    def test_funcao_e_divisao_por_zero(self):
        r = core.executar_passos([
            {"tipo": "funcao", "nome": "divide", "parametros": ["a", "b"],
             "operacao": "divide"},
            {"tipo": "chamada", "funcao": "divide", "argumentos": [1, 0],
             "guardar_em": "infinito"},
        ])
        self.assertIn("Infinity", r["trace"][1]["saida"])

    def test_lista_map_filter_push(self):
        r = core.executar_passos([
            {"tipo": "variavel", "nome": "n", "valor": [1, 2, 3, 4]},
            {"tipo": "lista", "nome": "n", "metodo": "filter-pares"},
            {"tipo": "lista", "nome": "n", "metodo": "map-dobra"},
            {"tipo": "lista", "nome": "n", "metodo": "push", "valor": 10},
        ])
        self.assertEqual(r["variaveis"]["n"]["valor"], [4, 8, 10])

    def test_entrada_invalida(self):
        with self.assertRaises(core.ErroJS):
            core.executar_passos([])
        with self.assertRaises(core.ErroJS):
            core.executar_passos([{"tipo": "variavel", "nome": "1abc", "valor": 1}])
        with self.assertRaises(core.ErroJS):
            core.executar_passos([{"tipo": "magia"}])

    def test_grafico_deterministico(self):
        g = core.grafico_svg()
        self.assertEqual(g, core.grafico_svg())
        self.assertIn("160 minutos", g)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health_pagina_demo(self):
        _, corpo = self._get("/api/health")
        d = json.loads(corpo)
        self.assertEqual((d["ok"], d["agente"], d["porta"]), (True, "ara110", 1100))
        _, html = self._get("/")
        self.assertIn("Playground", html)
        self.assertIn('id="executar"', html)
        _, corpo = self._get("/api/demo")
        self.assertTrue(json.loads(corpo)["ok"])

    def test_executar_post(self):
        dados = json.dumps({"passos": core.PASSOS_DEMO}).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/executar", data=dados,
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            d = json.loads(r.read().decode("utf-8"))
        self.assertTrue(d["ok"])
        self.assertEqual(d["resultado"]["total_passos"], 8)


if __name__ == "__main__":
    unittest.main()
