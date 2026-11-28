"""Apendice H - Diagramas de classes participantes (boundary / control / entity)."""
from base import Diagrama, TEXTO, TEXTO_2, VERDE, VERDE_FUNDO, VERDE_LINHA, esc

COR_EST = {"boundary": "#eef4fb", "control": "#fdf6e3", "entity": VERDE_FUNDO}
BORDA_EST = {"boundary": "#6b8db5", "control": "#c9a24a", "entity": VERDE_LINHA}


def icone(est):
    c = BORDA_EST[est]
    if est == "boundary":
        return (f'<svg width="24" height="16" viewBox="0 0 24 16"><path d="M2,2 L2,14 M2,8 L8,8" stroke="{c}" stroke-width="1.6"/>'
                f'<circle cx="15" cy="8" r="6" fill="#fff" stroke="{c}" stroke-width="1.6"/></svg>')
    if est == "control":
        return (f'<svg width="18" height="16" viewBox="0 0 18 16"><circle cx="9" cy="9" r="6" fill="#fff" stroke="{c}" stroke-width="1.6"/>'
                f'<path d="M8,0.5 L12,3 L8,5.5" fill="none" stroke="{c}" stroke-width="1.6"/></svg>')
    return (f'<svg width="18" height="16" viewBox="0 0 18 16"><circle cx="9" cy="7" r="6" fill="#fff" stroke="{c}" stroke-width="1.6"/>'
            f'<path d="M3,15 L15,15" stroke="{c}" stroke-width="1.6"/></svg>')


def caixa(d, id_, x, y, w, est, nome, ops):
    h = 40 + (len(ops) * 16 + 12 if ops else 0)
    ic = f'<div style="position:absolute;right:8px;top:7px">{icone(est)}</div>'
    corpo = ""
    if ops:
        corpo = ('<div style="padding:5px 10px;font-size:11px;line-height:16px;color:#262626">'
                 + "".join(f'<div style="white-space:nowrap">+ {esc(o)}</div>' for o in ops) + "</div>")
    d.div(id_, x, y, w, h,
          f'{ic}<div style="background:{COR_EST[est]};border-bottom:{"1px solid " + BORDA_EST[est] if ops else "0"};'
          f'text-align:center;padding:4px 26px 4px;height:{"40px" if ops else "100%"};border-radius:{"6px 6px 0 0" if ops else "6px"}">'
          f'<div style="font-size:9.5px;color:{TEXTO_2}">«{est}»</div>'
          f'<div style="font-weight:700;font-size:12.5px">{esc(nome)}</div></div>{corpo}',
          "", f"background:#fff;border:1.4px solid {BORDA_EST[est]};border-radius:7px")
    return h


def boneco(d, cx, cy, nome):
    t = cy - 34
    d.registrar(nome, cx - 18, t, 36, 60)
    d.svg_extra(f'<g stroke="#3f3f3f" stroke-width="2" fill="none"><circle cx="{cx}" cy="{t + 8}" r="7.5" fill="#fff"/>'
                f'<path d="M{cx},{t + 16} L{cx},{t + 36} M{cx - 14},{t + 22} L{cx + 14},{t + 22} M{cx},{t + 36} '
                f'L{cx - 11},{t + 52} M{cx},{t + 36} L{cx + 11},{t + 52}"/></g>')
    d.partes.append(f'<div class="lbl" style="left:{cx}px;top:{t + 64}px;transform:translate(-50%,-50%);'
                    f'font-weight:700;font-size:12px;text-align:center">{esc(nome)}</div>')


