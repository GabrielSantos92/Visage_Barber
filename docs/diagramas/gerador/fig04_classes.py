"""Figura 4 - Diagrama de classes de dados (4a nucleo, 4b financeiro e notificacoes)."""
from base import Diagrama, legenda, ic_linha
from uml import assoc, attr as A, classe, enum


def montar_4a():
    d = Diagrama("Figura04-Classes-nucleo", 1510, 1090)
    C = {}

    def k(id_, x, y, w, nome, attrs, **kw):
        h = classe(d, id_, x, y, w, nome, attrs, **kw)
        C[id_] = (x, y, w, h)
        return h

    k("perfil", 30, 40, 250, "Perfil", [A("id", "UUID"), A("nome", "string"), A("telefone", "string", "0..1"),
                                         A("avatarUrl", "string", "0..1"), A("formatoRosto", "FormatoRosto", "0..1"),
                                         A("criadoEm", "DateTime"), A("atualizadoEm", "DateTime")])
    k("papel", 330, 40, 200, "PapelUsuario", [A("id", "UUID"), A("papel", "AppRole")])
    k("cons", 620, 40, 250, "Consentimento", [A("id", "UUID"), A("finalidade", "string"), A("versaoAviso", "string"),
                                              A("origem", "string"), A("concedidoEm", "DateTime"),
                                              A("revogadoEm", "DateTime", "0..1"), A("revogadoOrigem", "string", "0..1")])
    k("anal", 940, 40, 240, "AnaliseVisagismo", [A("id", "UUID"), A("resultado", "JSON"), A("imagemPath", "string"),
                                                 A("criadoEm", "DateTime")])
    enum(d, "e1", 1240, 40, 240, "AppRole", ["cliente", "barbeiro", "admin"])
    enum(d, "e2", 1240, 165, 240, "StatusAgendamento", ["confirmado", "cancelado", "concluido"])
    enum(d, "e3", 1240, 290, 240, "FormatoRosto", ["oval", "redondo", "quadrado", "triangular", "losango", "oblongo"])

    k("msg", 30, 300, 230, "Mensagem", [A("id", "UUID"), A("conteudo", "string"), A("lida", "boolean"),
                                         A("imagemPath", "string", "0..1"), A("criadoEm", "DateTime")])
    k("conv", 330, 300, 220, "Conversa", [A("id", "UUID")])
    k("usu", 640, 300, 250, "Usuario", [A("id", "UUID"), A("email", "string"), A("criadoEm", "DateTime")],
      nota="conta do Supabase Auth", destaque=True)

    k("hor", 30, 560, 230, "HorarioDisponivel", [A("id", "UUID"), A("diaSemana", "int"), A("horaInicio", "Time"),
                                                 A("horaFim", "Time")])
    k("barb", 640, 560, 250, "Barbeiro", [A("id", "UUID"), A("nome", "string"), A("especialidade", "string", "0..1"),
                                          A("fotoUrl", "string", "0..1"), A("ativo", "boolean"), A("criadoEm", "DateTime")])
    k("ag", 960, 520, 250, "Agendamento", [A("id", "UUID"), A("dataHora", "DateTime"), A("status", "StatusAgendamento"),
                                           A("preco", "Decimal", "0..1"), A("duracaoMin", "int", "0..1"),
                                           A("ativoInicialMin", "int", "0..1"), A("pausaMin", "int", "0..1"),
                                           A("ativoFinalMin", "int", "0..1"), A("margemMin", "int", "0..1"),
                                           A("observacoes", "string", "0..1"), A("horarioDefinidoEm", "DateTime", "0..1"),
                                           A("criadoEm", "DateTime"), A("atualizadoEm", "DateTime")], destaque=True)
    k("aval", 1270, 580, 220, "Avaliacao", [A("id", "UUID"), A("nota", "int"), A("comentario", "string", "0..1"),
                                            A("criadoEm", "DateTime")])
    k("serv", 640, 800, 250, "Servico", [A("id", "UUID"), A("nome", "string"), A("descricao", "string", "0..1"),
                                         A("preco", "Decimal"), A("duracaoMin", "int"), A("comPausa", "boolean"),
                                         A("ativoInicialMin", "int", "0..1"), A("pausaMin", "int", "0..1"),
                                         A("ativoFinalMin", "int", "0..1"), A("margemMin", "int"), A("ativo", "boolean"),
                                         A("criadoEm", "DateTime")])
    k("comp", 1240, 900, 240, "ComponenteServico", [A("codigo", "string"), A("nome", "string")])

    # associacoes (ponta a -> ponta b)
    assoc(d, [(705, 300), (705, 250), (155, 250), (155, 205)], "1", "1", tipo="comp", lado_a=-1, lado_b=1)
    assoc(d, [(750, 300), (750, 220), (430, 220), (430, 120)], "1", "1..*", tipo="comp", lado_a=1, lado_b=-1)
    assoc(d, [(800, 300), (800, 205)], "1", "0..*", "registra", lado_a=-1, lado_b=1, pos_nome=(836, 250))
    assoc(d, [(890, 320), (1060, 320), (1060, 154)], "1", "0..*", "salva", lado_a=-1, lado_b=-1, pos_nome=(990, 308))
    assoc(d, [(640, 345), (550, 345)], "1", "0..*", lado_a=1, lado_b=-1)
    assoc(d, [(330, 345), (260, 345)], "1", "0..*", tipo="comp", lado_a=-1, lado_b=1)
    assoc(d, [(655, 300), (655, 272), (100, 272), (100, 300)], "1", "0..*", "envia ▸", lado_a=1, lado_b=1,
          pos_nome=(300, 262))
    assoc(d, [(765, 411), (765, 560)], "1", "0..1", "contaDeAcesso", lado_a=1, lado_b=-1, pos_nome=(810, 486))
    assoc(d, [(440, 363), (440, 600), (640, 600)], "0..*", "1", "barbeiro da conversa", lado_a=1, lado_b=1,
          pos_nome=(540, 588))
    d.texto(574, 322, "cliente", "i", "font-size:10.5px;color:#3f3f3f")
    assoc(d, [(640, 655), (260, 655)], "1", "0..*", "atende em", tipo="comp", lado_a=1, lado_b=-1, pos_nome=(360, 643))
    assoc(d, [(890, 380), (1050, 380), (1050, 520)], "1", "0..*", "solicita ▸", lado_a=1, lado_b=1,
          pos_nome=(970, 368))
    assoc(d, [(890, 620), (960, 620)], "1", "0..*", lado_a=-1, lado_b=1)
    assoc(d, [(765, 708), (765, 800)], "0..*", "0..*", "oferece", lado_a=1, lado_b=-1, pos_nome=(810, 754))
    assoc(d, [(890, 850), (1085, 850), (1085, 787)], "1", "0..*", lado_a=-1, lado_b=1)
    assoc(d, [(890, 960), (1240, 960)], "0..*", "1..*", "composto de", lado_a=-1, lado_b=1)
    assoc(d, [(1210, 640), (1270, 640)], "1", "0..1", tipo="comp", lado_a=-1, lado_b=1)

    legenda(d, 30, 900, [
        ('<svg width="34" height="12"><path d="M1,6 L33,6" stroke="#6b6b6b" stroke-width="1.4"/></svg>', "associação"),
        ('<svg width="34" height="12"><path d="M1,6 L10,1 L19,6 L10,11 z" fill="#3f3f3f"/><path d="M19,6 L33,6" stroke="#6b6b6b" stroke-width="1.4"/></svg>', "composição (o todo fica no losango)"),
        ('<span style="display:inline-block;width:34px;height:12px;border:1.3px solid #65a30d;border-radius:3px"></span>', "classes centrais"),
    ], largura=260)
    return d


