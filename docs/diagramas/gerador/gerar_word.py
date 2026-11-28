"""Gera o Word com as descricoes dos casos de uso, o dicionario de dados e a lista de figuras."""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from conteudo_cdu import CDUS
from conteudo_dicionario import ENUMS, REGRAS, TABELAS

SAIDA = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Descricoes-CDU-e-Dicionario-de-dados.docx"))
VERDE = RGBColor(0x4D, 0x7C, 0x0F)
FONTE = "Arial"

FIGURAS = [
    ("1", "Arquitetura do Visage Barber (diagrama de componentes)", "Figura01-Arquitetura-componentes-atualizada.png",
     "Cap. 4 (há também a versão igual à original, sem as atualizações)"),
    ("3", "Diagrama de casos de uso do Visage Barber", "Figura03-Casos-de-uso.png", "Apêndice A"),
    ("4", "Diagrama de classes de dados: núcleo", "Figura04-Classes-nucleo.png", "Apêndice C"),
    ("5", "Diagrama de classes de dados: financeiro e notificações", "Figura05-Classes-financeiro-notificacoes.png",
     "Apêndice C"),
    ("6", "Processo BPMN – Reserva de horário", "Figura06-BPMN-Reserva-de-horario.png", "Apêndice D"),
    ("7", "Processo BPMN – Atendimento, pagamento e avaliação", "Figura07-BPMN-Atendimento-pagamento-avaliacao.png",
     "Apêndice D"),
    ("8", "AC03 – Visagismo por foto e simulação de corte", "Figura08-AC03-Visagismo-por-foto.png", "Apêndice D"),
    ("9", "AC04 – Autenticação e direcionamento por área", "Figura09-AC04-Autenticacao-por-area.png", "Apêndice D"),
    ("10", "AC05 – Cadastrar barbeiro", "Figura10-AC05-Cadastrar-barbeiro.png", "Apêndice D"),
    ("11", "AC06 – Enviar notificação", "Figura11-AC06-Enviar-notificacao.png", "Apêndice D"),
    ("12", "SD01 – Realizar agendamento", "Figura12-SD01-Realizar-agendamento.png", "Apêndice E"),
    ("13", "SD02 – Autenticação", "Figura13-SD02-Autenticacao.png", "Apêndice E"),
    ("14", "SD03 – Visagismo por foto com IA", "Figura14-SD03-Visagismo-por-foto.png", "Apêndice E"),
    ("15", "SD04 – Trocar mensagens", "Figura15-SD04-Trocar-mensagens.png", "Apêndice E"),
    ("16", "SD05 – Cadastrar barbeiro", "Figura16-SD05-Cadastrar-barbeiro.png", "Apêndice E"),
    ("17", "SD06 – Avaliar atendimento", "Figura17-SD06-Avaliar-atendimento.png", "Apêndice E"),
    ("18", "SD07 – Pagar atendimento", "Figura18-SD07-Pagar-atendimento.png", "Apêndice E"),
    ("19", "SD08 – Financeiro e comissões", "Figura19-SD08-Financeiro-e-comissoes.png", "Apêndice E"),
    ("20", "Diagrama de entidade e relacionamento: núcleo", "Figura20-DER-nucleo.png", "Apêndice F"),
    ("21", "Diagrama de entidade e relacionamento: financeiro e notificações",
     "Figura21-DER-financeiro-notificacoes.png", "Apêndice F"),
]
CPS = ["CP01 – Agendar horário", "CP02 – Consultar e cancelar agendamentos", "CP03 – Avaliar atendimento",
       "CP04 – Questionário e recomendações", "CP05 – Visagismo por foto com IA", "CP06 – Trocar mensagens",
       "CP07 – Painel e agenda do barbeiro", "CP08 – Gerenciar horários de atendimento",
       "CP09 – Gerenciar barbeiros e serviços", "CP10 – Autenticar-se", "CP11 – Painel administrativo",
       "CP12 – Pagar atendimento", "CP13 – Financeiro e comissões", "CP14 – Notificações"]
ARQ_CPS = ["Agendar-horario", "Consultar-e-cancelar-agendamentos", "Avaliar-atendimento",
           "Questionario-e-recomendacoes", "Visagismo-por-foto", "Trocar-mensagens", "Painel-e-agenda-do-barbeiro",
           "Gerenciar-horarios", "Gerenciar-barbeiros-e-servicos", "Autenticar-se", "Painel-administrativo",
           "Pagar-atendimento", "Financeiro-e-comissoes", "Notificacoes"]
