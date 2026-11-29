-- João Carlos (conta da professora Mônica, monica@aedb.br): liga todos os
-- serviços ativos e copia os horários do Eliselton. Só acrescenta; rodar mais
-- de uma vez não duplica nada. Rodar no SQL Editor do Supabase.
DO $$
DECLARE
  v_joao uuid;
  v_eli  uuid := '4459f1e4-0d33-4bae-9399-d22f8bf8254b';  -- Eliselton da Silva
BEGIN
  SELECT b.id INTO v_joao
    FROM public.barbeiros b JOIN auth.users u ON u.id = b.user_id
   WHERE lower(u.email) = 'monica@aedb.br';
  IF v_joao IS NULL THEN RAISE EXCEPTION 'Barbeiro da conta monica@aedb.br não encontrado'; END IF;

  INSERT INTO public.barbeiro_servicos (barbeiro_id, servico_id)
  SELECT v_joao, s.id FROM public.servicos s
   WHERE s.ativo
     AND NOT EXISTS (SELECT 1 FROM public.barbeiro_servicos bs
                      WHERE bs.barbeiro_id = v_joao AND bs.servico_id = s.id);

  INSERT INTO public.horarios_disponiveis (barbeiro_id, dia_semana, hora_inicio, hora_fim)
  SELECT v_joao, h.dia_semana, h.hora_inicio, h.hora_fim
    FROM public.horarios_disponiveis h
   WHERE h.barbeiro_id = v_eli
     AND NOT EXISTS (SELECT 1 FROM public.horarios_disponiveis x
                      WHERE x.barbeiro_id = v_joao AND x.dia_semana = h.dia_semana
                        AND x.hora_inicio = h.hora_inicio AND x.hora_fim = h.hora_fim);
END $$;

-- Conferência
SELECT b.nome, b.ativo,
       (SELECT count(*) FROM public.barbeiro_servicos bs WHERE bs.barbeiro_id = b.id) AS servicos,
       (SELECT count(*) FROM public.horarios_disponiveis h WHERE h.barbeiro_id = b.id) AS horarios
  FROM public.barbeiros b JOIN auth.users u ON u.id = b.user_id
 WHERE lower(u.email) = 'monica@aedb.br';
