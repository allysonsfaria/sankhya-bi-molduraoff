"""Testes do aplicar_molduraoff.py. Rodar: python -m unittest scripts/test_aplicar_molduraoff.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aplicar_molduraoff as alvo  # noqa: E402

JSP = (
    '<%@ page contentType="text/html; charset=ISO-8859-1" pageEncoding="ISO-8859-1" %>\r\n'
    '<html><head><title>Ação</title></head>\r\n<body><snk:load/>\r\n<div>conteúdo</div>\r\n</body></html>\r\n'
)


class TestAplicar(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.pasta.name) / "componente.jsp"
        self.arquivo.write_bytes(JSP.encode("latin-1"))

    def tearDown(self):
        self.pasta.cleanup()

    def test_insere_js_antes_do_body_e_css_antes_do_head(self):
        self.assertEqual(alvo.main([str(self.arquivo)]), 0)
        texto = self.arquivo.read_bytes().decode("latin-1")
        self.assertLess(texto.index("sankhya-bi-molduraoff-css:inicio"), texto.index("</head>"))
        self.assertLess(texto.index("sankhya-bi-molduraoff:inicio"), texto.index("</body>"))
        self.assertIn("conteúdo", texto)

    def test_preserva_latin1_e_crlf(self):
        alvo.main([str(self.arquivo)])
        bruto = self.arquivo.read_bytes()
        self.assertIn("Ação".encode("latin-1"), bruto)
        self.assertNotIn(b"\n", bruto.replace(b"\r\n", b""))

    def test_reaplicar_nao_duplica(self):
        alvo.main([str(self.arquivo)])
        primeira = self.arquivo.read_bytes()
        alvo.main([str(self.arquivo)])
        self.assertEqual(primeira, self.arquivo.read_bytes())
        self.assertEqual(primeira.count(b"sankhya-bi-molduraoff:inicio"), 1)

    def test_atualiza_versao_antiga(self):
        antigo = JSP.replace("</body>", "<!-- sankhya-bi-molduraoff:inicio v0.1 -->\r\n<script>velho()</script>\r\n<!-- sankhya-bi-molduraoff:fim -->\r\n</body>")
        self.arquivo.write_bytes(antigo.encode("latin-1"))
        alvo.main([str(self.arquivo)])
        texto = self.arquivo.read_bytes().decode("latin-1")
        self.assertNotIn("velho()", texto)
        versao = alvo.ler_versao((alvo.PASTA_ASSETS / "molduraoff.js").read_text(encoding="utf-8"))
        self.assertIn(f"sankhya-bi-molduraoff:inicio v{versao}", texto)

    def test_conferir_falha_sem_bloco_e_nao_altera(self):
        self.assertEqual(alvo.main(["--conferir", str(self.arquivo)]), 1)
        self.assertEqual(self.arquivo.read_bytes(), JSP.encode("latin-1"))

    def test_snippet_legado_faz_conferir_falhar(self):
        legado = JSP.replace("</body>", "<script>x.querySelector('.gwt-Button.chartConfigButton')</script>\r\n</body>")
        self.arquivo.write_bytes(legado.encode("latin-1"))
        self.assertEqual(alvo.main([str(self.arquivo)]), 1)

    def test_html_sem_head_nem_body(self):
        self.arquivo.write_text("<div>só fragmento</div>\n", encoding="utf-8")
        self.assertEqual(alvo.main([str(self.arquivo)]), 0)
        texto = self.arquivo.read_text(encoding="utf-8")
        self.assertLess(texto.index("molduraoff-css:inicio"), texto.index("sankhya-bi-molduraoff:inicio"))

    def test_sem_css(self):
        alvo.main(["--sem-css", str(self.arquivo)])
        self.assertNotIn(b"molduraoff-css", self.arquivo.read_bytes())


class TestAssets(unittest.TestCase):
    def test_js_aplica_nos_vizinhos_as_mesmas_regras_do_css(self):
        css = (alvo.PASTA_ASSETS / "molduraoff.css").read_text(encoding="utf-8")
        js = (alvo.PASTA_ASSETS / "molduraoff.js").read_text(encoding="utf-8")
        regras = [linha for linha in css.splitlines() if linha and not linha.startswith(("/*", " *"))]
        self.assertTrue(regras)
        for regra in regras:
            self.assertIn(regra, js)
        self.assertEqual(alvo.ler_versao(css), alvo.ler_versao(js))


if __name__ == "__main__":
    unittest.main()
