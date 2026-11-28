"""Processos BPMN e diagramas de atividades com raias (horizontais ou verticais)."""
from base import Diagrama, LINHA, TEXTO, TEXTO_2, VERDE, VERDE_FUNDO, VERDE_LINHA, esc

ICONES = {
    "user": f'<svg width="14" height="14" viewBox="0 0 14 14"><circle cx="7" cy="4.5" r="3" fill="none" stroke="{VERDE_LINHA}" stroke-width="1.4"/><path d="M1.5,13 C2,8.5 12,8.5 12.5,13" fill="none" stroke="{VERDE_LINHA}" stroke-width="1.4"/></svg>',
    "db": f'<svg width="14" height="14" viewBox="0 0 14 14"><ellipse cx="7" cy="3" rx="5.5" ry="2" fill="none" stroke="{VERDE_LINHA}" stroke-width="1.3"/><path d="M1.5,3 L1.5,11 C1.5,13.6 12.5,13.6 12.5,11 L12.5,3" fill="none" stroke="{VERDE_LINHA}" stroke-width="1.3"/></svg>',
    "send": f'<svg width="15" height="12" viewBox="0 0 15 12"><rect x="0.5" y="0.5" width="14" height="11" rx="1" fill="{VERDE_LINHA}"/><path d="M1,1 L7.5,6.5 L14,1" fill="none" stroke="#fff" stroke-width="1.3"/></svg>',
    "service": f'<svg width="14" height="14" viewBox="0 0 14 14"><circle cx="7" cy="7" r="2.3" fill="none" stroke="{VERDE_LINHA}" stroke-width="1.4"/><path d="M7,0.8 L7,3 M7,11 L7,13.2 M0.8,7 L3,7 M11,7 L13.2,7 M2.6,2.6 L4.1,4.1 M9.9,9.9 L11.4,11.4 M2.6,11.4 L4.1,9.9 M9.9,4.1 L11.4,2.6" stroke="{VERDE_LINHA}" stroke-width="1.4"/></svg>',
    "ia": f'<svg width="15" height="14" viewBox="0 0 15 14"><path d="M7.5,0.5 L9,5 L13.5,6.5 L9,8 L7.5,12.5 L6,8 L1.5,6.5 L6,5 z" fill="{VERDE_LINHA}"/></svg>',
}


