-- SOMENTE LEITURA: e-mail de cada barbeiro e de cada admin, para a lista da
-- apresentação do TCC. Não mostra senhas (o Supabase guarda só o hash).
SELECT 'barbeiro' AS perfil, b.nome, coalesce(u.email, 'SEM CONTA') AS email,
       CASE WHEN b.ativo THEN 'ativo' ELSE 'inativo' END AS situacao,
       u.last_sign_in_at AS ultimo_login
  FROM public.barbeiros b
  LEFT JOIN auth.users u ON u.id = b.user_id
UNION ALL
SELECT 'admin', coalesce(p.nome, '-'), u.email, 'ativo', u.last_sign_in_at
  FROM public.user_roles r
  JOIN auth.users u ON u.id = r.user_id
  LEFT JOIN public.profiles p ON p.user_id = r.user_id
 WHERE r.role = 'admin'
 ORDER BY perfil, situacao, nome;
