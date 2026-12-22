"""Junta poses e faca, cria a respiração do parado e grava previa.html e quadros.png. Uso: python -X utf8 -B previa.py"""
import base64, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from recortar import AQUI, QW, QH, CX, CY, CW, CH
A = os.path.dirname(os.path.dirname(AQUI)); sys.path[:0] = [os.path.join(A, "ferramentas"), os.path.join(A, "icones")]
from pixels import png, folha; from tela import abrir, por
corta = lambda f: [[l[i:i + QW] for l in f] for i in range(0, len(f[0]), QW)]
faca = [[c for c in l for _ in (0, 1)] for l in abrir(f"{os.path.dirname(AQUI)}/alta/faca.png") for _ in (0, 1)]
P, N, B = (corta(abrir(f"{AQUI}/{n}.png")) for n in ("parado", "nadando", "bracada"))
# respiração: tira uma linha de pixels da arte (2 px) na barriga e desce o que está acima; nada é redesenhado
topo = min(y for y, l in enumerate(P[0]) if any(l)); corte = topo + 2 * 60
baixo = [[None] * QW] * 2 + P[0][:corte] + P[0][corte + 2:]
# ordem do nado: abre e fecha as pernas (os quadros 4 a 6 repetem 1 a 3); a braçada começa no quadro 2, porque no 1 os braços estão trocados
ANIM = {"parado": (2, [P[0], baixo], (184, 146), [0, 2]), "nadando": (8, [N[i] for i in (0, 1, 2, 5, 4, 3)], None, None), "bracada": (8, [B[i] for i in (1, 2, 3, 3)], None, None)}
def punho(q):
    """Lugar da faca: borda direita do braço da frente e meio da mão."""
    x = max(i for l in q for i, c in enumerate(l) if c); ys = [y for y, l in enumerate(q) if any(l[x - 14:x + 1])]
    return x - 31, (min(ys) + max(ys)) // 2
dados, imgs = {}, []
for n, (fps, qs, pos, sobe) in ANIM.items():
    r = []
    for i, q in enumerate(qs):
        x, y = pos if pos else punho(q); y += sobe[i] if sobe else 0; T = [[None] * (QW + 40) for _ in range(QH)]
        por(T, faca, x, y - 24); por(T, q, 0, 0); r.append(T)
    f = folha(r); png(f"{AQUI}/com-faca-{n}.png", f); imgs.append(f)
    dados[n] = {"fps": fps, "n": len(r), "img": "data:image/png;base64," + base64.b64encode(open(f"{AQUI}/com-faca-{n}.png", "rb").read()).decode()}
w = max(len(f[0]) for f in imgs); png(f"{AQUI}/quadros.png", [[c or (63, 159, 208, 255) for c in l] + [(27, 26, 51, 255)] * (w - len(l)) for f in imgs for l in f])
open(f"{AQUI}/previa.html", "w", encoding="utf-8").write("""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Mergulhador em movimento</title>
<style>body{margin:0;background:#1b1a33;color:#f9e6a6;font:16px system-ui;padding:16px}main{display:flex;flex-wrap:wrap;gap:16px}figure{margin:0}canvas{display:block;background:#3f9fd0;image-rendering:pixelated;max-width:100%}figcaption{padding:6px 0}label{display:inline-block;margin:0 16px 12px 0}</style>
<label>Velocidade <input id=v type=range min=.25 max=1.5 step=.25 value=1></label><label><input id=e type=checkbox> Água do andar 4</label><main></main><script>
const D=""" + json.dumps(dados) + """,W=""" + str(QW + 40) + ",H=" + str(QH) + """,m=document.querySelector('main'),nomes={parado:'Parado',nadando:'Nadando',bracada:'Braçada'};let t=0,a=0;
const L=[];for(const n in D){const f=document.createElement('figure'),c=document.createElement('canvas'),i=new Image;c.width=W;c.height=H;c.style.width=W*1.5+'px';i.src=D[n].img;f.append(c,Object.assign(document.createElement('figcaption'),{textContent:nomes[n]}));m.append(f);L.push([D[n],c.getContext('2d'),i])}
function q(s){t+=(s-a)/1000*v.value;a=s;for(const[d,c,i]of L){c.fillStyle=e.checked?'#142f66':'#3f9fd0';c.fillRect(0,0,W,H);c.drawImage(i,Math.floor(t*d.fps)%d.n*W,0,W,H,0,0,W,H)}requestAnimationFrame(q)}requestAnimationFrame(q)</script>""")
print({n: (d["fps"], d["n"]) for n, d in dados.items()})