def cp(nome_arq, titulo, atores, fronteiras, controles, entidades, ligacoes, externos=(), atores_dir=()):
    """atores / atores_dir: nomes. fronteiras/controles: (id, nome, ops). entidades: (id, nome) ou (id, nome, 'boundary')."""
    X_AT, X_B, W_B, X_C, W_C, X_E, W_E = 70, 150, 300, 520, 380, 970, 250
    tem_dir = bool(atores_dir)
    W = X_E + W_E + (150 if tem_dir else 40)
    # alturas
    hb = [40 + len(o) * 16 + 12 for _, _, o in fronteiras]
    hc = [40 + len(o) * 16 + 12 for _, _, o in controles]
    he = [40 for _ in entidades]
    gap_b, gap_e = 40, 22
    alt_b = sum(hb) + gap_b * (len(hb) - 1)
    alt_c = sum(hc) + gap_b * (len(hc) - 1)
    alt_e = sum(he) + gap_e * (len(he) - 1)
    alt_a = len(atores) * 110
    miolo = max(alt_b, alt_c, alt_e, alt_a, 200)
    topo = 70
    H = topo + miolo + 50
    d = Diagrama(nome_arq, W, H)
    d.container(None, 14, 14, W - 28, H - 28, "classes participantes", titulo)

    def coluna(itens, alturas, gap, x, w, est_padrao):
        total = sum(alturas) + gap * (len(alturas) - 1)
        y = topo + (miolo - total) / 2
        for item, h in zip(itens, alturas):
            if est_padrao == "entity":
                id_, nome = item[0], item[1]
                est = item[2] if len(item) > 2 else "entity"
                caixa(d, id_, x, y, w, est, nome, [])
            else:
                id_, nome, ops = item
                caixa(d, id_, x, y, w, est_padrao, nome, ops)
            y += h + gap

    coluna(fronteiras, hb, gap_b, X_B, W_B, "boundary")
    coluna(controles, hc, gap_b, X_C, W_C, "control")
    coluna(entidades, he, gap_e, X_E, W_E, "entity")
    # atores
    passo = miolo / len(atores)
    for i, a in enumerate(atores):
        boneco(d, X_AT, topo + passo * (i + 0.5), a)
    if tem_dir:
        passo = miolo / len(atores_dir)
        for i, a in enumerate(atores_dir):
            boneco(d, W - 70, topo + passo * (i + 0.5), a)

    for a, b in ligacoes:
        xa, ya, wa, ha = d.caixas[a]
        xb, yb, wb, hb_ = d.caixas[b]
        if xb > xa:
            p1, p2 = (xa + wa, ya + ha / 2), (xb, yb + hb_ / 2)
        else:
            p1, p2 = (xa, ya + ha / 2), (xb + wb, yb + hb_ / 2)
        if a in atores or a in atores_dir:
            p1 = (xa + (wa if xb > xa else 0) + (4 if xb > xa else -4), ya + 30)
        if b in atores or b in atores_dir:
            p2 = (xb + (0 if xb > xa else wb) + (-4 if xb > xa else 4), yb + 30)
        d.linha([p1, p2], atras=False, cor="#5a5a5a", largura=1.2)
    return d


