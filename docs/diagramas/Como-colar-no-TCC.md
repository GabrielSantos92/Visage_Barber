# Como colar as figuras e os quadros novos no TCC

Para: Alice. Base: a versão do TCC de 22/11 ("TCC - Visage Barber - CDU e ABNT.docx"). Se você já mexeu depois, os números podem estar um pouco diferentes, mas a ordem é a mesma.

Antes de começar, **salve uma cópia** do TCC com outro nome.

Arquivos: a pasta `docs/diagramas` tem 35 imagens (`Figura01...` a `Figura35...`) e o Word `Descricoes-CDU-e-Dicionario-de-dados.docx`, com os quadros prontos e, no fim, a tabela "Figuras sugeridas" (legenda, arquivo e apêndice de cada figura).

## 1. Figuras

A professora Mônica pediu numeração automática na legenda das figuras (comentário "Coloca automático" na Figura 1 do arquivo "31.10 - Monica REVISAR"). Hoje o número das figuras está digitado; os quadros já são automáticos. Os outros quatro comentários dela ("Melhorar a imagem" na arquitetura, "refazer" nos casos de uso, "Qual era a imagem?" no SD01 e "melhorar" no SD02) ficam resolvidos com as imagens novas desta tabela.

Para cada figura, em ordem, da primeira à última:

1. Clique na imagem antiga → botão direito → **Alterar Imagem → De um Arquivo** → escolha o PNG novo. Assim a imagem nova fica no mesmo lugar e com a mesma largura.
2. Apague a linha da legenda digitada ("Figura 1 – ...").
3. Clique na imagem → **Referências → Inserir Legenda**. Em **Rótulo**, escolha **Figura** (se não existir, **Novo Rótulo…** → digite "Figura"). Em **Posição**, **Acima do item selecionado**. No campo **Legenda**, depois de "Figura 1", digite " – " e o texto da coluna "Legenda nova" sem o "Figura N –". OK.
4. Se a legenda nova sair com outra fonte ou alinhamento, use o **Pincel de Formatação** a partir de uma legenda de quadro.

O Word numera sozinho; figura nova que entra no meio já empurra as seguintes.

| No TCC hoje | Arquivo novo | Legenda nova |
|---|---|---|
| Figura 1 | Figura01-Arquitetura-componentes-atualizada.png | Figura 1 – Arquitetura do Visage Barber (diagrama de componentes) |
| Figura 2 (logo) | não muda | — |
| Figura 3 | Figura03-Casos-de-uso.png | Figura 3 – Diagrama de casos de uso do Visage Barber |
| Figura 4 | Figura04-Classes-nucleo.png | Figura 4 – Diagrama de classes de dados: núcleo |
| **nova**, logo depois da 4 | Figura05-Classes-financeiro-notificacoes.png | Figura 5 – Diagrama de classes de dados: financeiro e notificações |
| Figuras 5 e 6 (BPMN) | Figura06 e Figura07 | Figura 6 – Processo BPMN – Reserva de horário; Figura 7 – Processo BPMN – Atendimento, pagamento e avaliação |
| Figuras 7, 8 e 9 (AC03 a AC05) | Figura08, Figura09 e Figura10 | Figuras 8 a 10 (AC04 passa a ser "Autenticação e direcionamento por área") |
| **nova**, depois do AC05 | Figura11-AC06-Enviar-notificacao.png | Figura 11 – AC06 – Enviar notificação |
| Figuras 10 a 15 (SD01 a SD06) | Figura12 a Figura17 | Figuras 12 a 17, mesmo texto |
| **novas**, depois do SD06 | Figura18-SD07 e Figura19-SD08 | Figura 18 – SD07 – Pagar atendimento; Figura 19 – SD08 – Financeiro e comissões |
| Figura 16 (DER) | Figura20-DER-nucleo.png | Figura 20 – Diagrama de entidade e relacionamento: núcleo |
| **nova**, depois do DER | Figura21-DER-financeiro-notificacoes.png | Figura 21 – Diagrama de entidade e relacionamento: financeiro e notificações |
| Figuras 17 a 27 (CP01 a CP11) | Figura22 a Figura32 | Figuras 22 a 32 (CP07 passa a "Painel e agenda do barbeiro"; CP11 a "Painel administrativo") |
| **novas**, depois do CP11 | Figura33, Figura34 e Figura35 | Figura 33 – CP12 – Pagar atendimento; Figura 34 – CP13 – Financeiro e comissões; Figura 35 – CP14 – Notificações |

Figura nova: copie uma figura já feita (imagem, legenda automática e fonte), cole no lugar certo, troque a imagem e o texto da legenda. A fonte de todas é "Fonte: elaboração dos autores (2026)." Sete figuras de hoje ainda dizem "Fonte: adaptado de Visage Barber AV2, Grupo VII (2026)." (as Figuras 5, 6, 7, 10, 12, 13 e 14 antigas: os dois BPMN, o AC03 e os SD01, SD03, SD04 e SD05); como foram refeitas, troque também.

Como os números das figuras subiram, procure no texto (Ctrl+L) por "Figura 5", "Figura 6"... até "Figura 27" e corrija as citações no texto corrido.

## 2. Quadros dos CDU e do dicionário de dados (numeração automática)

No Word dos diagramas, os quadros já estão prontos e na ordem certa:

- **CDU 01 a 29** (Quadros 8 a 36): substituem os do TCC um a um. Mudaram os títulos do CDU 16 ("Consultar painel e agenda profissional"), CDU 19 ("Configurar serviços profissionais"), CDU 27 ("Enviar notificação") e CDU 29 ("Compartilhar análise com o barbeiro").
- **CDU 30 a 34** (novos): entram logo depois do CDU 29.
- **Dicionário de dados**: troque os 10 quadros antigos (profiles a mensagens) pelos 26 novos e cole também os dois parágrafos de observações que vêm antes da tabela "Figuras sugeridas".

Jeito mais simples: no TCC, selecione do título do CDU 01 até o fim do último quadro de CDU e apague; no Word dos diagramas, selecione do "Quadro 8" até o fim do CDU 34, copie e cole com **Manter Formatação Original** (ou "Mesclar Formatação", se a fonte ficar diferente). Repita para o dicionário de dados.

Depois de colar: **Ctrl+A** e **F9** para o Word renumerar os quadros (o dicionário passa a ser Quadros 42 a 67). Se aparecer "Erro! Fonte de referência não encontrada", volte com Ctrl+Z e avise.

## 3. Requisitos (Quadros 1 e 2)

- Quadro 2 (não funcionais): as seis últimas linhas estão como **RF09 a RF14**; troque por **RNF09 a RNF14**.
- Quadro 1 (funcionais): acrescente **RF38 a RF45** no fim (texto pronto no arquivo `docs/Revisao-TCC-Visage-Barber.docx`, segunda tabela).

## 4. No fim

1. Troque a **Lista de Figuras** e a **Lista de Quadros** do início (hoje digitadas à mão) por listas automáticas: apague as linhas da lista, deixando o título; com o cursor logo abaixo do título, **Referências → Inserir Índice de Ilustrações** → **Rótulo da legenda: Figura** → OK. Repita na Lista de Quadros com **Rótulo da legenda: Quadro**. Depois disso, qualquer mudança se resolve com botão direito na lista → **Atualizar Campo → Atualizar o índice inteiro**.
2. Botão direito no Sumário → **Atualizar Campo → Atualizar o índice inteiro**.
3. Exporte para PDF e confira se nenhuma figura ficou cortada ou sozinha numa página com a legenda na página seguinte.
