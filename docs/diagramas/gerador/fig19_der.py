"""Apendice F - Diagrama de entidade e relacionamento (16a nucleo, 16b financeiro e notificacoes)."""
from base import Diagrama, TEXTO_2, VERDE, VERDE_FUNDO, VERDE_LINHA, esc, legenda

CAB, LIN, PAD = 30, 18, 8
MARCA = {"1": "um", "0..1": "zero-um", "N": "muitos", "0..N": "zero-muitos"}


class DER(Diagrama):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.tab = {}

    def tabela(self, id_, x, y, w, nome, cols, externa=False, h=None):
        """cols: (nome, tipo, chave) - chave: 'PK', 'FK', 'PK FK', 'UK FK', '' ; tipo com '?' = aceita nulo."""
        hh = h or CAB + LIN * len(cols) + PAD
        self.tab[id_] = (x, y, w, hh, [c[0] for c in cols])
        fundo = "#e9e9e7" if externa else VERDE_FUNDO
        linhas = ""
        for nome_c, tipo, chave in cols:
            nulo = tipo.endswith("?")
            tipo = tipo.rstrip("?")
            badge = ""
            if chave:
                cor = VERDE if "PK" in chave else "#525252"
                badge = (f'<span style="display:inline-block;min-width:34px;font-size:9px;font-weight:700;color:{cor}">'
                         f'{esc(chave)}</span>')
            else:
                badge = '<span style="display:inline-block;min-width:34px"></span>'
            linhas += (f'<div style="display:flex;justify-content:space-between;white-space:nowrap;height:{LIN}px;'
                       f'align-items:center"><span>{badge}<span style="font-weight:{700 if "PK" in chave else 400}">'
                       f'{esc(nome_c)}</span></span><span style="color:{TEXTO_2};font-size:10.5px;margin-left:10px">'
                       f'{esc(tipo)}{"" if not nulo else " ·nulo"}</span></div>')
        sub = '<div style="font-size:9.5px;color:#525252;font-weight:400">Supabase Auth (externa)</div>' if externa else ""
        self.div(id_, x, y, w, hh,
                 f'<div style="background:{fundo};border-bottom:1px solid #8a8a8a;padding:5px 8px;height:{CAB}px;'
                 f'font-weight:700;font-size:12.5px;border-radius:6px 6px 0 0;line-height:1.1">{esc(nome)}{sub}</div>'
                 f'<div style="padding:4px 8px;font-size:11px">{linhas}</div>',
                 "", f"background:#fff;border:1.3px solid {'#8a8a8a' if externa else '#6b6b6b'};border-radius:7px")

    def yc(self, tabela, coluna):
        x, y, w, h, nomes = self.tab[tabela]
        return y + CAB + 4 + LIN * nomes.index(coluna) + LIN / 2

    def rel(self, pts, card_a, card_b):
        """pts: de a (lado pai, card_a) ate b (lado filho, card_b)."""
        self.linha(pts, inicio=MARCA[card_a], fim=MARCA[card_b], atras=False, cor="#5a5a5a", largura=1.3)


def legenda_der(d, x, y):
    legenda(d, x, y, [
        ('<svg width="40" height="14"><path d="M1,7 L39,7" stroke="#5a5a5a" stroke-width="1.3"/><path d="M27,1 L27,13 M32,1 L32,13" stroke="#5a5a5a" stroke-width="1.4"/></svg>', "exatamente um"),
        ('<svg width="40" height="14"><path d="M1,7 L39,7" stroke="#5a5a5a" stroke-width="1.3"/><circle cx="25" cy="7" r="4" fill="#fff" stroke="#5a5a5a" stroke-width="1.3"/><path d="M33,1 L33,13" stroke="#5a5a5a" stroke-width="1.4"/></svg>', "zero ou um"),
        ('<svg width="40" height="14"><path d="M1,7 L39,7" stroke="#5a5a5a" stroke-width="1.3"/><path d="M27,1 L27,13 M27,7 L39,1 M27,7 L39,13" stroke="#5a5a5a" stroke-width="1.4" fill="none"/></svg>', "um ou muitos"),
        ('<svg width="40" height="14"><path d="M1,7 L39,7" stroke="#5a5a5a" stroke-width="1.3"/><circle cx="22" cy="7" r="4" fill="#fff" stroke="#5a5a5a" stroke-width="1.3"/><path d="M27,7 L39,1 M27,7 L39,13" stroke="#5a5a5a" stroke-width="1.4" fill="none"/></svg>', "zero ou muitos"),
        ('<span style="font-size:10px;font-weight:700;color:#4d7c0f;min-width:40px">PK / FK</span>', "chave primária / estrangeira"),
    ], titulo="Notação (pé de galinha)", largura=250)


