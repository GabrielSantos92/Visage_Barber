"""Base dos diagramas do Visage Barber (modo claro).

Cada diagrama e montado em coordenadas fixas (px) e vira um HTML com caixas
posicionadas e uma camada SVG para as linhas. O Chrome headless tira o print
em escala 2x e grava o PNG.

Visual: o mesmo do diagrama de componentes do projeto (caixas com estereotipo
«...» em verde, icone no canto, linhas tracejadas de dependencia), em modo claro.
"""
import html as _html
import os
import subprocess
import tempfile

CHROME_CANDIDATOS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

# Paleta (modo claro)
VERDE = "#4d7c0f"        # texto de estereotipo e destaques
VERDE_LINHA = "#65a30d"  # icones, interfaces, bordas em destaque
VERDE_FUNDO = "#f4fbe6"
TEXTO = "#171717"
TEXTO_2 = "#525252"
BORDA = "#cfcfcf"
BORDA_FORTE = "#8a8a8a"
LINHA = "#6b6b6b"
FUNDO_CONT = "#f6f6f4"

PASTA_SAIDA = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

CSS = f"""
*{{box-sizing:border-box}}
body{{margin:0;background:#fff;font-family:'Segoe UI',Arial,sans-serif;color:{TEXTO}}}
.c{{position:absolute;z-index:2}}
.cont{{z-index:0!important}}
.lbl{{z-index:3}}
.svgf{{z-index:1!important}}
.svgt{{z-index:4!important}}
.cont{{border:1.5px solid {BORDA_FORTE};border-radius:10px;background:{FUNDO_CONT}}}
.cont>.ct{{position:absolute;left:14px;top:8px;font-size:13px;font-weight:700;white-space:nowrap}}
.st{{color:{VERDE};font-weight:700}}
.stm{{color:{TEXTO_2};font-weight:600;font-size:10px}}
.card{{background:#fff;border:1px solid {BORDA};border-radius:7px;padding:8px 12px}}
.card.hl{{border:2px solid {VERDE_LINHA};background:{VERDE_FUNDO}}}
.card.ext{{background:#fafafa}}
.card .t{{font-size:12.5px;font-weight:700;line-height:1.25}}
.card .s{{font-size:10.5px;color:{TEXTO_2};margin-top:3px;line-height:1.3}}
.card .sto{{font-size:10px;color:{VERDE};font-weight:700;margin-bottom:2px}}
.ico{{position:absolute;right:8px;top:8px}}
.lbl{{position:absolute;font-size:11px;color:{TEXTO};white-space:nowrap;background:rgba(255,255,255,.92);padding:0 3px;line-height:1.3}}
.lbl.v{{color:{VERDE};font-weight:700}}
.lbl.i{{font-style:italic;color:{TEXTO_2}}}
.titulo{{position:absolute;left:0;right:0;font-size:20px;font-weight:700;text-align:center}}
.leg{{background:#fff;border:1px solid {BORDA};border-radius:7px;padding:8px 12px;font-size:11px}}
.leg .lt{{font-weight:700;font-size:12px;margin-bottom:4px}}
.leg .li{{display:flex;align-items:center;gap:8px;margin-top:3px;white-space:nowrap}}
.mono{{font-family:Consolas,'Cascadia Mono',monospace}}
"""

ICONE_COMPONENTE = f"""<svg class="ico" width="18" height="16" viewBox="0 0 18 16"><rect x="4" y="1" width="13" height="14" rx="1.5" fill="none" stroke="{VERDE_LINHA}" stroke-width="1.6"/><rect x="1" y="4" width="6" height="3" fill="#fff" stroke="{VERDE_LINHA}" stroke-width="1.4"/><rect x="1" y="9" width="6" height="3" fill="#fff" stroke="{VERDE_LINHA}" stroke-width="1.4"/></svg>"""


def esc(t):
    return _html.escape(str(t))


