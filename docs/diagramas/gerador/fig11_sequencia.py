"""Apendice E - Diagramas de sequencia SD01 a SD08 (sistema atual)."""
from sequencia import Sequencia


def sd01():
    s = Sequencia("Figura12-SD01-Realizar-agendamento", [
        ("cli", "Cliente", "", "ator"),
        ("tela", ":TelaAgendamento", "aplicativo / site", "obj"),
        ("api", ":Supabase API", "PostgREST + RPC", "obj"),
        ("pg", ":PostgreSQL", "gatilhos + RLS", "obj"),
        ("be", ":Backend", "fila de notificações", "obj"),
        ("expo", ":Expo Push", "Firebase FCM", "ext"),
    ], 1500)
    s.msg("cli", "tela", "Abre “Agendar”")
    s.msg("tela", "api", "SELECT barbeiros ativos + rpc notas_barbeiros()")
    s.msg("api", "tela", "barbeiros e nota média", "ret")
    s.msg("cli", "tela", "Escolhe o barbeiro")
    s.msg("tela", "api", "SELECT serviços do barbeiro")
    s.msg("api", "tela", "serviços (preço, duração e etapas)", "ret")
    s.msg("cli", "tela", "Escolhe o serviço e a data")
    s.msg("tela", "api", "rpc horarios_livres(barbeiro, serviço, data)")
    s.msg("api", "pg", "expediente − períodos ocupados")
    s.msg("pg", "tela", "horários livres (de 30 em 30 min)", "ret")
    s.msg("cli", "tela", "Escolhe o horário e confirma")
    s.msg("tela", "api", "INSERT agendamentos")
    s.msg("api", "pg", "BEFORE INSERT: validar_agendamento() e preço")
    s.abrir("alt", "horário livre, dentro do expediente e do limite diário")
    s.msg("pg", "pg", "AFTER INSERT: aviso ao barbeiro na fila (notificacoes)")
    s.msg("pg", "tela", "agendamento CONFIRMADO", "ret")
    s.msg("tela", "cli", "abre a escolha da forma de pagamento (SD07)", "ret")
    s.msg("pg", "be", "pg_cron + pg_net: processar a fila (assíncrono)", "async")
    s.msg("be", "expo", "push “Novo agendamento” (sem dados pessoais)", "async")
    s.senao("conflito, limite diário, serviço repetido ou fora do expediente")
    s.msg("pg", "tela", "erro (PT409, PT400 ou 23505)", "ret")
    s.msg("tela", "cli", "mensagem com o motivo", "ret")
    s.msg("tela", "tela", "recarrega os horários livres")
    s.fechar()
    return s


def sd02():
    s = Sequencia("Figura13-SD02-Autenticacao", [
        ("u", "Usuário", "", "ator"),
        ("tela", ":TelaLogin", "Área do Cliente ou do Barbeiro", "obj"),
        ("ctx", ":AuthContext", "sessão e papel", "obj"),
        ("auth", ":Supabase Auth", "GoTrue (JWT)", "obj"),
        ("api", ":Supabase API", "user_roles (RLS)", "obj"),
    ], 1300)
    s.msg("u", "tela", "Informa e-mail e senha")
    s.msg("tela", "tela", "valida os campos")
    s.msg("tela", "auth", "signInWithPassword(e-mail, senha)")
    s.abrir("alt", "credenciais válidas")
    s.msg("auth", "tela", "sessão (JWT)", "ret")
    s.msg("tela", "api", "SELECT role FROM user_roles")
    s.msg("api", "tela", "papéis da conta", "ret")
    s.msg("tela", "tela", "recusaDaArea(papéis, área)")
    s.abrir("alt", "admin ou papel da área")
    s.msg("tela", "ctx", "guarda a sessão e o papel efetivo (admin > barbeiro > cliente)")
    s.msg("ctx", "u", "abre a área do papel", "ret")
    s.senao("conta de barbeiro na Área do Cliente ou de cliente na Área do Barbeiro")
    s.msg("tela", "auth", "signOut()")
    s.msg("tela", "u", "“Entre pela área correta”", "ret")
    s.fechar()
    s.senao("credenciais inválidas")
    s.msg("auth", "tela", "erro de autenticação", "ret")
    s.msg("tela", "u", "“E-mail ou senha inválidos”", "ret")
    s.fechar()
    return s