def der_nucleo():
    d = DER("Figura20-DER-nucleo", 1600, 900)
    U = "uuid"
    d.tabela("prof", 30, 40, 250, "profiles", [("id", U, "PK"), ("user_id", U, "UK FK"), ("nome", "text", ""),
                                                ("telefone", "text?", ""), ("avatar_url", "text?", ""),
                                                ("formato_rosto", "text?", ""), ("created_at", "timestamptz", ""),
                                                ("updated_at", "timestamptz", "")])
    d.tabela("roles", 30, 262, 250, "user_roles", [("id", U, "PK"), ("user_id", U, "FK"), ("role", "app_role", "")])
    d.tabela("cons", 30, 394, 250, "consentimentos", [
        ("id", U, "PK"), ("user_id", U, "FK"), ("finalidade", "text", ""), ("versao_aviso", "text", ""),
        ("origem", "text", ""), ("concedido_em", "timestamptz", ""), ("revogado_em", "timestamptz?", ""),
        ("revogado_origem", "text?", "")])
    d.tabela("vis", 30, 616, 250, "visagismo_analises", [("id", U, "PK"), ("user_id", U, "FK"), ("resultado", "jsonb", ""),
                                                          ("imagem_path", "text", ""), ("created_at", "timestamptz", "")])
    d.tabela("auth", 330, 40, 190, "auth.users", [("id", U, "PK"), ("email", "text", "")], externa=True, h=790)
    d.tabela("conv", 570, 40, 260, "conversas", [("id", U, "PK"), ("cliente_id", U, "FK"), ("barbeiro_id", U, "FK")])
    d.tabela("msg", 570, 172, 260, "mensagens", [("id", U, "PK"), ("conversa_id", U, "FK"), ("remetente_id", U, "FK"),
                                                  ("conteudo", "text", ""), ("lida", "boolean", ""),
                                                  ("imagem_path", "text?", ""), ("created_at", "timestamptz", "")])
    d.tabela("barb", 900, 60, 280, "barbeiros", [("id", U, "PK"), ("user_id", "uuid?", "FK"), ("nome", "text", ""),
                                                  ("especialidade", "text?", ""), ("foto_url", "text?", ""),
                                                  ("ativo", "boolean", ""), ("created_at", "timestamptz", "")])
    d.tabela("ag", 900, 300, 280, "agendamentos", [
        ("id", U, "PK"), ("cliente_id", U, "FK"), ("barbeiro_id", U, "FK"), ("servico_id", U, "FK"),
        ("data_hora", "timestamptz", ""), ("status", "agendamento_status", ""), ("preco", "numeric(10,2)?", ""),
        ("duracao_min", "integer?", ""), ("ativo_inicial_min", "integer?", ""), ("pausa_min", "integer?", ""),
        ("ativo_final_min", "integer?", ""), ("margem_min", "integer?", ""), ("observacoes", "text?", ""),
        ("horario_definido_em", "timestamptz?", ""), ("created_at", "timestamptz", ""), ("updated_at", "timestamptz", "")])
    d.tabela("aval", 900, 666, 280, "avaliacoes", [("id", U, "PK"), ("agendamento_id", "uuid?", "UK FK"),
                                                    ("cliente_id", "uuid?", "FK"), ("barbeiro_id", "uuid?", "FK"),
                                                    ("nota", "integer", ""), ("comentario", "text?", ""),
                                                    ("created_at", "timestamptz", "")])
    d.tabela("serv", 1250, 40, 300, "servicos", [
        ("id", U, "PK"), ("nome", "text", ""), ("descricao", "text?", ""), ("preco", "numeric(10,2)", ""),
        ("duracao_min", "integer", ""), ("com_pausa", "boolean", ""), ("ativo_inicial_min", "integer?", ""),
        ("pausa_min", "integer?", ""), ("ativo_final_min", "integer?", ""), ("margem_min", "integer", ""),
        ("ativo", "boolean", ""), ("created_at", "timestamptz", "")])
    d.tabela("sc", 1250, 334, 300, "servico_componentes", [("servico_id", U, "PK FK"), ("componente", "text", "PK FK")])
    d.tabela("comp", 1250, 448, 300, "componentes_servico", [("codigo", "text", "PK"), ("nome", "text", "")])
    d.tabela("bs", 1250, 562, 300, "barbeiro_servicos", [("id", U, "PK"), ("barbeiro_id", U, "FK"),
                                                          ("servico_id", U, "FK")])
    d.tabela("hor", 1250, 700, 300, "horarios_disponiveis", [("id", U, "PK"), ("barbeiro_id", U, "FK"),
                                                              ("dia_semana", "integer", ""), ("hora_inicio", "time", ""),
                                                              ("hora_fim", "time", "")])

    def h(tab, col, x_tab, x_auth=330):
        y = d.yc(tab, col)
        return [(x_auth, y), (x_tab, y)]

    # auth.users -> tabelas da esquerda
    d.rel(h("prof", "user_id", 280), "1", "0..1")
    d.rel(h("roles", "user_id", 280), "1", "N")
    d.rel(h("cons", "user_id", 280), "1", "0..N")
    d.rel(h("vis", "user_id", 280), "1", "0..N")
    # auth.users -> tabelas da direita
    for tab, col, x in [("conv", "cliente_id", 570), ("msg", "remetente_id", 570), ("ag", "cliente_id", 900)]:
        y = d.yc(tab, col)
        d.rel([(520, y), (x, y)], "1", "0..N")
    y = d.yc("aval", "cliente_id")
    d.rel([(520, y), (900, y)], "0..1", "0..N")
    d.rel([(425, 40), (425, 22), (1040, 22), (1040, 60)], "0..1", "0..1")
    # chat
    d.rel([(900, d.yc("conv", "barbeiro_id")), (830, d.yc("conv", "barbeiro_id"))], "1", "0..N")
    d.rel([(700, 40 + CAB + LIN * 3 + PAD), (700, 172)], "1", "0..N")
    # barbeiro
    d.rel([(1040, 224), (1040, 300)], "1", "0..N")
    yb = d.yc("aval", "barbeiro_id")
    d.rel([(900, 210), (866, 210), (866, yb), (900, yb)], "0..1", "0..N")
    d.rel([(1040, 300 + CAB + LIN * 16 + PAD), (1040, 666)], "0..1", "0..1")
    # servicos
    d.rel([(1400, 294), (1400, 334)], "1", "0..N")
    d.rel([(1400, 448), (1400, 408)], "1", "0..N")
    ys = d.yc("bs", "servico_id")
    d.rel([(1550, 250), (1572, 250), (1572, ys), (1550, ys)], "1", "0..N")
    yb2 = d.yc("bs", "barbeiro_id")
    d.rel([(1180, 120), (1225, 120), (1225, yb2), (1250, yb2)], "1", "0..N")
    yh = d.yc("hor", "barbeiro_id")
    d.rel([(1180, 170), (1213, 170), (1213, yh), (1250, yh)], "1", "0..N")
    ya = d.yc("ag", "servico_id")
    d.rel([(1250, 270), (1236, 270), (1236, 290), (1200, 290), (1200, ya), (1180, ya)], "1", "0..N")

    legenda_der(d, 570, 380 + 8)
    return d


