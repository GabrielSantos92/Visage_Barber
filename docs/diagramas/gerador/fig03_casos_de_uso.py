"""Figura 3 - Diagrama de casos de uso (modo claro, sistema atual).

Atores primarios ligam-se aos casos por um "tronco" vertical com ramos
horizontais; os ramos passam sempre nos vaos entre as elipses.
"""
import math

from base import Diagrama, LINHA, TEXTO, VERDE, VERDE_LINHA, esc, legenda, ic_linha

RX_PADRAO = 115
RY = 27
Y0, PASSO = 205, 72


def ly(r):
    return Y0 + r * PASSO


class CasosDeUso(Diagrama):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.elipses = {}

    def caso(self, cod, cx, cy, nome, rx=RX_PADRAO):
        self.elipses[cod] = (cx, cy, rx, RY)
        x, y, w, h = cx - rx, cy - RY, 2 * rx, 2 * RY
        self.registrar(cod, x, y, w, h)
        self.div(cod, x, y, w, h,
                 f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%;'
                 f'text-align:center;padding:0 22px;line-height:1.2">'
                 f'<span style="font-size:10px;font-weight:700;color:{VERDE}">CDU {cod}</span>'
                 f'<span style="font-size:12px;color:{TEXTO}">{esc(nome)}</span></div>',
                 "", f"border:1.4px solid #7a7a7a;border-radius:50%;background:#fff")

    def borda_h(self, cod, lado, dy=0):
        """Ponto na borda esquerda/direita da elipse, na altura cy+dy."""
        cx, cy, rx, ry = self.elipses[cod]
        dx = rx * math.sqrt(max(0.0, 1 - (dy / ry) ** 2))
        return (cx - dx if lado == "l" else cx + dx, cy + dy)

    def borda_v(self, cod, lado, dx=0):
        cx, cy, rx, ry = self.elipses[cod]
        ddy = ry * math.sqrt(max(0.0, 1 - (dx / rx) ** 2))
        return (cx + dx, cy - ddy if lado == "t" else cy + ddy)

    def borda_rumo(self, cod, alvo):
        cx, cy, rx, ry = self.elipses[cod]
        ang = math.atan2(alvo[1] - cy, alvo[0] - cx)
        t = 1 / math.sqrt((math.cos(ang) / rx) ** 2 + (math.sin(ang) / ry) ** 2)
        return (cx + t * math.cos(ang), cy + t * math.sin(ang))

    def depende(self, de, para, tipo, pos_rotulo=None):
        """«include» (base -> incluido) ou «extend» (extensao -> base), tracejada com seta."""
        a = self.elipses[de]
        b = self.elipses[para]
        p1 = self.borda_rumo(de, (b[0], b[1]))
        p2 = self.borda_rumo(para, (a[0], a[1]))
        self.linha([p1, p2], tracejada=True, fim="seta", atras=False)
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        if pos_rotulo:
            mx, my = mx + pos_rotulo[0], my + pos_rotulo[1]
        self.partes.append(
            f'<div class="lbl" style="left:{mx}px;top:{my}px;transform:translate(-50%,-50%);font-size:10px;color:#3f3f3f">«{tipo}»</div>')

    def ator(self, cx, topo, nome, italico=False, abstrato=False):
        """Boneco UML; devolve (cabeca_y, base_y)."""
        cor = "#3f3f3f"
        self.svg_extra(
            f'<g stroke="{cor}" stroke-width="2" fill="none"><circle cx="{cx}" cy="{topo + 9}" r="8" fill="#fff"/>'
            f'<path d="M{cx},{topo + 17} L{cx},{topo + 40} M{cx - 15},{topo + 25} L{cx + 15},{topo + 25} '
            f'M{cx},{topo + 40} L{cx - 12},{topo + 56} M{cx},{topo + 40} L{cx + 12},{topo + 56}"/></g>')
        estilo = "font-style:italic;" if italico else ""
        self.partes.append(
            f'<div class="lbl" style="left:{cx}px;top:{topo + 70}px;transform:translate(-50%,-50%);font-weight:700;'
            f'font-size:12.5px;{estilo}text-align:center;line-height:1.15">{nome}</div>')
        return topo, topo + 58