class Diagrama:
    def __init__(self, nome, largura, altura, titulo=None):
        self.nome = nome
        self.w = largura
        self.h = altura
        self.partes = []      # html das caixas (na ordem)
        self.svg_fundo = []   # svg desenhado ATRAS das caixas
        self.svg = []         # svg desenhado NA FRENTE das caixas
        self.caixas = {}
        if titulo:
            self.partes.append(f'<div class="titulo" style="top:14px">{esc(titulo)}</div>')

    # ---------------------------------------------------------- caixas
    def registrar(self, id_, x, y, w, h):
        if id_:
            self.caixas[id_] = (x, y, w, h)

    def div(self, id_, x, y, w, h, conteudo, cls="", estilo=""):
        self.registrar(id_, x, y, w, h)
        self.partes.append(
            f'<div class="c {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{estilo}">{conteudo}</div>')

    def container(self, id_, x, y, w, h, estereotipo, titulo, destaque=False):
        borda = f"border-color:{VERDE_LINHA};" if destaque else ""
        ct = f'<div class="ct"><span class="st">«{esc(estereotipo)}»</span>&nbsp; {esc(titulo)}</div>' if estereotipo else f'<div class="ct">{esc(titulo)}</div>'
        self.div(id_, x, y, w, h, ct, "cont", borda)

    def card(self, id_, x, y, w, h, titulo, sub="", estereotipo=None, destaque=False, externo=False, icone=True):
        cls = "card" + (" hl" if destaque else "") + (" ext" if externo else "")
        sto = f'<div class="sto">«{esc(estereotipo)}»</div>' if estereotipo else ""
        s = f'<div class="s">{sub}</div>' if sub else ""
        ico = ICONE_COMPONENTE if icone else ""
        self.div(id_, x, y, w, h, f'{ico}{sto}<div class="t" style="padding-right:18px">{esc(titulo)}</div>{s}', cls)

    def texto(self, x, y, t, cls="", estilo=""):
        self.partes.append(f'<div class="lbl {cls}" style="left:{x}px;top:{y}px;{estilo}">{t}</div>')

    def html(self, trecho):
        self.partes.append(trecho)

    # ---------------------------------------------------------- geometria
    def ponto(self, id_, lado, t=0.5):
        x, y, w, h = self.caixas[id_]
        if lado == "t":
            return (x + w * t, y)
        if lado == "b":
            return (x + w * t, y + h)
        if lado == "l":
            return (x, y + h * t)
        if lado == "r":
            return (x + w, y + h * t)
        if lado == "c":
            return (x + w / 2, y + h / 2)
        raise ValueError(lado)

    def rota(self, a, la, b, lb, ta=0.5, tb=0.5, via=None, meio=0.5):
        """Rota ortogonal entre dois lados de caixas."""
        p1 = self.ponto(a, la, ta)
        p2 = self.ponto(b, lb, tb)
        if via:
            return [p1, *via, p2]
        horiz = {"l", "r"}
        if la in horiz and lb in horiz:
            mx = p1[0] + (p2[0] - p1[0]) * meio
            return [p1, (mx, p1[1]), (mx, p2[1]), p2]
        if la not in horiz and lb not in horiz:
            my = p1[1] + (p2[1] - p1[1]) * meio
            return [p1, (p1[0], my), (p2[0], my), p2]
        if la in horiz:
            return [p1, (p2[0], p1[1]), p2]
        return [p1, (p1[0], p2[1]), p2]

    # ---------------------------------------------------------- linhas
    def linha(self, pts, tracejada=False, fim=None, inicio=None, cor=LINHA, largura=1.4, atras=True, rotulo=None,
              pos_rotulo=None, cls_rotulo="", arredondar=True):
        pts = [(round(x, 1), round(y, 1)) for x, y in pts]
        # remove pontos repetidos
        limpos = [pts[0]]
        for p in pts[1:]:
            if p != limpos[-1]:
                limpos.append(p)
        pts = limpos
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        dash = ' stroke-dasharray="6,4"' if tracejada else ""
        mk = ""
        if fim:
            mk += f' marker-end="url(#m-{fim})"'
        if inicio:
            mk += f' marker-start="url(#m-{inicio})"'
        alvo = self.svg_fundo if atras else self.svg
        alvo.append(f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="{largura}"{dash}{mk} stroke-linejoin="round"/>')
        if rotulo:
            if pos_rotulo is None:
                # meio do segmento mais longo
                melhor, mp = -1, pts[0]
                for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                    c = abs(x2 - x1) + abs(y2 - y1)
                    if c > melhor:
                        melhor, mp = c, ((x1 + x2) / 2, (y1 + y2) / 2)
                pos_rotulo = (mp[0], mp[1] - 9)
            self.partes.append(
                f'<div class="lbl {cls_rotulo}" style="left:{pos_rotulo[0]}px;top:{pos_rotulo[1]}px;transform:translate(-50%,-50%)">{rotulo}</div>')
        return pts

    def con(self, a, la, b, lb, ta=0.5, tb=0.5, via=None, meio=0.5, **kw):
        return self.linha(self.rota(a, la, b, lb, ta, tb, via, meio), **kw)

    def svg_extra(self, trecho, atras=False):
        (self.svg_fundo if atras else self.svg).append(trecho)

    # ---------------------------------------------------------- saida
    def _marcadores(self):
        c = LINHA
        return f"""<defs>
<marker id="m-seta" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M1,1 L11,6 L1,11" fill="none" stroke="{c}" stroke-width="1.5"/></marker>
<marker id="m-cheia" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,1 L11,6 L0,11 z" fill="#3f3f3f"/></marker>
<marker id="m-tri" viewBox="0 0 16 16" refX="15" refY="8" markerWidth="16" markerHeight="16" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M1,1 L15,8 L1,15 z" fill="#fff" stroke="#3f3f3f" stroke-width="1.4"/></marker>
<marker id="m-losango" viewBox="0 0 20 12" refX="19" refY="6" markerWidth="20" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M1,6 L10,1 L19,6 L10,11 z" fill="#3f3f3f"/></marker>
<marker id="m-losango-vazio" viewBox="0 0 20 12" refX="19" refY="6" markerWidth="20" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M1,6 L10,1 L19,6 L10,11 z" fill="#fff" stroke="#3f3f3f" stroke-width="1.3"/></marker>
<marker id="m-um" viewBox="0 0 20 16" refX="19" refY="8" markerWidth="20" markerHeight="16" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M7,2 L7,14 M12,2 L12,14" stroke="{c}" stroke-width="1.5"/></marker>
<marker id="m-zero-um" viewBox="0 0 22 16" refX="21" refY="8" markerWidth="22" markerHeight="16" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><circle cx="7" cy="8" r="4" fill="#fff" stroke="{c}" stroke-width="1.4"/><path d="M15,2 L15,14" stroke="{c}" stroke-width="1.5"/></marker>
<marker id="m-muitos" viewBox="0 0 20 16" refX="19" refY="8" markerWidth="20" markerHeight="16" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M7,2 L7,14 M7,8 L19,1 M7,8 L19,15 M7,8 L19,8" fill="none" stroke="{c}" stroke-width="1.5"/></marker>
<marker id="m-zero-muitos" viewBox="0 0 24 16" refX="23" refY="8" markerWidth="24" markerHeight="16" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><circle cx="6" cy="8" r="4" fill="#fff" stroke="{c}" stroke-width="1.4"/><path d="M11,8 L23,1 M11,8 L23,15 M11,8 L23,8" fill="none" stroke="{c}" stroke-width="1.5"/></marker>
</defs>"""

    def gerar_html(self):
        svg_fundo = f'<svg class="c svgf" style="left:0;top:0" width="{self.w}" height="{self.h}">{self._marcadores()}{"".join(self.svg_fundo)}</svg>'
        svg_frente = f'<svg class="c svgt" style="left:0;top:0;pointer-events:none" width="{self.w}" height="{self.h}">{self._marcadores()}{"".join(self.svg)}</svg>'
        corpo = "".join(self.partes)
        return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
                f'<body style="width:{self.w}px;height:{self.h}px;position:relative;overflow:hidden">'
                f'{svg_fundo}{corpo}{svg_frente}</body></html>')

    def salvar(self, escala=2):
        os.makedirs(PASTA_SAIDA, exist_ok=True)
        pasta_html = os.path.join(os.path.dirname(__file__), "html")
        os.makedirs(pasta_html, exist_ok=True)
        caminho_html = os.path.join(pasta_html, self.nome + ".html")
        with open(caminho_html, "w", encoding="utf-8") as f:
            f.write(self.gerar_html())
        png = os.path.join(PASTA_SAIDA, self.nome + ".png")
        chrome = next(c for c in CHROME_CANDIDATOS if os.path.exists(c))
        perfil = tempfile.mkdtemp(prefix="vb-diag-")
        subprocess.run([
            chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            f"--user-data-dir={perfil}", f"--force-device-scale-factor={escala}",
            f"--window-size={self.w},{self.h}", f"--screenshot={png}",
            "file:///" + caminho_html.replace("\\", "/"),
        ], check=True, capture_output=True, timeout=120)
        print("ok", os.path.basename(png))
        return png