def todos():
    E = "boundary"
    yield cp("Figura22-CP01-Agendar-horario", "CP01 – Agendar horário (CDU 05 e 06)", ["Cliente"],
             [("b", "TelaAgendamento", ["exibirBarbeiros()", "exibirServicos()", "exibirDatas()", "exibirHorarios()",
                                        "exibirResumo()", "confirmar()"])],
             [("c", "ControladorAgendamento", ["listarBarbeirosAtivos()", "listarServicosDoBarbeiro(barbeiroId)",
                                               "consultarHorariosLivres(barbeiroId, servicoId, data)",
                                               "criarAgendamento(clienteId, barbeiroId, servicoId, dataHora)"])],
             [("e1", "Barbeiro"), ("e2", "Servico"), ("e3", "ComponenteServico"), ("e4", "HorarioDisponivel"),
              ("e5", "Agendamento"), ("e6", "Notificacao")],
             [("Cliente", "b"), ("b", "c")] + [("c", f"e{i}") for i in range(1, 7)])
    yield cp("Figura23-CP02-Consultar-e-cancelar-agendamentos", "CP02 – Consultar e cancelar agendamentos (CDU 07 e 08)",
             ["Cliente"],
             [("b", "TelaMeusAgendamentos", ["exibirReservas()", "exibirHistorico()", "cancelar(agendamentoId)",
                                             "abrirChat(agendamentoId)"])],
             [("c", "ControladorAgendamentosCliente", ["concluirAgendamentosPassados()", "listarAgendamentos(clienteId)",
                                                       "cancelarAgendamento(agendamentoId)"])],
             [("e1", "Agendamento"), ("e2", "Barbeiro"), ("e3", "Servico"), ("e4", "Avaliacao"), ("e5", "Mensagem"),
              ("e6", "Notificacao")],
             [("Cliente", "b"), ("b", "c")] + [("c", f"e{i}") for i in range(1, 7)])
    yield cp("Figura24-CP03-Avaliar-atendimento", "CP03 – Avaliar atendimento (CDU 09)", ["Cliente"],
             [("b", "TelaAvaliacao", ["exibirNota()", "informarComentario()", "enviar()"])],
             [("c", "ControladorAvaliacao", ["verificarElegibilidade(agendamentoId)",
                                             "registrarAvaliacao(agendamentoId, nota, comentario)",
                                             "consultarNotasBarbeiros()"])],
             [("e1", "Agendamento"), ("e2", "Avaliacao"), ("e3", "Barbeiro")],
             [("Cliente", "b"), ("b", "c"), ("c", "e1"), ("c", "e2"), ("c", "e3")])
    yield cp("Figura25-CP04-Questionario-e-recomendacoes", "CP04 – Questionário e recomendações (CDU 10, 12 e 26)",
             ["Cliente"],
             [("b1", "TelaQuestionario", ["exibirPerguntas()", "responder(opcao)"]),
              ("b2", "TelaRecomendacoes", ["exibirCortes(formato)", "exibirJustificativas()"])],
             [("c", "ControladorRecomendacao", ["calcularFormato(respostas)", "salvarFormato(formato)",
                                                "obterRecomendacoes(formato)"])],
             [("e1", "Perfil"), ("e2", "CatalogoDeCortes")],
             [("Cliente", "b1"), ("Cliente", "b2"), ("b1", "c"), ("b2", "c"), ("c", "e1"), ("c", "e2")])
    yield cp("Figura26-CP05-Visagismo-por-foto", "CP05 – Visagismo por foto com IA (CDU 11, 13, 28 e 34)", ["Cliente"],
             [("b", "TelaVisagismo", ["exibirAvisoDePrivacidade()", "capturarFoto()", "escolherPreferencias()",
                                      "exibirResultado()", "exibirSimulacao()", "salvarAnalise()"])],
             [("c1", "ControladorConsentimento", ["consultarConsentimento(finalidade)", "registrarConsentimento()"]),
              ("c2", "ControladorVisagismo", ["conferirCota(tipo)", "analisar(foto, preferencias)",
                                              "gerarSimulacao(foto, analise)", "salvarAnalise(resultado, foto)"])],
             [("e1", "Consentimento"), ("e2", "AnaliseVisagismo"), ("e3", "InterfaceServicoIA", E)],
             [("Cliente", "b"), ("b", "c1"), ("b", "c2"), ("c1", "e1"), ("c2", "e2"), ("c2", "e3"),
              ("e3", "Serviço de IA")], atores_dir=["Serviço de IA"])
    yield cp("Figura27-CP06-Trocar-mensagens", "CP06 – Trocar mensagens (CDU 15 e 29)", ["Cliente", "Barbeiro"],
             [("b", "TelaChat", ["exibirMensagens()", "enviarTexto()", "exibirImagemCompartilhada()"])],
             [("c", "ControladorChat", ["localizarOuCriarConversa(clienteId, barbeiroId)", "listarMensagens(conversaId)",
                                        "marcarComoLidas(conversaId)", "enviarMensagem(conversaId, conteudo)",
                                        "compartilharAnalise(analiseId)"])],
             [("e1", "Conversa"), ("e2", "Mensagem"), ("e3", "AnaliseVisagismo"), ("e4", "Notificacao")],
             [("Cliente", "b"), ("Barbeiro", "b"), ("b", "c")] + [("c", f"e{i}") for i in range(1, 5)])
    yield cp("Figura28-CP07-Painel-e-agenda-do-barbeiro", "CP07 – Painel e agenda do barbeiro, cancelamento e falta (CDU 16 e 17)",
             ["Barbeiro"],
             [("b1", "TelaPainelBarbeiro", ["exibirResumoDoDia()", "exibirDesempenho(periodo)", "exibirComissoes()"]),
              ("b2", "TelaAgendaBarbeiro", ["exibirPorDia()", "exibirProximos()", "exibirHistorico()", "cancelar()",
                                            "registrarFalta()"])],
             [("c", "ControladorAgendaBarbeiro", ["concluirAgendamentosPassados()", "listarAgendamentos(barbeiroId, modo)",
                                                  "meuFinanceiro(periodo)", "meuDesempenho(periodo)",
                                                  "cancelarOuRegistrarFalta(agendamentoId)"])],
             [("e1", "Agendamento"), ("e2", "LancamentoFinanceiro"), ("e3", "PagamentoComissao"), ("e4", "Avaliacao"),
              ("e5", "Notificacao")],
             [("Barbeiro", "b1"), ("Barbeiro", "b2"), ("b1", "c"), ("b2", "c")] + [("c", f"e{i}") for i in range(1, 6)])
    yield cp("Figura29-CP08-Gerenciar-horarios", "CP08 – Gerenciar horários de atendimento (CDU 18)",
             ["Barbeiro", "Administrador"],
             [("b1", "TelaHorarios", ["adicionarPeriodo(dia, inicio, fim)", "removerPeriodo(id)"]),
              ("b2", "TelaAgendaSemanal", ["configurarSemana(dias, inicio, fim, almoco)"])],
             [("c", "ControladorHorarios", ["listarPeriodos(barbeiroId)", "validarPeriodo(inicio, fim)",
                                            "salvarPeriodos(barbeiroId, periodos)"])],
             [("e1", "HorarioDisponivel"), ("e2", "Barbeiro")],
             [("Barbeiro", "b1"), ("Administrador", "b2"), ("b1", "c"), ("b2", "c"), ("c", "e1"), ("c", "e2")])
    yield cp("Figura30-CP09-Gerenciar-barbeiros-e-servicos", "CP09 – Gerenciar barbeiros e serviços (CDU 22, 23 e 32)",
             ["Administrador"],
             [("b1", "TelaBarbeiros", ["listar()", "cadastrar(dados)", "alternarAtivo(id)", "vincularServicos(id)"]),
              ("b2", "TelaServicos", ["cadastrarServico(dados)", "editarEtapas(servicoId)", "definirComponentes()"])],
             [("c1", "ControladorBarbeiros", ["criarBarbeiro(dados)", "excluirBarbeiro(id)", "alternarAtivo(id)"]),
              ("c2", "ControladorServicos", ["salvarServico(dados)", "configurarEtapas(servicoId, etapas)",
                                             "vincularServico(barbeiroId, servicoId)"])],
             [("e1", "Barbeiro"), ("e2", "Perfil"), ("e3", "PapelUsuario"), ("e4", "Servico"), ("e5", "ComponenteServico"),
              ("e6", "BarbeiroServico")],
             [("Administrador", "b1"), ("Administrador", "b2"), ("b1", "c1"), ("b1", "c2"), ("b2", "c2"),
              ("c1", "e1"), ("c1", "e2"), ("c1", "e3"), ("c2", "e4"), ("c2", "e5"), ("c2", "e6")])
    yield cp("Figura31-CP10-Autenticar-se", "CP10 – Autenticar-se e recuperar senha (CDU 02 e 03)", ["Usuário"],
             [("b", "TelaLogin", ["informarCredenciais(email, senha)", "entrarComGoogle()", "recuperarSenha(email)"])],
             [("c", "ControladorAutenticacao", ["autenticar(email, senha)", "consultarPapeis(userId)",
                                                "recusaDaArea(papeis, area)", "encerrarSessao()"])],
             [("e1", "Usuario"), ("e2", "PapelUsuario"), ("e3", "Perfil"), ("e4", "InterfaceSupabaseAuth", E)],
             [("Usuário", "b"), ("b", "c"), ("c", "e1"), ("c", "e2"), ("c", "e3"), ("c", "e4")])
    yield cp("Figura32-CP11-Painel-administrativo", "CP11 – Painel administrativo (CDU 21, 24 e 25)", ["Administrador"],
             [("b1", "TelaDashboardAdmin", ["exibirIndicadores()", "exibirComissoesAPagar()", "exibirRecentes()"]),
              ("b2", "TelaUsuarios", ["listarUsuarios()"])],
             [("c", "ControladorPainelAdmin", ["concluirAgendamentosPassados()", "contarAgendamentos()",
                                               "resumoFinanceiro(periodo)", "saldoDeComissoes()", "listarPerfis()"])],
             [("e1", "Agendamento"), ("e2", "Barbeiro"), ("e3", "Perfil"), ("e4", "LancamentoFinanceiro"),
              ("e5", "PagamentoComissao")],
             [("Administrador", "b1"), ("Administrador", "b2"), ("b1", "c"), ("b2", "c")] +
             [("c", f"e{i}") for i in range(1, 6)])
    yield cp("Figura33-CP12-Pagar-atendimento", "CP12 – Pagar atendimento (CDU 31)", ["Cliente"],
             [("b", "TelaPagamento", ["exibirFormas()", "escolherForma(metodo)", "exibirPix()", "abrirLinkDoCartao()"])],
             [("c", "ControladorPagamentos", ["formasDisponiveis()", "iniciarPagamento(agendamentoId, metodo)",
                                              "processarWebhook(evento)", "sincronizar(pagamentoId)"])],
             [("e1", "Pagamento"), ("e2", "AuditoriaPagamento"), ("e3", "Agendamento"),
              ("e4", "InterfaceMercadoPago", E)],
             [("Cliente", "b"), ("b", "c"), ("c", "e1"), ("c", "e2"), ("c", "e3"), ("c", "e4"),
              ("e4", "Mercado Pago")], atores_dir=["Mercado Pago"])
    yield cp("Figura34-CP13-Financeiro-e-comissoes", "CP13 – Gerenciar financeiro e comissões (CDU 33)", ["Administrador"],
             [("b1", "TelaFinanceiro", ["filtrarPeriodo()", "registrarPagamento()", "reembolsar()", "verHistorico()"]),
              ("b2", "TelaComissoes", ["configurarPercentual()", "fecharSemana()", "registrarPagamentoComissao()"])],
             [("c", "ControladorFinanceiro", ["resumo(periodo)", "registrarPagamentoPresencial(agendamentoId, forma)",
                                              "registrarReembolso(pagamentoId, valor)",
                                              "configurarComissao(barbeiroId, percentual)", "fechamentoSemanal(semana)",
                                              "registrarPagamentoComissao(dados)"])],
             [("e1", "Pagamento"), ("e2", "Reembolso"), ("e3", "LancamentoFinanceiro"), ("e4", "AlteracaoComissao"),
              ("e5", "PagamentoComissao"), ("e6", "AuditoriaPagamento")],
             [("Administrador", "b1"), ("Administrador", "b2"), ("b1", "c"), ("b2", "c")] +
             [("c", f"e{i}") for i in range(1, 7)])
    yield cp("Figura35-CP14-Notificacoes", "CP14 – Enviar e consultar notificações (CDU 27 e 30)", ["Cliente", "Barbeiro"],
             [("b", "TelaCentralNotificacoes", ["exibirSino()", "listarAvisos()", "abrirAviso(id)",
                                                "marcarTodasComoLidas()"])],
             [("c1", "ControladorNotificacoes", ["contarNaoLidas()", "listar()", "marcarComoLida(id)",
                                                 "registrarDispositivo(token)"]),
              ("c2", "ServicoEnvioNotificacoes", ["reservarPendentes()", "enviarPush(aviso)", "conferirRecibos()"])],
             [("e1", "Notificacao"), ("e2", "EnvioNotificacao"), ("e3", "DispositivoPush"),
              ("e4", "PreferenciaNotificacao"), ("e5", "InterfaceExpoPush", E)],
             [("Cliente", "b"), ("Barbeiro", "b"), ("b", "c1"), ("c1", "e1"), ("c1", "e3"), ("c1", "e4"),
              ("c2", "e1"), ("c2", "e2"), ("c2", "e5"), ("e5", "Serviço de push")], atores_dir=["Serviço de push"])


if __name__ == "__main__":
    for d in todos():
        d.salvar()