class Fluxo(Diagrama):
    def __init__(self, nome, titulo, raias, orient="h", comprimento=1800, cab=120, notacao="bpmn"):
        """raias: lista de (rotulo, espessura). comprimento: tamanho no eixo do fluxo."""
        self.orient = orient
        self.notacao = notacao
        total = sum(e for _, e in raias)
        m = 20
        if orient == "h":
            W, H = comprimento, total + 2 * m
        else:
            W, H = total + 2 * m, comprimento
        super().__init__(nome, W, H)
        self.raias = {}
        tira = 34
        if orient == "h":
            x0, y = m, m
            self.inicio_fluxo = x0 + tira + cab
            self.div(None, x0, m, W - 2 * m, total, "", "", f"border:1.5px solid #8a8a8a;background:#fff;z-index:0")
            self.div(None, x0, m, tira, total,
                     f'<div style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(-90deg);'
                     f'white-space:nowrap;font-weight:700;font-size:13.5px;color:{VERDE}">{esc(titulo)}</div>', "",
                     "border-right:1.5px solid #8a8a8a;background:#f6f6f4;z-index:0")
            for i, (rot, e) in enumerate(raias):
                fundo = "#fbfbfa" if i % 2 == 0 else "#f3f3f1"
                self.div(None, x0 + tira, y, W - 2 * m - tira, e, "", "",
                         f"background:{fundo};border-top:{'0' if i == 0 else '1.2px solid #a3a3a3'};z-index:0")
                self.div(None, x0 + tira, y, cab, e,
                         f'<div style="display:flex;align-items:center;justify-content:center;height:100%;'
                         f'text-align:center;font-weight:700;font-size:13px;padding:6px">{rot}</div>', "",
                         f"border-right:1.2px solid #a3a3a3;background:#efefec;z-index:0;"
                         f"border-top:{'0' if i == 0 else '1.2px solid #a3a3a3'}")
                self.raias[rot.split("<")[0].strip()] = (y, e)
                self.raias[i] = (y, e)
                y += e
        else:
            x, y0 = m, m
            cab_v = 44
            self.inicio_fluxo = y0 + tira + cab_v
            self.div(None, m, y0, total, H - 2 * m, "", "", "border:1.5px solid #8a8a8a;background:#fff;z-index:0")
            self.div(None, m, y0, total, tira,
                     f'<div style="display:flex;align-items:center;justify-content:center;height:100%;font-weight:700;'
                     f'font-size:13.5px;color:{VERDE}">{esc(titulo)}</div>', "",
                     "border-bottom:1.5px solid #8a8a8a;background:#f6f6f4;z-index:0")
            for i, (rot, e) in enumerate(raias):
                fundo = "#fbfbfa" if i % 2 == 0 else "#f3f3f1"
                self.div(None, x, y0 + tira, e, H - 2 * m - tira, "", "",
                         f"background:{fundo};border-left:{'0' if i == 0 else '1.2px solid #a3a3a3'};z-index:0")
                self.div(None, x, y0 + tira, e, cab_v,
                         f'<div style="display:flex;align-items:center;justify-content:center;height:100%;'
                         f'text-align:center;font-weight:700;font-size:13px;padding:4px">{rot}</div>', "",
                         f"border-bottom:1.2px solid #a3a3a3;background:#efefec;z-index:0;"
                         f"border-left:{'0' if i == 0 else '1.2px solid #a3a3a3'}")
                self.raias[rot.split("<")[0].strip()] = (x, e)
                self.raias[i] = (x, e)
                x += e

    # ------------------------------------------------------------ posicao
    def centro(self, raia, pos, off=0):
        ini, e = self.raias[raia]
        meio = ini + e / 2 + off
        return (pos, meio) if self.orient == "h" else (meio, pos)

    # ------------------------------------------------------------ nos
    def tarefa(self, id_, raia, pos, texto, icone=None, w=150, h=64, off=0, destaque=False):
        cx, cy = self.centro(raia, pos, off)
        x, y = cx - w / 2, cy - h / 2
        ic = f'<div style="position:absolute;left:7px;top:5px">{ICONES[icone]}</div>' if icone else ""
        borda = f"2px solid {VERDE_LINHA}" if destaque else "1.3px solid #6b6b6b"
        fundo = VERDE_FUNDO if destaque else "#fff"
        raio = "14px" if self.notacao == "uml" else "9px"
        self.div(id_, x, y, w, h,
                 f'{ic}<div style="display:flex;align-items:center;justify-content:center;height:100%;text-align:center;'
                 f'font-size:12px;line-height:1.25;padding:{"13px 10px 3px" if icone else "4px 10px 2px"}">{texto}</div>', "",
                 f"background:{fundo};border:{borda};border-radius:{raio}")

    def decisao(self, id_, raia, pos, tipo="xor", rotulo=None, lado_rot="t", off=0, tam=None):
        tam = tam or (44 if self.notacao == "bpmn" else 32)
        cx, cy = self.centro(raia, pos, off)
        x, y = cx - tam / 2, cy - tam / 2
        self.registrar(id_, x, y, tam, tam)
        h2 = tam / 2
        cor = VERDE_LINHA if self.notacao == "bpmn" else "#3f3f3f"
        simb = ""
        if tipo == "xor" and self.notacao == "bpmn":
            simb = f'<path d="M{cx - 7},{cy - 7} L{cx + 7},{cy + 7} M{cx + 7},{cy - 7} L{cx - 7},{cy + 7}" stroke="#171717" stroke-width="2.6"/>'
        elif tipo == "and":
            simb = f'<path d="M{cx},{cy - 10} L{cx},{cy + 10} M{cx - 10},{cy} L{cx + 10},{cy}" stroke="#171717" stroke-width="2.6"/>'
        self.svg_extra(f'<path d="M{cx},{cy - h2} L{cx + h2},{cy} L{cx},{cy + h2} L{cx - h2},{cy} z" fill="#fff" '
                       f'stroke="{cor}" stroke-width="{2 if self.notacao == "bpmn" else 1.5}"/>{simb}')
        if rotulo:
            pos_r = {"t": (cx, y - 14), "b": (cx, y + tam + 14), "l": (x - 8, cy), "r": (x + tam + 8, cy)}[lado_rot]
            tr = {"t": "translate(-50%,-100%)", "b": "translate(-50%,0)", "l": "translate(-100%,-50%)",
                  "r": "translate(0,-50%)"}[lado_rot]
            self.partes.append(
                f'<div class="lbl" style="left:{pos_r[0]}px;top:{pos_r[1]}px;transform:{tr};font-weight:700;'
                f'font-size:11.5px;text-align:center;white-space:normal;max-width:150px;color:#262626;'
                f'background:rgba(255,255,255,.8)">{rotulo}</div>')

    def evento(self, id_, raia, pos, tipo="inicio", rotulo=None, lado_rot="b", off=0, timer=False):
        cx, cy = self.centro(raia, pos, off)
        r = 16 if self.notacao == "bpmn" else 11
        self.registrar(id_, cx - r, cy - r, 2 * r, 2 * r)
        if self.notacao == "uml":
            if tipo == "inicio":
                self.svg_extra(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#171717"/>')
            else:
                self.svg_extra(f'<circle cx="{cx}" cy="{cy}" r="{r + 2}" fill="#fff" stroke="#171717" stroke-width="1.6"/>'
                               f'<circle cx="{cx}" cy="{cy}" r="{r - 3}" fill="#171717"/>')
        else:
            if tipo == "inicio":
                self.svg_extra(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{VERDE_LINHA}" stroke-width="2.2"/>')
            elif tipo == "intermediario":
                self.svg_extra(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{VERDE_LINHA}" stroke-width="1.6"/>'
                               f'<circle cx="{cx}" cy="{cy}" r="{r - 3.5}" fill="none" stroke="{VERDE_LINHA}" stroke-width="1.6"/>')
            else:
                self.svg_extra(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="#171717" stroke-width="4"/>')
            if timer:
                self.svg_extra(f'<circle cx="{cx}" cy="{cy}" r="{r - 6}" fill="#fff" stroke="#171717" stroke-width="1.3"/>'
                               f'<path d="M{cx},{cy - 6} L{cx},{cy} L{cx + 4},{cy + 2}" fill="none" stroke="#171717" stroke-width="1.3"/>')
        if rotulo:
            pos_r = {"t": (cx, cy - r - 6), "b": (cx, cy + r + 4), "l": (cx - r - 8, cy), "r": (cx + r + 8, cy)}[lado_rot]
            tr = {"t": "translate(-50%,-100%)", "b": "translate(-50%,0)", "l": "translate(-100%,-50%)",
                  "r": "translate(0,-50%)"}[lado_rot]
            self.partes.append(
                f'<div class="lbl" style="left:{pos_r[0]}px;top:{pos_r[1]}px;transform:{tr};font-weight:700;'
                f'font-size:11.5px;text-align:center;line-height:1.2;white-space:nowrap;color:#262626;'
                f'background:rgba(255,255,255,.8)">{rotulo}</div>')

    def conector(self, id_, raia, pos, letra, off=0):
        """Conector UML (circulo com letra) para evitar linhas longas."""
        cx, cy = self.centro(raia, pos, off)
        r = 12
        self.registrar(id_, cx - r, cy - r, 2 * r, 2 * r)
        self.svg_extra(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="#3f3f3f" stroke-width="1.5"/>'
                       f'<text x="{cx}" y="{cy + 4.5}" text-anchor="middle" font-size="12.5" font-weight="700" '
                       f'font-family="Segoe UI" fill="#171717">{letra}</text>')

    def barra(self, id_, raia, pos, comprimento=90, off=0):
        """Barra de fork/join (UML)."""
        cx, cy = self.centro(raia, pos, off)
        if self.orient == "v":
            w, h = comprimento, 7
        else:
            w, h = 7, comprimento
        self.registrar(id_, cx - w / 2, cy - h / 2, w, h)
        self.svg_extra(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" fill="#171717" rx="1.5"/>')

    def nota(self, x, y, w, texto, alvo=None, lado="b", t=0.5, h=None):
        h = h or 46
        self.div(None, x, y, w, h,
                 f'<div style="font-size:11px;font-style:italic;color:{TEXTO_2};line-height:1.3;padding:3px 8px">{texto}</div>',
                 "", "border-left:2px solid #8a8a8a;border-top:1.2px solid #8a8a8a;border-bottom:1.2px solid #8a8a8a;"
                     "border-right:0;background:rgba(255,255,255,.9)")
        if alvo:
            p = self.ponto(alvo, lado, t)
            if p[0] > x + w:
                ini = (x + w, y + h / 2)
            elif p[0] < x:
                ini = (x, y + h / 2)
            elif p[1] < y:
                ini = (min(max(p[0], x + 10), x + w - 10), y)
            else:
                ini = (min(max(p[0], x + 10), x + w - 10), y + h)
            self.linha([ini, p], tracejada=True, cor="#8a8a8a", largura=1.1, atras=False)

    # ------------------------------------------------------------ fluxos
    def seta(self, a, b, la=None, lb=None, rotulo=None, via=None, ta=0.5, tb=0.5, meio=0.5, pos_rot=None, mensagem=False):
        if la is None:
            la = "r" if self.orient == "h" else "b"
        if lb is None:
            lb = "l" if self.orient == "h" else "t"
        pts = self.rota(a, la, b, lb, ta, tb, via, meio)
        self.linha(pts, fim="cheia", atras=False, cor="#3f3f3f", largura=1.5, tracejada=mensagem)
        if rotulo:
            if pos_rot is None:
                (x1, y1), (x2, y2) = pts[0], pts[1]
                if abs(x2 - x1) >= abs(y2 - y1):
                    pos_rot = (x1 + (14 if x2 > x1 else -14), y1 - 11)
                else:
                    pos_rot = (x1 + 16, y1 + (13 if y2 > y1 else -13))
            self.partes.append(
                f'<div class="lbl v" style="left:{pos_rot[0]}px;top:{pos_rot[1]}px;transform:translate(-50%,-50%);'
                f'font-size:11px;font-style:italic">{rotulo}</div>')
        return pts