def legenda(d, x, y, itens, titulo="Legenda", largura=None):
    """itens: lista de (svg_icone_html, texto)."""
    linhas = "".join(f'<div class="li">{ic}<span>{esc(t)}</span></div>' for ic, t in itens)
    h = 30 + 21 * len(itens)
    w = largura or 230
    d.div(None, x, y, w, h, f'<div class="lt">{esc(titulo)}</div>{linhas}', "leg")


def ic_linha(tracejada=True, seta="aberta", cor=LINHA, largura=34):
    dash = ' stroke-dasharray="5,3"' if tracejada else ""
    cab = ""
    if seta == "aberta":
        cab = f'<path d="M{largura-7},2 L{largura-1},6 L{largura-7},10" fill="none" stroke="{cor}" stroke-width="1.4"/>'
    elif seta == "cheia":
        cab = f'<path d="M{largura-8},1 L{largura},6 L{largura-8},11 z" fill="#3f3f3f"/>'
    elif seta == "tri":
        cab = f'<path d="M{largura-10},0 L{largura},6 L{largura-10},12 z" fill="#fff" stroke="#3f3f3f" stroke-width="1.2"/>'
    return f'<svg width="{largura}" height="12"><path d="M1,6 L{largura-2},6" stroke="{cor}" stroke-width="1.4"{dash}/>{cab}</svg>'


def ic_interface():
    return f'<svg width="16" height="16"><circle cx="8" cy="8" r="6" fill="#fff" stroke="{VERDE_LINHA}" stroke-width="2.2"/></svg>'


def interface(d, x, y, rotulo=None, dx=10, dy=-8):
    """Circulo (interface fornecida) centrado em x,y."""
    d.svg_extra(f'<circle cx="{x}" cy="{y}" r="7" fill="#fff" stroke="{VERDE_LINHA}" stroke-width="2.4"/>')
    if rotulo:
        d.texto(x + dx, y + dy - 6, f'<b style="color:{VERDE}">{esc(rotulo)}</b>', "", "background:rgba(255,255,255,.95)")
