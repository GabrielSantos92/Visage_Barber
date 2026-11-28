"""Diagramas de sequencia (modo claro)."""
from base import Diagrama, TEXTO, TEXTO_2, VERDE, VERDE_FUNDO, VERDE_LINHA, esc

PASSO = 40


class Sequencia(Diagrama):
    def __init__(self, nome, participantes, largura, titulo=None):
        """participantes: lista de (id, titulo, subtitulo, tipo) - tipo 'ator', 'obj' ou 'ext'."""
        super().__init__(nome, largura, 3000)
        self.part = {}
        n = len(participantes)
        margem = 110
        passo = (largura - 2 * margem) / (n - 1)
        self.topo = 20
        for i, (id_, tit, sub, tipo) in enumerate(participantes):
            x = margem + i * passo
            self.part[id_] = x
            if tipo == "ator":
                self._boneco(x, self.topo, tit)
            else:
                w = max(150, min(passo - 24, 200))
                borda = f"1.6px solid {VERDE_LINHA}" if tipo == "ext" else "1.4px solid #6b6b6b"
                fundo = "#fafafa" if tipo == "ext" else "#fff"
                sto = '<div style="font-size:9.5px;color:#4d7c0f;font-weight:700">«externo»</div>' if tipo == "ext" else ""
                self.div(None, x - w / 2, self.topo + 4, w, 62,
                         f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;'
                         f'height:100%;text-align:center;line-height:1.2">{sto}'
                         f'<div style="font-weight:700;font-size:12.5px;text-decoration:underline">{esc(tit)}</div>'
                         f'<div style="font-size:10.5px;color:{TEXTO_2};margin-top:2px">{esc(sub)}</div></div>',
                         "", f"background:{fundo};border:{borda};border-radius:8px")
        self.y = self.topo + 100
        self.n = 0
        self.frames = []          # (x0, y0, x1, y1, rotulo, guarda, separadores)
        self.ativos = []

    def _boneco(self, cx, topo, nome):
        self.svg_extra(
            f'<g stroke="{VERDE_LINHA}" stroke-width="2.2" fill="none"><circle cx="{cx}" cy="{topo + 10}" r="8.5" fill="#fff"/>'
            f'<path d="M{cx},{topo + 19} L{cx},{topo + 40} M{cx - 15},{topo + 26} L{cx + 15},{topo + 26} '
            f'M{cx},{topo + 40} L{cx - 12},{topo + 56} M{cx},{topo + 40} L{cx + 12},{topo + 56}"/></g>')
        self.partes.append(f'<div class="lbl" style="left:{cx}px;top:{topo + 68}px;transform:translate(-50%,-50%);'
                           f'font-weight:700;font-size:12.5px">{esc(nome)}</div>')

    # ------------------------------------------------------------------ mensagens
    def msg(self, de, para, texto, tipo="sync", numerar=True):
        """tipo: sync (cheia), ret (tracejada), async (seta aberta)."""
        self.n += 1 if numerar else 0
        num = f'<b style="color:{VERDE}">{self.n}.</b> ' if numerar else ""
        y = self.y + PASSO
        if de == para:
            x = self.part[de]
            pts = [(x + 2, y - 12), (x + 40, y - 12), (x + 40, y + 6), (x + 6, y + 6)]
            self.linha(pts, fim="cheia", atras=False, cor="#3f3f3f", largura=1.5)
            self.partes.append(f'<div class="lbl" style="left:{x + 48}px;top:{y - 3}px;transform:translate(0,-50%);'
                               f'font-size:11.5px">{num}{texto}</div>')
            self.y = y + 14
            return
        x1, x2 = self.part[de], self.part[para]
        dx = 4 if x2 > x1 else -4
        fim = {"sync": "cheia", "ret": "seta", "async": "seta"}[tipo]
        self.linha([(x1 + dx, y), (x2 - dx, y)], fim=fim, atras=False, cor="#3f3f3f", largura=1.5,
                   tracejada=(tipo == "ret"))
        self.partes.append(f'<div class="lbl" style="left:{(x1 + x2) / 2}px;top:{y - 11}px;transform:translate(-50%,-50%);'
                           f'font-size:11.5px;background:rgba(255,255,255,.9)">{num}{texto}</div>')
        self.y = y

    def abrir(self, rotulo, guarda, x0=None, x1=None):
        nivel = len(self.ativos)
        x0 = (x0 if x0 is not None else 40) + nivel * 14
        x1 = (x1 if x1 is not None else self.w - 40) - nivel * 14
        self.y += 26
        f = {"x0": x0, "x1": x1, "y0": self.y - 6, "rot": rotulo, "guarda": guarda, "seps": []}
        self.ativos.append(f)
        self.y += 18

    def senao(self, guarda):
        f = self.ativos[-1]
        self.y += 24
        f["seps"].append((self.y, guarda))
        self.y += 12

    def fechar(self):
        f = self.ativos.pop()
        self.y += 20
        f["y1"] = self.y
        self.frames.append(f)
        self.y += 4

    def nota(self, texto, sobre, w=260):
        x = self.part[sobre]
        self.y += 18
        self.div(None, x - w / 2, self.y, w, 40,
                 f'<div style="font-size:11px;font-style:italic;color:{TEXTO_2};line-height:1.3;padding:4px 8px">{texto}</div>',
                 "", "background:#fffef5;border:1px solid #c9c49a;border-radius:3px")
        self.y += 40

    # ------------------------------------------------------------------ saida
    def finalizar(self):
        fim_y = self.y + 40
        self.h = fim_y + 20
        for id_, x in self.part.items():
            self.svg_fundo.append(f'<path d="M{x},{self.topo + 72} L{x},{fim_y}" stroke="#8a8a8a" stroke-width="1.3" '
                                  f'stroke-dasharray="6,5"/>')
        for f in self.frames:
            x0, x1, y0, y1 = f["x0"], f["x1"], f["y0"], f["y1"]
            self.svg_fundo.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" '
                                  f'stroke="#4b4b4b" stroke-width="1.3" rx="4"/>')
            wl = 18 + 8 * len(f["rot"])
            self.svg_fundo.append(f'<path d="M{x0},{y0} L{x0 + wl + 10},{y0} L{x0 + wl + 10},{y0 + 14} L{x0 + wl},{y0 + 22} '
                            f'L{x0},{y0 + 22} z" fill="{VERDE_FUNDO}" stroke="#4b4b4b" stroke-width="1.2"/>')
            self.partes.append(f'<div class="lbl" style="left:{x0 + 6}px;top:{y0 + 3}px;font-weight:700;font-size:11.5px;'
                               f'color:{VERDE};background:none">{esc(f["rot"])}</div>')
            self.partes.append(f'<div class="lbl i" style="left:{x0 + wl + 18}px;top:{y0 + 3}px;font-size:11px;'
                               f'background:none">[{f["guarda"]}]</div>')
            for ys, g in f["seps"]:
                self.svg.append(f'<path d="M{x0},{ys} L{x1},{ys}" stroke="#4b4b4b" stroke-width="1.1" stroke-dasharray="7,5"/>')
                if g:
                    self.partes.append(f'<div class="lbl i" style="left:{x0 + 8}px;top:{ys + 3}px;font-size:11px;'
                                       f'background:rgba(255,255,255,.9)">[{g}]</div>')
        return self

    def salvar(self, escala=2):
        self.finalizar()
        return super().salvar(escala)