for i, (t, a) in enumerate(zip(CPS, ARQ_CPS)):
    FIGURAS.append((str(22 + i), t, f"Figura{22 + i}-CP{i + 1:02d}-{a}.png", "Apêndice H"))


def sombra(celula, cor="F4FBE6"):
    tc = celula._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    tc.append(shd)


def bordas(tabela, cor="8A8A8A"):
    tbl = tabela._tbl
    pr = tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), cor)
        b.append(e)
    pr.append(b)


def par(doc_ou_cel, texto="", negrito=False, tam=10, cor=None, alinhar=None, italico=False, depois=2):
    p = doc_ou_cel.add_paragraph()
    if texto:
        r = p.add_run(texto)
        r.bold = negrito
        r.italic = italico
        r.font.size = Pt(tam)
        r.font.name = FONTE
        if cor:
            r.font.color.rgb = cor
    if alinhar:
        p.alignment = alinhar
    p.paragraph_format.space_after = Pt(depois)
    p.paragraph_format.space_before = Pt(0)
    return p


def texto_celula(cel, texto, negrito=False, tam=10):
    cel.text = ""
    p = cel.paragraphs[0]
    r = p.add_run(texto)
    r.bold = negrito
    r.font.size = Pt(tam)
    r.font.name = FONTE
    p.paragraph_format.space_after = Pt(0)


def lista_celula(cel, itens, numerada=True, tam=10):
    cel.text = ""
    primeiro = True
    for i, it in enumerate(itens):
        p = cel.paragraphs[0] if primeiro else cel.add_paragraph()
        primeiro = False
        marca = f"{i + 1}. " if numerada else f"{chr(97 + i)}) "
        r = p.add_run(marca + it)
        r.font.size = Pt(tam)
        r.font.name = FONTE
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.left_indent = Cm(0.45)
        p.paragraph_format.first_line_indent = Cm(-0.45)