def der_financeiro():
    d = DER("Figura21-DER-financeiro-notificacoes", 1600, 1000)
    U = "uuid"
    d.tabela("ag", 330, 30, 250, "agendamentos", [("id", U, "PK"), ("cliente_id", U, "FK"), ("barbeiro_id", U, "FK"),
                                                   ("servico_id", U, "FK"), ("status", "agendamento_status", ""),
                                                   ("preco", "numeric(10,2)?", "")])
    d.tabela("pag", 330, 210, 270, "pagamentos", [
        ("id", U, "PK"), ("agendamento_id", U, "FK"), ("cliente_id", U, "FK"), ("metodo", "pagamento_metodo", ""),
        ("status", "pagamento_status", ""), ("valor_original", "numeric", ""), ("desconto", "numeric", ""),
        ("valor", "numeric", ""), ("valor_reembolsado", "numeric", ""), ("taxa", "numeric", ""),
        ("provedor", "text?", ""), ("provedor_pagamento_id", "text?", ""), ("forma_presencial", "text?", ""),
        ("duplicidade_de", "uuid?", "FK"), ("cancelamento_provedor", "text?", ""), ("registrado_por", "uuid?", "FK"),
        ("criado_em", "timestamptz", ""), ("aprovado_em", "timestamptz?", "")])
    d.tabela("reemb", 30, 210, 250, "pagamento_reembolsos", [
        ("id", U, "PK"), ("pagamento_id", U, "FK"), ("valor", "numeric", ""), ("provedor_reembolso_id", "text?", ""),
        ("motivo", "text?", ""), ("registrado_por", "uuid?", "FK"), ("reembolsado_em", "timestamptz", "")])
    d.tabela("aud", 30, 410, 250, "pagamento_auditoria", [
        ("id", "bigint", "PK"), ("pagamento_id", U, "FK"), ("agendamento_id", U, "FK"), ("evento", "text", ""),
        ("status_anterior", "pagamento_status?", ""), ("status_novo", "pagamento_status?", ""),
        ("valor", "numeric?", ""), ("origem", "text", ""), ("ator", "uuid?", ""), ("registrado_em", "timestamptz", "")])
    d.tabela("evt", 30, 650, 250, "pagamento_eventos", [
        ("id", "bigint", "PK"), ("provedor", "text", ""), ("chave", "text", "UK"), ("tipo", "text?", ""),
        ("situacao", "text", ""), ("recebido_em", "timestamptz", "")])
    d.tabela("lanc", 330, 610, 270, "lancamentos_financeiros", [
        ("id", "bigint", "PK"), ("tipo", "lancamento_tipo", ""), ("agendamento_id", U, "FK"), ("pagamento_id", U, "FK"),
        ("reembolso_id", "uuid?", "FK"), ("barbeiro_id", U, "FK"), ("servico_id", U, "FK"), ("competencia", "date", ""),
        ("valor_pago", "numeric", ""), ("percentual_comissao", "numeric", ""), ("valor_comissao", "numeric", ""),
        ("valor_barbearia", "numeric", ""), ("taxa_meio", "numeric", "")])
    d.tabela("barb", 650, 650, 220, "barbeiros", [("id", U, "PK"), ("nome", "text", "")])
    d.tabela("alt", 650, 770, 220, "comissao_alteracoes", [("id", "bigint", "PK"), ("barbeiro_id", "uuid?", "FK"),
                                                            ("percentual", "numeric?", ""), ("alterado_por", U, "FK"),
                                                            ("alterado_em", "timestamptz", "")])
    d.tabela("pcom", 900, 650, 250, "pagamentos_comissao", [
        ("id", U, "PK"), ("barbeiro_id", U, "FK"), ("semana_inicio", "date", ""), ("valor", "numeric", ""),
        ("metodo", "text", ""), ("comprovante", "text?", ""), ("registrado_por", U, "FK"), ("pago_em", "timestamptz", "")])

    d.tabela("auth", 680, 30, 200, "auth.users", [("id", U, "PK")], externa=True, h=560)
    d.tabela("disp", 930, 30, 280, "dispositivos_push", [
        ("id", U, "PK"), ("user_id", U, "FK"), ("token", "text", "UK"), ("plataforma", "text", ""),
        ("ativo", "boolean", ""), ("desativado_em", "timestamptz?", ""), ("motivo_desativacao", "text?", "")])
    d.tabela("pref", 930, 210, 280, "notificacao_preferencias", [
        ("user_id", U, "PK FK"), ("cancelamentos", "boolean", ""), ("mensagens", "boolean", ""),
        ("novos_agendamentos", "boolean", ""), ("lembretes", "boolean?", ""), ("lembrete_minutos", "integer", "")])
    d.tabela("noti", 930, 370, 280, "notificacoes", [
        ("id", U, "PK"), ("tipo", "text", ""), ("chave", "text", "UK"), ("destinatario_id", U, "FK"),
        ("ator_id", "uuid?", ""), ("agendamento_id", "uuid?", "FK"), ("conversa_id", "uuid?", "FK"),
        ("mensagem_id", "uuid?", "FK"), ("dados", "jsonb", ""), ("status", "text", ""), ("tentativas", "integer", ""),
        ("expira_em", "timestamptz", ""), ("lida_em", "timestamptz?", "")])
    d.tabela("env", 1260, 370, 300, "notificacao_envios", [
        ("id", U, "PK"), ("notificacao_id", U, "FK"), ("dispositivo_id", "uuid?", "FK"), ("status", "text", ""),
        ("ticket_id", "text?", ""), ("erro", "text?", ""), ("enviado_em", "timestamptz?", ""),
        ("recibo_em", "timestamptz?", "")])
    d.tabela("cfg", 1260, 30, 300, "notificacao_config", [
        ("id", "boolean", "PK"), ("url_backend", "text?", ""), ("push_ativo", "boolean", ""),
        ("push_ativado_em", "timestamptz?", ""), ("atualizado_em", "timestamptz", "")])

    # financeiro
    ya = d.yc("pag", "agendamento_id")
    d.rel([(455, 30 + CAB + LIN * 6 + PAD), (455, 210)], "1", "0..N")
    y1, y2 = d.yc("pag", "id"), d.yc("reemb", "pagamento_id")
    d.rel([(330, y1), (296, y1), (296, y2), (280, y2)], "1", "0..N")
    yp = d.yc("aud", "pagamento_id")
    d.rel([(330, 420), (305, 420), (305, yp), (280, yp)], "1", "0..N")
    d.rel([(465, 210 + CAB + LIN * 18 + PAD), (465, 610)], "1", "0..N")
    yr = d.yc("lanc", "reembolso_id")
    d.rel([(155, 210 + CAB + LIN * 7 + PAD), (155, 392), (312, 392), (312, yr), (330, yr)], "0..1", "0..N")
    yb = d.yc("lanc", "barbeiro_id")
    d.rel([(650, 690), (625, 690), (625, yb), (600, yb)], "1", "0..N")
    d.rel([(760, 650 + CAB + LIN * 2 + PAD), (760, 770)], "0..1", "0..N")
    d.rel([(870, 680), (900, 680)], "1", "0..N")
    yl = d.yc("lanc", "agendamento_id")
    d.rel([(330, 100), (300, 100), (300, 190), (318, 190), (318, yl), (330, yl)], "1", "0..N")
    # cliente do pagamento -> auth.users
    yc = d.yc("pag", "cliente_id")
    d.rel([(680, yc), (600, yc)], "1", "0..N")
    # notificacoes
    d.rel([(880, d.yc("disp", "user_id")), (930, d.yc("disp", "user_id"))], "1", "0..N")
    d.rel([(880, d.yc("pref", "user_id")), (930, d.yc("pref", "user_id"))], "1", "0..1")
    d.rel([(880, d.yc("noti", "destinatario_id")), (930, d.yc("noti", "destinatario_id"))], "1", "0..N")
    y1, y2 = d.yc("noti", "id"), d.yc("env", "notificacao_id")
    d.rel([(1210, y1), (1232, y1), (1232, y2), (1260, y2)], "1", "0..N")
    yd = d.yc("env", "dispositivo_id")
    d.rel([(1210, 120), (1246, 120), (1246, 352), (1330, 352), (1330, 370)], "0..1", "0..N")
    yn = d.yc("noti", "agendamento_id")
    d.rel([(580, 60), (622, 60), (622, 610), (905, 610), (905, yn), (930, yn)], "0..1", "0..N")

    d.div(None, 1180, 760, 380, 116,
          '<div style="font-size:11px;line-height:1.4;color:#3f3f3f"><b>Notas.</b> conversa_id e mensagem_id de '
          'notificacoes apontam para conversas e mensagens (Figura 20). registrado_por, alterado_por e ator '
          'guardam quem fez a operação (auth.users). pagamento_eventos guarda os webhooks recebidos, sem chave '
          'estrangeira. As tabelas do WhatsApp (desativado) ficaram de fora.</div>',
          "card", "border-style:dashed")
    return d


if __name__ == "__main__":
    der_nucleo().salvar()
    der_financeiro().salvar()
