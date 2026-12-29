"""Prepara a cópia do jogo que vai dentro do APK e do EXE (para jogar sem internet).

Uso: python3 apps/empacota.py <pasta com a cópia de resources/>

- põe as imagens de tex/ dentro de js/texturas.js: aberto de um arquivo do aparelho, o WebView do Android não deixa o
  WebGL ler imagens soltas, e a água ficaria preta;
- tira o "?v=" dos scripts, que só serve para o cache do site.
"""
import base64, pathlib, re, shutil, sys

www = pathlib.Path(sys.argv[1])
texs = sorted((www / 'tex').glob('*.webp'))
jogo = (www / 'js/jogo.js').read_text(encoding='utf-8')
usadas = set(re.findall(r"'(tex/[\w.-]+)'", jogo))
faltam = usadas - {'tex/' + t.name for t in texs}
if faltam or not usadas:
    sys.exit(f'imagens que o jogo pede e não achei: {sorted(faltam)}')
linhas = ',\n'.join(f"'tex/{t.name}':'data:image/webp;base64,{base64.b64encode(t.read_bytes()).decode()}'" for t in texs)
(www / 'js/texturas.js').write_text('window.TEXTURAS={' + linhas + '};\n', encoding='utf-8')
pagina = www / 'index.html'
html = re.sub(r'(<script src="js/[\w.]+)\?v=[^"]*"', r'\1"', pagina.read_text(encoding='utf-8'))
alvo = '<script src="js/jogo.js"></script>'
if html.count(alvo) != 1:
    sys.exit('não achei o jogo.js no index.html')
pagina.write_text(html.replace(alvo, '<script src="js/texturas.js"></script>\n' + alvo), encoding='utf-8')
shutil.rmtree(www / 'tex')
print(f'{len(texs)} imagens dentro de js/texturas.js')
