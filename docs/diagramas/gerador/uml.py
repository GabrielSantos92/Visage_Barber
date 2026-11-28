"""Caixas de classe/tabela e associacoes com multiplicidade (modo claro)."""
import math

from base import BORDA_FORTE, TEXTO, TEXTO_2, VERDE, VERDE_FUNDO, VERDE_LINHA, esc

LINHA_ATR = 17


def altura_classe(n_attrs, est=False, nota=False):
    return 34 + (10 if est else 0) + (14 if nota else 0) + max(1, n_attrs) * LINHA_ATR + 12


def classe(d, id_, x, y, w, nome, attrs, est=None, ref=False, nota=None, destaque=False):
    """Classe UML (nome + atributos). Devolve a altura."""
    h = altura_classe(len(attrs), bool(est), bool(nota))
    fundo_cab = "#efefef" if ref else VERDE_FUNDO
    borda = VERDE_LINHA if destaque else BORDA_FORTE
    sto = f'<div style="font-size:9.5px;color:{VERDE};font-weight:700">«{esc(est)}»</div>' if est else ""
    nt = f'<div style="font-size:9.5px;color:{TEXTO_2};font-style:italic">{esc(nota)}</div>' if nota else ""
    linhas = "".join(f'<div style="white-space:nowrap">{a}</div>' for a in attrs) or "&nbsp;"
    d.div(id_, x, y, w, h,
          f'<div style="background:{fundo_cab};border-bottom:1px solid {borda};text-align:center;padding:6px 6px 5px;'
          f'border-radius:6px 6px 0 0">{sto}<div style="font-weight:700;font-size:12.5px">{esc(nome)}</div>{nt}</div>'
          f'<div style="padding:5px 9px;font-size:11px;line-height:{LINHA_ATR}px;color:{TEXTO}">{linhas}</div>',
          "", f"background:#fff;border:1.3px solid {borda};border-radius:7px")
    return h


def attr(nome, tipo, mult=None, vis="-"):
    m = f"[{mult}]" if mult else ""
    return f'{vis} {esc(nome)} : <span style="color:{TEXTO_2}">{esc(tipo)}{m}</span>'


def _rotulo_ponta(d, p, q, texto, lado=1, dist=13, afast=10):
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n
    px, py = -uy * lado, ux * lado
    x = p[0] + ux * dist + px * afast
    y = p[1] + uy * dist + py * afast
    d.partes.append(
        f'<div class="lbl" style="left:{x}px;top:{y}px;transform:translate(-50%,-50%);font-size:10.5px;'
        f'background:rgba(255,255,255,.85)">{esc(texto)}</div>')


def assoc(d, pts, ma=None, mb=None, nome=None, tipo=None, lado_a=1, lado_b=-1, pos_nome=None, tracejada=False,
          seta=None):
    """pts: lista de pontos (a ... b). tipo: 'comp'/'agg' (losango na ponta a) ou 'gen' (triangulo na ponta b)."""
    inicio = {"comp": "losango", "agg": "losango-vazio"}.get(tipo)
    fim = "tri" if tipo == "gen" else seta
    d.linha(pts, inicio=inicio, fim=fim, atras=False, tracejada=tracejada)
    if ma:
        _rotulo_ponta(d, pts[0], pts[1], ma, lado_a, dist=24 if inicio else 13)
    if mb:
        _rotulo_ponta(d, pts[-1], pts[-2], mb, lado_b)
    if nome:
        if pos_nome is None:
            melhor, mp = -1, pts[0]
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                c = abs(x2 - x1) + abs(y2 - y1)
                if c > melhor:
                    melhor, mp = c, ((x1 + x2) / 2, (y1 + y2) / 2)
            pos_nome = (mp[0], mp[1] - 10)
        d.partes.append(
            f'<div class="lbl" style="left:{pos_nome[0]}px;top:{pos_nome[1]}px;transform:translate(-50%,-50%);'
            f'font-size:10.5px;font-style:italic;color:#3f3f3f">{nome}</div>')


def enum(d, id_, x, y, w, nome, valores):
    return classe(d, id_, x, y, w, nome, [esc(v) for v in valores], est="enumeration")