def sd03():
    s = Sequencia("Figura14-SD03-Visagismo-por-foto", [
        ("cli", "Cliente", "", "ator"),
        ("tela", ":TelaVisagismo", "aplicativo / site", "obj"),
        ("rt", ":VisagismoRouter", "backend /api/visagismo", "obj"),
        ("gem", ":GeminiService", "análise e edição", "obj"),
        ("img", ":ImagemService", "sharp", "obj"),
        ("rep", ":Replicate", "modelos de IA", "ext"),
    ], 1500)
    s.msg("cli", "tela", "Aceita o aviso (CDU 34), escolhe preferências e envia a foto")
    s.msg("tela", "rt", "POST /analisar {imagem_base64, preferencias}")
    s.msg("rt", "rt", "confere a cota e valida as preferências")
    s.msg("rt", "gem", "analisarVisagismo(foto, preferências)")
    s.msg("gem", "rep", "gemini-3-flash (JSON com esquema)")
    s.msg("rep", "gem", "formato do rosto e recomendações", "ret")
    s.msg("gem", "rt", "análise", "ret")
    s.msg("rt", "tela", "análise em pt-BR e se a simulação se aplica", "ret")
    s.msg("tela", "cli", "formato do rosto e recomendações", "ret")
    s.abrir("opt", "simulação aplicável")
    s.msg("tela", "rt", "POST /imagem-referencia {foto, análise}")
    s.msg("rt", "img", "alinharFoto()")
    s.msg("rt", "rt", "confere a cota de imagem")
    s.abrir("par", "em paralelo")
    s.msg("img", "rep", "grounded_sam: máscara do cabelo e da barba")
    s.senao("")
    s.msg("gem", "rep", "nano-banana-pro: edição com o prompt")
    s.fechar()
    s.msg("rep", "rt", "máscara e imagem gerada", "ret")
    s.msg("rt", "img", "montarMascara() e compor() sobre a foto original")
    s.msg("img", "rt", "imagem final", "ret")
    s.msg("rt", "tela", "imagem e dados da máscara", "ret")
    s.msg("tela", "cli", "antes e depois", "ret")
    s.fechar()
    return s


def sd04():
    s = Sequencia("Figura15-SD04-Trocar-mensagens", [
        ("u", "Cliente ou Barbeiro", "", "ator"),
        ("tela", ":TelaChat", "aplicativo / site", "obj"),
        ("api", ":Supabase API", "PostgREST + RPC", "obj"),
        ("pg", ":PostgreSQL", "gatilhos + RLS", "obj"),
        ("be", ":Backend", "fila de notificações", "obj"),
        ("expo", ":Expo Push", "Firebase FCM", "ext"),
    ], 1500)
    s.msg("u", "tela", "Abre a conversa")
    s.msg("tela", "api", "localiza ou cria a conversa")
    s.msg("api", "tela", "conversa", "ret")
    s.abrir("loop", "a cada 3 s, com a tela aberta")
    s.msg("tela", "api", "SELECT mensagens da conversa")
    s.msg("api", "tela", "mensagens", "ret")
    s.msg("tela", "api", "rpc marcar_mensagens_lidas(conversa)")
    s.fechar()
    s.msg("u", "tela", "Digita e envia o texto")
    s.msg("tela", "api", "INSERT mensagens")
    s.msg("api", "pg", "RLS: só os participantes da conversa")
    s.msg("pg", "pg", "AFTER INSERT: aviso ao outro participante na fila")
    s.msg("pg", "tela", "mensagem gravada", "ret")
    s.msg("pg", "be", "pg_cron + pg_net: processar a fila (assíncrono)", "async")
    s.msg("be", "expo", "push “Nova mensagem” (sem o texto)", "async")
    return s


def sd05():
    s = Sequencia("Figura16-SD05-Cadastrar-barbeiro", [
        ("adm", "Administrador", "", "ator"),
        ("tela", ":TelaBarbeiros", "aplicativo / site", "obj"),
        ("rt", ":AdminRouter", "backend /api/admin", "obj"),
        ("auth", ":Supabase Auth", "admin API", "obj"),
        ("pg", ":PostgreSQL", "tabelas + gatilhos", "obj"),
    ], 1300)
    s.msg("adm", "tela", "Informa nome, e-mail, telefone, senha e especialidade")
    s.msg("tela", "rt", "POST /create-barbeiro (Bearer token)")
    s.msg("rt", "auth", "getUser(token)")
    s.msg("rt", "pg", "SELECT papel admin (user_roles)")
    s.abrir("alt", "sem sessão ou sem papel de admin")
    s.msg("rt", "tela", "401 ou 403", "ret")
    s.senao("admin")
    s.msg("rt", "rt", "valida campos obrigatórios e telefone")
    s.msg("rt", "auth", "admin.createUser(e-mail confirmado)")
    s.abrir("alt", "e-mail já cadastrado")
    s.msg("auth", "rt", "erro", "ret")
    s.msg("rt", "tela", "409", "ret")
    s.senao("usuário criado")
    s.msg("auth", "pg", "gatilho: cria o perfil e o papel cliente")
    s.msg("rt", "pg", "grava perfil, papel barbeiro e o registro em barbeiros")
    s.abrir("alt", "falhou o registro do barbeiro")
    s.msg("rt", "auth", "deleteUser(id)")
    s.msg("rt", "tela", "500", "ret")
    s.senao("gravado")
    s.msg("rt", "tela", "201 {user_id, barbeiro_id}", "ret")
    s.msg("tela", "adm", "atualiza a lista", "ret")
    s.fechar()
    s.fechar()
    s.fechar()
    return s


