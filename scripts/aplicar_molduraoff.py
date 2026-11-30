"""Aplica (ou confere) o bloco sankhya-bi-molduraoff em componentes HTML5 de BI do Sankhya.

Uso:
    python aplicar_molduraoff.py ARQUIVO [ARQUIVO ...]            # insere ou atualiza
    python aplicar_molduraoff.py --conferir ARQUIVO [ARQUIVO ...]  # só relata; sai 1 se faltar/desatualizado
    python aplicar_molduraoff.py --sem-css ARQUIVO                 # só o JS, sem a barra de rolagem

O bloco vai entre marcadores HTML, então reaplicar substitui a versão antiga em vez de duplicar.
A codificação e a quebra de linha do arquivo são preservadas (JSP do Sankhya costuma ser ISO-8859-1).
"""
import argparse
import re
import sys
from pathlib import Path

PASTA_ASSETS = Path(__file__).resolve().parent.parent / "assets"
MARCA_JS = "sankhya-bi-molduraoff"
MARCA_CSS = "sankhya-bi-molduraoff-css"
# Restos de versões parciais antigas do snippet, fora dos marcadores.
PADROES_LEGADOS = ("chartConfigButton", "DashWindow-TopBar-Title", "VCompactBar", "Info-panelTelaPersonalizada")


def ler_versao(texto_asset):
    achado = re.search(r"@versao\s+([\w.]+)", texto_asset)
    if not achado:
        raise ValueError("asset sem @versao")
    return achado.group(1)


def ler_arquivo(caminho):
    bruto = caminho.read_bytes()
    for codificacao in ("utf-8", "cp1252", "latin-1"):
        try:
            return bruto.decode(codificacao), codificacao
        except UnicodeDecodeError:
            continue
    raise ValueError(f"codificação não reconhecida: {caminho}")


def bloco(marca, versao, abre, conteudo, fecha, nl):
    corpo = conteudo.strip().replace("\n", nl)
    return f"<!-- {marca}:inicio v{versao} -->{nl}{abre}{nl}{corpo}{nl}{fecha}{nl}<!-- {marca}:fim -->"


def regex_bloco(marca):
    return re.compile(r"<!-- " + re.escape(marca) + r":inicio v([\w.]+) -->.*?<!-- " + re.escape(marca) + r":fim -->", re.S)


def versao_instalada(texto, marca):
    achado = regex_bloco(marca).search(texto)
    return achado.group(1) if achado else None


def linhas_legadas(texto):
    sem_blocos = regex_bloco(MARCA_CSS).sub("", regex_bloco(MARCA_JS).sub("", texto))
    return [n for n, linha in enumerate(sem_blocos.splitlines(), 1) if any(p in linha for p in PADROES_LEGADOS)]


def inserir_antes(texto, etiqueta, novo, nl, ultima):
    achados = [m.start() for m in re.finditer(re.escape(etiqueta), texto, re.I)]
    if not achados:
        return None
    pos = achados[-1] if ultima else achados[0]
    return texto[:pos] + novo + nl + texto[pos:]


def aplicar_bloco(texto, marca, novo, etiqueta, ultima, nl):
    if regex_bloco(marca).search(texto):
        return regex_bloco(marca).sub(lambda _: novo, texto, count=1)
    inserido = inserir_antes(texto, etiqueta, novo, nl, ultima)
    if inserido is not None:
        return inserido
    return texto.rstrip() + nl + novo + nl


def aplicar(texto, js, css, com_css):
    nl = "\r\n" if "\r\n" in texto else "\n"
    novo_js = bloco(MARCA_JS, ler_versao(js), "<script>", js, "</script>", nl)
    texto = aplicar_bloco(texto, MARCA_JS, novo_js, "</body>", True, nl)
    if com_css:
        novo_css = bloco(MARCA_CSS, ler_versao(css), "<style>", css, "</style>", nl)
        # Sem </head>, o <style> vai logo antes do bloco JS (style no body também vale).
        etiqueta = "</head>" if re.search(r"</head>", texto, re.I) else f"<!-- {MARCA_JS}:inicio"
        texto = aplicar_bloco(texto, MARCA_CSS, novo_css, etiqueta, False, nl)
    return texto


def conferir(caminho, versao_js):
    texto, _ = ler_arquivo(caminho)
    instalada = versao_instalada(texto, MARCA_JS)
    legadas = linhas_legadas(texto)
    if instalada is None:
        situacao = "FALTA"
    elif instalada != versao_js:
        situacao = f"DESATUALIZADO (v{instalada} -> v{versao_js})"
    else:
        situacao = f"OK v{instalada}"
    aviso = f" | snippet antigo nas linhas {legadas}: remova à mão" if legadas else ""
    print(f"{situacao}: {caminho}{aviso}")
    return situacao.startswith("OK") and not legadas


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("arquivos", nargs="+", type=Path)
    parser.add_argument("--conferir", action="store_true", help="só relata, não altera")
    parser.add_argument("--sem-css", action="store_true", help="não insere a barra de rolagem fina")
    args = parser.parse_args(argv)

    js = (PASTA_ASSETS / "molduraoff.js").read_text(encoding="utf-8")
    css = (PASTA_ASSETS / "molduraoff.css").read_text(encoding="utf-8")
    tudo_ok = True
    for caminho in args.arquivos:
        if not caminho.is_file():
            print(f"NÃO ENCONTRADO: {caminho}")
            tudo_ok = False
            continue
        if not args.conferir:
            texto, codificacao = ler_arquivo(caminho)
            novo = aplicar(texto, js, css, not args.sem_css)
            if novo != texto:
                caminho.write_bytes(novo.encode(codificacao))
        tudo_ok = conferir(caminho, ler_versao(js)) and tudo_ok
    return 0 if tudo_ok else 1


if __name__ == "__main__":
    sys.exit(main())