def montar_4b():
    d = Diagrama("Figura05-Classes-financeiro-notificacoes", 1510, 1100)
    ref = dict(ref=True, nota="ver Figura 4")
    classe(d, "ag", 330, 30, 230, "Agendamento", [A("dataHora", "DateTime"), A("status", "StatusAgendamento"),
                                                   A("preco", "Decimal", "0..1")], **ref)
    classe(d, "usu", 1000, 30, 220, "Usuario", [A("id", "UUID"), A("email", "string")], **ref)
    classe(d, "pag", 330, 220, 250, "Pagamento", [
        A("id", "UUID"), A("metodo", "MetodoPagamento"), A("status", "StatusPagamento"), A("valorOriginal", "Decimal"),
        A("desconto", "Decimal"), A("valor", "Decimal"), A("valorReembolsado", "Decimal"), A("taxa", "Decimal"),
        A("formaPresencial", "string", "0..1"), A("provedorPagamentoId", "string", "0..1"),
        A("pixCopiaCola", "string", "0..1"), A("expiraEm", "DateTime", "0..1"), A("criadoEm", "DateTime"),
        A("aprovadoEm", "DateTime", "0..1")], destaque=True)
    classe(d, "aud", 30, 220, 230, "AuditoriaPagamento", [
        A("id", "long"), A("evento", "string"), A("statusAnterior", "StatusPagamento", "0..1"),
        A("statusNovo", "StatusPagamento", "0..1"), A("valor", "Decimal", "0..1"), A("origem", "string"),
        A("registradoEm", "DateTime")])
    classe(d, "reemb", 30, 420, 230, "Reembolso", [A("id", "UUID"), A("valor", "Decimal"), A("motivo", "string", "0..1"),
                                                   A("reembolsadoEm", "DateTime")])
    classe(d, "lanc", 330, 600, 250, "LancamentoFinanceiro", [
        A("id", "long"), A("tipo", "TipoLancamento"), A("competencia", "Date"), A("valorOriginal", "Decimal"),
        A("desconto", "Decimal"), A("valorPago", "Decimal"), A("percentualComissao", "Decimal"),
        A("valorComissao", "Decimal"), A("valorBarbearia", "Decimal"), A("taxaMeio", "Decimal"),
        A("calculadoEm", "DateTime")], destaque=True)
    classe(d, "serv", 30, 900, 230, "Servico", [A("id", "UUID"), A("nome", "string"), A("preco", "Decimal")], **ref)
    classe(d, "barb", 330, 900, 230, "Barbeiro", [A("id", "UUID"), A("nome", "string")], **ref)
    classe(d, "alt", 620, 900, 220, "AlteracaoComissao", [A("id", "long"), A("percentual", "Decimal", "0..1"),
                                                          A("alteradoEm", "DateTime")])
    classe(d, "pcom", 880, 880, 230, "PagamentoComissao", [
        A("id", "UUID"), A("semanaInicio", "Date"), A("valor", "Decimal"), A("metodo", "string"),
        A("comprovante", "string", "0..1"), A("observacoes", "string", "0..1"), A("pagoEm", "DateTime")])
    enum(d, "e1", 640, 300, 200, "MetodoPagamento", ["pix", "cartao", "presencial"])
    enum(d, "e2", 640, 430, 200, "TipoLancamento", ["servico", "reembolso", "cancelamento"])
    enum(d, "e3", 640, 560, 200, "StatusPagamento", ["pending", "approved", "rejected", "expired", "refunded",
                                                     "partially_refunded", "canceled"])

    classe(d, "not", 900, 220, 300, "Notificacao", [
        A("id", "UUID"), A("tipo", "string"), A("status", "string"), A("dados", "JSON"), A("tentativas", "int"),
        A("proximaTentativa", "DateTime"), A("expiraEm", "DateTime"), A("criadaEm", "DateTime"),
        A("enviadaEm", "DateTime", "0..1"), A("lidaEm", "DateTime", "0..1")], destaque=True)
    classe(d, "env", 900, 520, 300, "EnvioNotificacao", [
        A("id", "UUID"), A("status", "string"), A("ticketId", "string", "0..1"), A("erro", "string", "0..1"),
        A("enviadoEm", "DateTime", "0..1"), A("reciboEm", "DateTime", "0..1")])
    classe(d, "disp", 1250, 520, 220, "DispositivoPush", [
        A("id", "UUID"), A("token", "string"), A("plataforma", "string"), A("ativo", "boolean"),
        A("criadoEm", "DateTime"), A("desativadoEm", "DateTime", "0..1")])
    classe(d, "pref", 1250, 720, 235, "PreferenciaNotificacao", [
        A("cancelamentos", "boolean"), A("mensagens", "boolean"), A("novosAgendamentos", "boolean"),
        A("lembretes", "boolean", "0..1"), A("lembreteMinutos", "int")])

    # financeiro
    assoc(d, [(445, 141), (445, 220)], "1", "0..*", lado_a=1, lado_b=-1)
    assoc(d, [(1000, 100), (610, 100), (610, 260), (580, 260)], "1", "0..*", "paga ▸", lado_a=1, lado_b=1,
          pos_nome=(800, 88))
    assoc(d, [(330, 270), (260, 270)], "1", "0..*", "histórico", lado_a=-1, lado_b=1, pos_nome=(295, 258))
    assoc(d, [(330, 470), (260, 470)], "1", "0..*", tipo="comp", lado_a=-1, lado_b=1)
    assoc(d, [(455, 504), (455, 600)], "1", "0..*", "gera", lado_a=1, lado_b=-1, pos_nome=(484, 552))
    assoc(d, [(145, 534), (145, 700), (330, 700)], "0..1", "0..1", lado_a=1, lado_b=-1)
    assoc(d, [(330, 760), (15, 760), (15, 85), (330, 85)], "0..*", "1", "competência do agendamento", lado_a=-1,
          lado_b=1, pos_nome=(170, 73))
    assoc(d, [(330, 815), (145, 815), (145, 900)], "0..*", "1", lado_a=1, lado_b=1)
    assoc(d, [(455, 833), (455, 900)], "0..*", "1", lado_a=1, lado_b=-1)
    assoc(d, [(560, 940), (620, 940)], "0..1", "0..*", lado_a=-1, lado_b=1)
    assoc(d, [(445, 994), (445, 1070), (995, 1070), (995, 1045)], "1", "0..*", "recebe comissão", lado_a=1, lado_b=1,
          pos_nome=(720, 1058))
    # notificacoes
    assoc(d, [(1050, 124), (1050, 220)], "1", "0..*", "destinatário", lado_a=1, lado_b=-1, pos_nome=(1100, 172))
    assoc(d, [(1050, 436), (1050, 520)], "1", "0..*", tipo="comp", lado_a=1, lado_b=-1)
    assoc(d, [(1250, 594), (1200, 594)], "0..1", "0..*", lado_a=-1, lado_b=1)
    assoc(d, [(1220, 80), (1370, 80), (1370, 520)], "1", "0..*", lado_a=-1, lado_b=1)
    assoc(d, [(1220, 50), (1494, 50), (1494, 696), (1440, 696), (1440, 720)], "1", "0..1", lado_a=-1, lado_b=-1)

    d.div(None, 900, 700, 320, 92,
          '<div style="font-size:11px;line-height:1.35;color:#3f3f3f"><b>Nota.</b> Cada notificação aponta para um '
          'agendamento, uma conversa ou uma mensagem, conforme o tipo. AlteracaoComissao sem barbeiro = percentual '
          'padrão da barbearia.</div>', "card", "border-style:dashed")
    return d


if __name__ == "__main__":
    montar_4a().salvar()
    montar_4b().salvar()