def montar():
    W, H = 1430, 1250
    d = CasosDeUso("Figura03-Casos-de-uso", W, H)

    BX0, BX1, BY0, BY1 = 108, 1292, 140, 1112
    d.container("sist", BX0, BY0, BX1 - BX0, BY1 - BY0, "sistema", "Visage Barber")

    CL, CR, CM, CD = 290, 548, 812, 1098       # centros das colunas
    # --- Cliente (coluna esquerda e direita) ---
    casos_cli = [
        ("01", CL, 0, "Cadastrar conta"),
        ("04", CL, 1, "Consultar profissionais e serviços"),
        ("05", CL, 2, "Agendar horário"),
        ("06", CR, 2, "Consultar disponibilidade"),
        ("07", CL, 3, "Consultar meus agendamentos"),
        ("08", CR, 3, "Cancelar agendamento"),
        ("09", CR, 4, "Avaliar atendimento"),
        ("10", CL, 5, "Responder questionário"),
        ("12", CR, 5, "Consultar recomendações"),
        ("26", CL, 6, "Consultar catálogo de recomendações"),
        ("28", CL, 7, "Salvar e consultar análise"),
        ("29", CL, 8, "Compartilhar análise com o barbeiro"),
        ("11", CL, 11, "Analisar rosto por foto"),
        ("34", CR, 11, "Registrar consentimento (LGPD)"),
        ("13", CR, 12, "Simular corte"),
    ]
    for cod, cx, r, nome in casos_cli:
        d.caso(cod, cx, ly(r), nome)
    # --- Comuns (meio) ---
    for cod, r, nome in [("02", 0, "Autenticar-se"), ("03", 1, "Recuperar senha"), ("14", 2, "Editar perfil"),
                         ("15", 7.5, "Trocar mensagens"), ("30", 8.5, "Consultar notificações"),
                         ("31", 10, "Pagar atendimento")]:
        d.caso(cod, CM, ly(r), nome, rx=108)
    # --- Barbeiro e administrador (direita) ---
    casos_dir = [
        ("21", 0, "Consultar indicadores"),
        ("22", 1, "Gerenciar barbeiros"),
        ("23", 2, "Vincular serviços"),
        ("24", 3, "Consultar usuários"),
        ("25", 4, "Consultar agendamentos para gestão"),
        ("32", 5, "Gerenciar serviços"),
        ("33", 6, "Gerenciar financeiro e comissões"),
        ("18", 7, "Gerenciar horários"),
        ("20", 8, "Editar perfil profissional"),
        ("16", 9, "Consultar painel e agenda profissional"),
        ("17", 10, "Cancelar atendimento ou registrar falta"),
        ("19", 11, "Configurar serviços profissionais"),
        ("27", 12, "Enviar notificação"),
    ]
    for cod, r, nome in casos_dir:
        d.caso(cod, CD, ly(r), nome, rx=122)

    # ------------------------------------------------ atores primarios
    _, vis_base = d.ator(60, ly(0) - 20, "Visitante")
    _, cli_base = d.ator(60, ly(5) - 30, "Cliente")
    d.ator(1360, ly(2) - 30, "Administrador")
    d.ator(1360, ly(9) - 30, "Barbeiro")
    d.ator(812, 22, "Usuário", italico=True)
    d.texto(832, 64, "abstrato", "i", "font-size:10px;background:none")

    def ramo(tronco_x, cod, lado, dy=0):
        p = d.borda_h(cod, lado, dy)
        d.linha([(tronco_x, p[1]), p], atras=False)
        return p[1]

    # Visitante: tronco x=126 (linhas 0 e 1)
    TV = 126
    y1 = ramo(TV, "01", "l")
    y2 = ramo(TV, "04", "l", -9)
    d.linha([(85, ly(0) + 12), (TV, ly(0) + 12), (TV, y2)], atras=False)
    d.linha([(TV, ly(0) + 12), (TV, y1)], atras=False)

    # Cliente: tronco x=150
    TC = 150
    ys = [ramo(TC, "04", "l", 9)]
    for cod in ["05", "07", "10", "26", "28", "29", "11"]:
        ys.append(ramo(TC, cod, "l"))
    for cod in ["15", "30", "31"]:
        ys.append(ramo(TC, cod, "l"))
    d.linha([(TC, min(ys)), (TC, max(ys))], atras=False)
    d.linha([(85, ly(5) + 2), (TC, ly(5) + 2)], atras=False)

    # Usuario (abstrato): desce ate "Autenticar-se" e, pela direita, ate "Editar perfil"
    TU = 946
    d.linha([(812, 82), (812, ly(0) - RY)], atras=False)
    d.linha([(812, 118), (TU, 118), (TU, ly(2))], atras=False)
    ramo(TU, "14", "r")

    # Administrador: tronco x=1248 (linhas 0..7)
    TA = 1248
    ya = []
    for cod in ["21", "22", "24", "25", "32", "33"]:
        ya.append(ramo(TA, cod, "r"))
    ya.append(ramo(TA, "18", "r", -9))
    d.linha([(TA, min(ya)), (TA, max(ya))], atras=False)
    d.linha([(TA, ly(2) + 2), (1338, ly(2) + 2)], atras=False)

    # Barbeiro: tronco x=1272 (linhas 7..11) e ramos ate o meio (15 e 30)
    TB = 1272
    yb = [ramo(TB, "18", "r", 9)]
    for cod in ["20", "16", "19"]:
        yb.append(ramo(TB, cod, "r"))
    for cod in ["15", "30"]:
        yb.append(ramo(TB, cod, "r"))
    d.linha([(TB, min(yb)), (TB, max(yb))], atras=False)
    d.linha([(TB, ly(9) + 2), (1338, ly(9) + 2)], atras=False)

    # Generalizacoes (Cliente, Barbeiro, Administrador -> Usuario)
    d.linha([(44, ly(5) - 2), (22, ly(5) - 2), (22, 50), (797, 50)], fim="tri", atras=False)
    d.linha([(1360, ly(2) - 30), (1360, 50), (842, 50)], fim="tri", atras=False)
    d.linha([(1376, ly(9) - 2), (1410, ly(9) - 2), (1410, 50), (1360, 50)], atras=False)

    # ------------------------------------------------ atores secundarios (sistemas)
    def sistema(id_, x, w, titulo, sub):
        d.card(id_, x, 1146, w, 70, titulo, sub, estereotipo="sistema externo", externo=True)

    sistema("ia", 232, 380, "Serviço de IA", "Gemini e Nano Banana Pro (Google / Replicate)")
    sistema("mp", 704, 216, "Mercado Pago", "PIX e cartão")
    sistema("cron", 950, 160, "Agendador", "pg_cron do banco")
    sistema("push", 1126, 160, "Serviço de push", "Expo + Firebase FCM")
    d.linha([(290, 1146), d.borda_v("11", "b")], atras=False)
    d.linha([(548, 1146), d.borda_v("13", "b")], atras=False)
    d.linha([(812, 1146), d.borda_v("31", "b")], atras=False)
    d.linha([(1030, 1146), d.borda_v("27", "b", -68)], atras=False)
    d.linha([(1166, 1146), d.borda_v("27", "b", 68)], atras=False)

    # ------------------------------------------------ include / extend
    d.depende("05", "06", "include", (0, -10))
    d.depende("08", "07", "extend", (0, -10))
    d.depende("09", "07", "extend", (18, 8))
    d.depende("10", "12", "include", (0, -10))
    d.depende("11", "34", "include", (0, -10))
    d.depende("13", "11", "extend", (16, 10))
    d.depende("03", "02", "extend", (34, 0))
    d.depende("23", "22", "extend", (38, 0))
    d.depende("17", "16", "extend", (38, 0))

    leg_x, leg_y = 442, ly(6) - 24
    legenda(d, leg_x, leg_y, [
        ('<svg width="34" height="12"><path d="M1,6 L33,6" stroke="#6b6b6b" stroke-width="1.4"/></svg>', "associação ator–caso"),
        (ic_linha(), "«include» / «extend»"),
        (ic_linha(False, "tri", "#3f3f3f"), "generalização"),
    ], largura=210)
    return d


if __name__ == "__main__":
    montar().salvar()
