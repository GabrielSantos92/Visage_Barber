"""Figura 1 - Arquitetura (diagrama de componentes), modo claro.

versao "original": mesmo conteudo da imagem escura enviada pelo usuario.
versao "atualizada": com o que mudou depois (pagamentos, notificacoes, privacidade).
"""
from base import Diagrama, interface, legenda, ic_interface, ic_linha, esc


def montar(atualizada=False):
    nome = "Figura01-Arquitetura-componentes" + ("-atualizada" if atualizada else "")
    d = Diagrama(nome, 1720, 1060)

    # ---------------- Expo Push (externo)
    d.card("expo", 20, 60, 200, 92, "Expo Push",
           "notificações no aparelho" + (" (via Firebase FCM)" if atualizada else ""), estereotipo="externo", externo=True)

    # ---------------- App mobile
    d.container("mob", 244, 20, 626, 380, "aplicação", "App Mobile · barber-mobile")
    c1, c2, cw = 266, 572, 280
    mob = [
        ("root", c1, 58, "RootNavigator", "escolhe a navegação pelo papel do usuário"),
        ("tcli", c2, 58, "Telas do cliente", "agendar, agenda, visagismo, pagamento, perfil" if atualizada else "agendar, agenda, visagismo, perfil"),
        ("tbar", c1, 164, "Telas do barbeiro", "painel, agenda, horários, serviços, perfil" if atualizada else "agenda, horários, serviços, perfil"),
        ("tadm", c2, 164, "Telas do admin", "painel, financeiro, barbeiros, usuários" if atualizada else "métricas, barbeiros, usuários"),
        ("mctx", c1, 270, "AuthContext / ThemeContext", "sessão, papel e tema claro/escuro"),
        ("mlib", c2, 270, "lib (api, disponibilidade...)", "HTTP, horários, push e central de avisos" if atualizada else "HTTP, horários, push, WhatsApp"),
    ]
    for id_, x, y, t, s in mob:
        d.card(id_, x, y, cw, 90, t, esc(s))

    # ---------------- Web
    d.container("web", 902, 20, 798, 380, "aplicação", "Aplicação Web · cut-advisor-pro")
    w1, w2, ww = 926, 1316, 360
    web = [
        ("rotas", w1, 58, "Rotas + ProtectedRoute", "react-router, acesso por papel"),
        ("pcli", w2, 58, "Páginas do cliente", "agendar, catálogo, visagismo, pagamento" if atualizada else "agendar, catálogo, visagismo"),
        ("pbar", w1, 164, "Agenda do barbeiro", "painel do barbeiro e agenda semanal" if atualizada else "agenda semanal e dashboard"),
        ("padm", w2, 164, "Admin", "barbeiros, serviços, usuários, financeiro e comissões" if atualizada else "barbeiros, serviços, usuários"),
        ("wctx", w1, 270, "AuthContext", "sessão, login por área e Google OAuth" if atualizada else "sessão, login e Google OAuth"),
        ("wlib", w2, 270, "lib (api, agendaSemanal...)", "HTTP, horários, financeiro" if atualizada else "HTTP, horários, WhatsApp"),
    ]
    for id_, x, y, t, s in web:
        d.card(id_, x, y, ww, 90, t, esc(s))

    # ---------------- Backend
    d.container("back", 20, 476, 850, 420, "serviço", "Backend API · Node.js + Express")
    b1, bw1, b2, bw2 = 42, 400, 498, 350
    if atualizada:
        esq = [
            ("rauth", 520, 62, "AuthRouter", "/api/auth · recuperar senha", False),
            ("radm", 588, 62, "AdminRouter", "/api/admin · requireAdmin", False),
            ("rrec", 656, 62, "RecommendationRouter", "/api/recommendation · regras", False),
            ("rpag", 724, 62, "Pagamentos · Notificações · Privacidade", "/api/pagamentos · /api/notificacoes · /api/privacidade", False),
            ("rvis", 792, 80, "VisagismoRouter", "/api/visagismo · IA em 2 etapas, com cota", True),
        ]
    else:
        esq = [
            ("rauth", 524, 76, "AuthRouter", "/api/auth · cadastro, recuperar senha", False),
            ("radm", 612, 76, "AdminRouter", "/api/admin · requireAdmin", False),
            ("rrec", 700, 76, "RecommendationRouter", "/api/recommendation · regras", False),
            ("rvis", 788, 86, "VisagismoRouter", "/api/visagismo · IA em 2 etapas", True),
        ]
    for id_, y, h, t, s, hl in esq:
        d.card(id_, b1, y, bw1, h, t, esc(s), destaque=hl)
    dir_ = [
        ("srec", 524, "RecuperacaoSenha + LimiteTaxa", "limite por IP e por e-mail"),
        ("sbar", 594, "BarbeirosService", "exclui só sem agendamentos"),
        ("sgem", 670, "GeminiService", "análise JSON + prompt de edição"),
        ("simg", 740, "ImagemService (sharp)", "alinhar, máscara e composição"),
        ("srep", 810, "ReplicateClient", "predições com nova tentativa"),
    ]
    for id_, y, t, s in dir_:
        d.card(id_, b2, y, bw2, 62, t, esc(s))

    # ---------------- Supabase
    d.container("supa", 902, 476, 798, 420, "BaaS", "Supabase")
    d.card("auth", 926, 524, 360, 96, "Supabase Auth", "GoTrue: sessões, JWT, OAuth Google")
    d.card("prest", 1316, 524, 360, 96, "PostgREST", "REST das tabelas + RPC das funções")
    d.card("stor", 926, 664, 360, 96, "Storage", "bucket privado \"visagismo\" (fotos do rosto)")
    if atualizada:
        sub_pg = ("Tabelas com RLS por papel, triggers e funções SQL (horarios_livres, validar_agendamento, "
                  "gerar_lancamentos...); pg_cron e pg_net acordam o backend")
    else:
        sub_pg = "11 tabelas, RLS por papel, triggers e funções SQL (horarios_livres, validar_agendamento...)"
    d.card("pg", 1316, 664, 360, 150, "PostgreSQL", esc(sub_pg), destaque=True)

    # ---------------- Externos
    if atualizada:
        d.card("gai", 40, 924, 250, 96, "Google AI · Gemini", "gemini-2.5-flash e gemini-3-pro-image", estereotipo="externo", externo=True)
        d.card("repl", 310, 924, 290, 96, "Replicate", "gemini-3-flash, nano-banana-pro, grounded_sam", estereotipo="externo", externo=True)
        d.card("mp", 620, 924, 250, 96, "Mercado Pago", "PIX e cartão (ambiente de teste)", estereotipo="externo", externo=True)
    else:
        d.card("gai", 40, 924, 340, 96, "Google AI · Gemini", "gemini-2.5-flash e gemini-3-pro-image", estereotipo="externo", externo=True)
        d.card("repl", 480, 924, 340, 96, "Replicate", "grounded_sam, nano-banana-pro", estereotipo="externo", externo=True)
    d.card("goa", 926, 924, 340, 96, "Google OAuth", "provedor de login da web", estereotipo="externo", externo=True)

    # ---------------- Interfaces e dependencias
    ix_rest, iy = 470, 476
    ix_pg = 1300
    interface(d, ix_rest, iy, "REST /api/*", dx=-112, dy=-18)
    interface(d, ix_pg, iy, "PostgREST · RPC · Auth", dx=14, dy=-18)
    tr = dict(tracejada=True, fim="seta")
    # App e Web -> REST (as duas dependencias se juntam antes da interface)
    d.linha([(ix_rest, 400), (ix_rest, iy - 8)], **tr)
    d.linha([(1000, 400), (1000, 432), (ix_rest, 432)], tracejada=True)
    # App e Web -> PostgREST/RPC/Auth
    d.linha([(ix_pg, 400), (ix_pg, iy - 8)], **tr)
    d.linha([(800, 400), (800, 454), (ix_pg, 454)], tracejada=True)
    # App -> Expo Push
    d.con("root", "l", "expo", "r", ta=0.35, tb=0.4, **tr)

    # Backend -> Supabase (service role)
    d.linha([(870, 690), (902, 690)], **tr)
    d.texto(872, 652, "service<br>role", "", "font-size:9.5px;color:#525252;line-height:1.1;background:none")

    # dentro do backend
    d.con("rauth", "r", "srec", "l", **tr)
    d.con("radm", "r", "sbar", "l", **tr)
    d.con("rvis", "r", "sgem", "l", ta=0.35, meio=0.5, **tr)
    d.con("rvis", "r", "simg", "l", ta=0.7, meio=0.5, **tr)
    d.linha([d.ponto("sgem", "r"), (866, 701), (866, 828), d.ponto("srep", "r", 0.3)], **tr)
    d.linha([d.ponto("simg", "r"), (858, 771), (858, 848)], tracejada=True)
    # externos
    if atualizada:
        d.linha([(165, 896), (165, 924)], **tr)              # backend -> Google AI
        d.linha([(560, 872), (560, 924)], **tr)              # ReplicateClient -> Replicate
        d.linha([(745, 896), (745, 924)], **tr)              # backend (pagamentos) -> Mercado Pago
    else:
        d.linha([(210, 896), (210, 924)], **tr)              # backend -> Google AI
        d.linha([(650, 872), (650, 924)], **tr)              # ReplicateClient -> Replicate
    d.linha([(1100, 896), (1100, 924)], **tr)                # Supabase Auth -> Google OAuth
    # PostgREST -> PostgreSQL
    d.con("prest", "b", "pg", "t", **tr)

    legenda(d, 1330, 934, [
        (ic_interface(), "interface fornecida"),
        (ic_linha(), "dependência «use»"),
    ], largura=250)
    return d


if __name__ == "__main__":
    montar(False).salvar()
    montar(True).salvar()