def quadro_cdu(doc, n_quadro, cdu):
    cod, nome, atores, desc, pre, fluxo, alt, obs, pos = cdu
    par(doc, f"Quadro {n_quadro} – CDU {cod} – {nome}", negrito=True, tam=10, alinhar=WD_ALIGN_PARAGRAPH.CENTER,
        depois=4)
    linhas = [("Ator(es)", atores), ("Descrição", desc), ("Pré-condições", pre), ("Fluxo principal", fluxo),
              ("Fluxos alternativos e exceções", alt)]
    if obs:
        linhas.append(("Observações", obs))
    linhas.append(("Pós-condições", pos))
    t = doc.add_table(rows=len(linhas), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordas(t)
    for i, (rot, val) in enumerate(linhas):
        c0, c1 = t.rows[i].cells
        c0.width, c1.width = Cm(3.6), Cm(12.4)
        texto_celula(c0, rot, negrito=True)
        sombra(c0)
        if isinstance(val, list):
            lista_celula(c1, val, numerada=(rot == "Fluxo principal"))
        else:
            texto_celula(c1, val)
    par(doc, "Fonte: elaboração própria (2026).", tam=9, alinhar=WD_ALIGN_PARAGRAPH.CENTER, depois=14)


def quadro_tabela(doc, n_quadro, nome, desc, colunas):
    p = par(doc, "", depois=2)
    r = p.add_run(nome)
    r.bold = True
    r.font.size = Pt(11)
    r.font.name = FONTE
    par(doc, desc, tam=10, depois=4)
    par(doc, f"Quadro {n_quadro} – Dicionário de dados: {nome}", negrito=True, tam=10,
        alinhar=WD_ALIGN_PARAGRAPH.CENTER, depois=4)
    t = doc.add_table(rows=1 + len(colunas), cols=5)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordas(t)
    larguras = [Cm(4.2), Cm(2.8), Cm(1.4), Cm(1.5), Cm(6.1)]
    for j, cab in enumerate(["Campo", "Tipo", "Nulo", "Chave", "Descrição"]):
        c = t.rows[0].cells[j]
        c.width = larguras[j]
        texto_celula(c, cab, negrito=True, tam=9.5)
        sombra(c)
    for i, (campo, tipo, nulo, chave, d) in enumerate(colunas, start=1):
        for j, v in enumerate([campo, tipo, nulo, chave, d]):
            c = t.rows[i].cells[j]
            c.width = larguras[j]
            texto_celula(c, v, tam=9.5)
    par(doc, "Fonte: elaboração própria (2026).", tam=9, alinhar=WD_ALIGN_PARAGRAPH.CENTER, depois=14)


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.5)
    estilo = doc.styles["Normal"]
    estilo.font.name = FONTE
    estilo.font.size = Pt(10)

    par(doc, "Visage Barber – Descrições de casos de uso, dicionário de dados e figuras", negrito=True, tam=15,
        depois=4)
    par(doc, "Versão para o texto do TCC, conferida com o código em 28/11/2026.", tam=10, cor=VERDE, depois=10)
    par(doc, "Como usar", negrito=True, tam=11, depois=3)
    for t in [
        "Os quadros abaixo substituem os do Apêndice B (descrições dos casos de uso) e do Apêndice G (dicionário de "
        "dados). Para colar no TCC, copie a tabela inteira; o título e a fonte de cada quadro já seguem o formato atual.",
        "Entraram cinco casos novos, pedidos na revisão de 22/11: CDU 30 (Consultar notificações), CDU 31 (Pagar "
        "atendimento), CDU 32 (Gerenciar serviços), CDU 33 (Gerenciar financeiro e comissões) e CDU 34 (Registrar "
        "consentimento). Os títulos dos CDU 16, 19 e 27 mudaram.",
        "A numeração dos quadros parte do Quadro 8 (CDU 01), como no TCC. Com os casos novos, o dicionário começa no "
        "Quadro 42. Atualizem a Lista de Quadros e a Lista de Figuras do Word depois de colar.",
        "As imagens dos diagramas estão na mesma pasta deste arquivo (docs/diagramas). A tabela do fim sugere a "
        "numeração e a legenda de cada figura.",
    ]:
        p = par(doc, "• " + t, tam=10, depois=3)
        p.paragraph_format.left_indent = Cm(0.4)

    doc.add_page_break()
    par(doc, "APÊNDICE B – DESCRIÇÕES DE CASOS DE USO", negrito=True, tam=12, depois=6)
    par(doc, "As descrições a seguir refletem o sistema entregue, no aplicativo e na aplicação web. Cada caso de uso "
             "é apresentado em um quadro com atores, descrição, pré-condições, fluxo principal, fluxos alternativos e "
             "exceções, observações e pós-condições, e corresponde ao diagrama geral de casos de uso (Apêndice A).",
        tam=10, depois=10)
    n = 8
    for cdu in CDUS:
        quadro_cdu(doc, n, cdu)
        n += 1

    doc.add_page_break()
    par(doc, "APÊNDICE G – DICIONÁRIO DE DADOS", negrito=True, tam=12, depois=6)
    par(doc, "O dicionário descreve as tabelas do esquema public do banco PostgreSQL (Supabase), conforme as "
             "migrations do repositório e a estrutura em produção. A coluna Nulo indica se o campo aceita valor vazio; "
             "PK é a chave primária, FK a chave estrangeira e UK um valor único. A tabela auth.users pertence ao "
             "serviço de autenticação do Supabase e não é descrita aqui.", tam=10, depois=10)
    for nome, desc, cols in TABELAS:
        quadro_tabela(doc, n, nome, desc, cols)
        n += 1
    par(doc, "Enumerações e regras", negrito=True, tam=11, depois=3)
    par(doc, ENUMS, tam=10, depois=4)
    par(doc, REGRAS, tam=10, depois=10)

    doc.add_page_break()
    par(doc, "Figuras sugeridas (arquivos em docs/diagramas)", negrito=True, tam=12, depois=6)
    par(doc, "A Figura 2 (logotipo) não muda. As legendas seguem o padrão atual do TCC; a fonte de todas é "
             "“Fonte: elaboração dos autores (2026).”.", tam=10, depois=6)
    t = doc.add_table(rows=1 + len(FIGURAS), cols=4)
    bordas(t)
    larg = [Cm(1.6), Cm(6.6), Cm(5.4), Cm(2.4)]
    for j, cab in enumerate(["Figura", "Legenda", "Arquivo", "Onde"]):
        c = t.rows[0].cells[j]
        c.width = larg[j]
        texto_celula(c, cab, negrito=True, tam=9.5)
        sombra(c)
    for i, (num, leg, arq, onde) in enumerate(FIGURAS, start=1):
        for j, v in enumerate([num, leg, arq, onde]):
            c = t.rows[i].cells[j]
            c.width = larg[j]
            texto_celula(c, v, tam=9)
    doc.save(SAIDA)
    print("ok", SAIDA, "quadros até", n - 1)


if __name__ == "__main__":
    main()
