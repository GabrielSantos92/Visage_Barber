# Roteiro da demonstração (5 minutos) — 05/12/2026, 8h

Slide 13 ("DEMONSTRAÇÃO"). Gabriel mostra o cliente (2:30); Lucas mostra o barbeiro e o admin (2:30).

## Preparar na véspera (04/12) — ensaiar o roteiro inteiro uma vez
1. **Conta de cliente só para a demo** (ex.: "Cliente Demo"), criada no site e com e-mail confirmado. Não usar a conta pessoal: ela já tem muitos agendamentos, e o sistema limita a 3 por dia e bloqueia serviços repetidos no mesmo dia.
2. **Celular com o APK 14** (versionCode 14, build EAS fddfc171, link https://expo.dev/artifacts/eas/8Kmhhvk2-TicTMoW6Zu0dhGchwHBKtHNHRlxB7--tno.apk, válido até 13/12; com as opções de barba no visagismo, incluindo "Só cavanhaque"; instalar por cima do anterior e entrar de novo; se der problema, o APK 12 continua funcionando, só sem as opções novas), logado como **Eliselton** (`eli@gmail.com`), com notificações permitidas, carregado e com som/vibração ligados.
3. **Três sessões separadas do navegador**: cliente da demo, Eliselton e admin (`admin@gmail.com`), já logadas em https://visage-barber.onrender.com. Precisam ser **perfis diferentes** (ex.: Chrome perfil 1, Chrome perfil 2 e uma janela anônima, ou Chrome, Edge e anônima): o site guarda o login no navegador, então duas janelas comuns do mesmo perfil são a mesma conta, e entrar como admin numa delas desloga o cliente da outra.
4. **Foto para o visagismo** salva no computador (rosto de frente, boa luz, **com barba**: as opções Só barba, Só bigode, Barba e bigode e Cavanhaque aparam e modelam a barba que já existe, não criam barba), além de uma **análise já salva** na conta da demo (plano B).
5. Conferir que o backend responde: abrir https://visage-backend-vnfg.onrender.com/api/pagamentos/config (deve mostrar `{"online":false,...}`).
6. Internet: levar um roteador do celular como reserva.
7. **Período do Painel**: o lançamento financeiro entra na data do atendimento, e os 47 atendimentos pagos são de antes de 28/11. Em 05/12, "Este mês" (dezembro) e "Esta semana" (o padrão) vão aparecer quase vazios. No ensaio, abrir o Painel do Eliselton e ver qual filtro mostra os números: provavelmente **Últimos 30 dias**; se não bastar, **Personalizado** de 01/10 a 05/12. Usar esse filtro na demo. No admin, o Financeiro também abre em "Este mês"; escolher o mesmo período.
8. **Dia do agendamento**: o site não oferece o dia de hoje nem domingos. No sábado, 05/12, o primeiro dia da lista é **segunda, 07/12**; no ensaio de sexta, 04/12, é sábado, 05/12. Conferir que o Eliselton tem horário livre nesses dias e **cancelar o agendamento do ensaio** depois.
9. **Manhã do dia 05/12**: uns 10 minutos antes das 8h, abrir o item 5 de novo e recarregar as três sessões e o app.

## Gabriel — lado do cliente (2:30)
1. **Agendar** (1:00): na janela do cliente, abrir "Agendar", escolher **Barba e Bigode** (serviço novo), barbeiro **Eliselton**, o primeiro dia da lista (segunda, 07/12) e um horário livre. Confirmar.
   - Fala: "O sistema só mostra horários livres e não deixa marcar dois clientes no mesmo horário."
2. **Visagismo** (1:30): abrir "Visagismo", aceitar o consentimento ("a cada análise pedimos autorização, por causa da LGPD"), enviar a foto, mostrar o formato do rosto e as recomendações, e então gerar a simulação.
   - Enquanto a IA processa (pode levar de 20 a 40 s): "A máscara limita a IA ao cabelo e à barba, por isso o rosto continua o mesmo."
   - **Plano B**: se a IA demorar mais de 40 s ou der erro, abrir a análise já salva.

## Lucas — barbeiro e administrador (2:30)
1. **Push** (0:30): mostrar no celular a notificação do novo agendamento (aparece em alguns segundos). Abrir a central de avisos no app.
   - Fala: "O aviso é genérico, sem nome nem horário, para não expor dados na tela bloqueada."
2. **Painel do Barbeiro** (0:45): na janela do Eliselton, o Painel com o filtro escolhido no ensaio (item 7; provavelmente "Últimos 30 dias"): faturamento, comissão (50%), gráficos e, em "Próximos", o agendamento que acabou de entrar.
3. **Financeiro do admin** (1:00): na janela do admin, abrir **Financeiro** (receita por mês e formas de pagamento) e depois **Comissões** (percentual padrão de 50% e saldo de cada barbeiro).
4. **Gestão** (0:15): Admin → Serviços, mostrando Bigode, Cavanhaque e Barba e Bigode, cada um com seus componentes.

## Se algo falhar
- **Sem internet**: seguir com os slides e falar sobre os prints. Recomendo tirar prints de cada passo na véspera e guardar numa pasta.
- **Push não chegou**: "a entrega depende do Firebase/Google; normalmente chega em segundos". Mostrar a central de avisos do app.
- **IA lenta**: plano B (análise salva).
