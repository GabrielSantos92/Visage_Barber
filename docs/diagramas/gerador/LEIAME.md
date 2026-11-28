# Gerador dos diagramas do TCC (modo claro)

Cada script gera PNGs em `docs/diagramas/` (escala 2x) a partir de HTML/SVG, usando o Chrome em modo headless.

| Script | Figuras |
|---|---|
| `fig01_componentes.py` | Figura 1 (versão igual à imagem original e versão atualizada) |
| `fig03_casos_de_uso.py` | Figura 3 |
| `fig04_classes.py` | Figuras 4 e 5 |
| `fig05_processos.py` | Figuras 6 a 11 (BPMN e atividades) |
| `fig11_sequencia.py` | Figuras 12 a 19 (SD01 a SD08) |
| `fig19_der.py` | Figuras 20 e 21 (DER) |
| `fig20_participantes.py` | Figuras 22 a 35 (CP01 a CP14) |
| `gerar_word.py` | `Descricoes-CDU-e-Dicionario-de-dados.docx` (textos em `conteudo_cdu.py` e `conteudo_dicionario.py`) |

Para gerar de novo: `python <script>.py` dentro desta pasta. O Word precisa do pacote `python-docx`.
Os HTMLs intermediários ficam em `gerador/html/` e podem ser apagados.