def sd06():
    s = Sequencia("Figura17-SD06-Avaliar-atendimento", [
        ("cli", "Cliente", "", "ator"),
        ("tela", ":TelaAvaliacao", "aplicativo / site", "obj"),
        ("api", ":Supabase API", "PostgREST + RPC", "obj"),
        ("pg", ":PostgreSQL", "RLS + restrições", "obj"),
    ], 1200)
    s.msg("cli", "tela", "Toca “Avaliar” em um atendimento")
    s.msg("tela", "api", "SELECT status e barbeiro do agendamento")
    s.msg("api", "tela", "agendamento", "ret")
    s.abrir("alt", "concluído e sem avaliação")
    s.msg("cli", "tela", "Informa a nota (1 a 5) e o comentário")
    s.msg("tela", "api", "INSERT avaliacoes")
    s.msg("api", "pg", "RLS e CHECK: próprio, concluído, único e nota de 1 a 5")
    s.msg("pg", "tela", "avaliação gravada", "ret")
    s.msg("tela", "cli", "agradece e volta", "ret")
    s.senao("não concluído ou já avaliado")
    s.msg("tela", "cli", "avaliação indisponível", "ret")
    s.fechar()
    s.nota("A nota média aparece nos cards por rpc notas_barbeiros(), que devolve só o agregado.", "api", 330)
    return s


def sd07():
    s = Sequencia("Figura18-SD07-Pagar-atendimento", [
        ("cli", "Cliente", "", "ator"),
        ("tela", ":TelaPagamento", "aplicativo / site", "obj"),
        ("rt", ":PagamentosRouter", "backend /api/pagamentos", "obj"),
        ("pg", ":PostgreSQL", "funções + gatilhos", "obj"),
        ("mp", ":Mercado Pago", "ambiente de teste", "ext"),
    ], 1300)
    s.msg("tela", "rt", "GET /config")
    s.msg("rt", "tela", "formas disponíveis", "ret")
    s.msg("cli", "tela", "Escolhe a forma de pagamento")
    s.msg("tela", "rt", "POST / {agendamento_id, metodo} (Bearer token)")
    s.msg("rt", "pg", "rpc iniciar_pagamento(agendamento, cliente, método)")
    s.abrir("alt", "pagar na barbearia")
    s.msg("pg", "rt", "pagamento pendente (presencial)", "ret")
    s.msg("rt", "tela", "“pague na barbearia” (o admin registra depois — SD08)", "ret")
    s.senao("PIX ou cartão (só com o pagamento online ativado)")
    s.msg("rt", "mp", "cria a cobrança (PIX: QR e copia e cola; cartão: link)")
    s.msg("mp", "rt", "dados da cobrança", "ret")
    s.msg("rt", "tela", "QR Code ou link", "ret")
    s.msg("mp", "rt", "webhook assinado: pagamento atualizado", "async")
    s.msg("rt", "mp", "consulta o pagamento (confere no servidor)")
    s.msg("rt", "pg", "atualiza o status e registra a auditoria")
    s.fechar()
    s.nota("Na versão entregue o pagamento online está desligado: só a opção “na barbearia” aparece.", "rt", 340)
    return s


def sd08():
    s = Sequencia("Figura19-SD08-Financeiro-e-comissoes", [
        ("adm", "Administrador", "", "ator"),
        ("tela", ":TelaFinanceiro", "Financeiro e Comissões", "obj"),
        ("api", ":Supabase API", "RPC", "obj"),
        ("pg", ":PostgreSQL", "funções + gatilhos", "obj"),
    ], 1250)
    s.msg("adm", "tela", "Abre o Financeiro (período)")
    s.msg("tela", "api", "rpc financeiro_resumo() e financeiro_a_receber()")
    s.msg("api", "tela", "indicadores e atendimentos sem pagamento", "ret")
    s.msg("adm", "tela", "Registra o pagamento (forma, desconto, taxa)")
    s.msg("tela", "api", "rpc registrar_pagamento_presencial(...)")
    s.msg("api", "pg", "exigir_admin(); pagamento aprovado; cancela cobranças abertas")
    s.abrir("opt", "atendimento concluído")
    s.msg("pg", "pg", "gerar_lancamentos(): comissão pelo percentual vigente")
    s.fechar()
    s.msg("pg", "tela", "pagamento registrado", "ret")
    s.msg("adm", "tela", "Abre Comissões e escolhe a semana")
    s.msg("tela", "api", "rpc fechamento_semanal(semana)")
    s.msg("api", "tela", "comissão, pago e pendente por barbeiro", "ret")
    s.msg("adm", "tela", "Registra o pagamento da comissão")
    s.msg("tela", "api", "rpc registrar_pagamento_comissao(...)")
    s.msg("api", "pg", "grava em pagamentos_comissao (registro imutável)")
    s.msg("pg", "tela", "saldo da semana e saldo geral", "ret")
    return s


if __name__ == "__main__":
    for fn in (sd01, sd02, sd03, sd04, sd05, sd06, sd07, sd08):
        fn().salvar()
