-- Tests du retour d'expérience (Claude, IA, 28/12/2026). Tout est annulé à la fin (rollback).
begin;
create temp table r (n int, ok text) on commit drop;
grant all on r to authenticated, service_role;
do $$ declare j record; begin
  select id, session_active into j from public.joueurs order by cree_le limit 1;
  perform set_config('test.j', j.id::text, true);
  perform set_config('request.jwt.claims', json_build_object('sub', j.id, 'role','authenticated','session_id', j.session_active)::text, true);
end $$;
set local role authenticated;
do $$ declare x record; c uuid := gen_random_uuid(); i int; begin
  select * into x from public.envoyer_avis(c, '  Bonjour  ', 'Android · Firefox', 123);
  insert into r values (1, (x.nouveau)::text);                       -- message enregistré
  select * into x from public.envoyer_avis(c, 'autre', '', 1);
  insert into r values (2, (not x.nouveau)::text);                   -- même clé : pas de doublon
  begin perform public.envoyer_avis(gen_random_uuid(), '   ', '', 1); exception when others then insert into r values (3, (sqlerrm='avis_vide')::text); end;
  begin perform public.envoyer_avis(gen_random_uuid(), repeat('a',5001), '', 1); exception when others then insert into r values (4, (sqlerrm='avis_trop_long')::text); end;
  for i in 1..9 loop perform public.envoyer_avis(gen_random_uuid(), 'm'||i, '', 1); end loop;
  begin perform public.envoyer_avis(gen_random_uuid(), 'onzième', '', 1); insert into r values (5,'false'); exception when others then insert into r values (5, (sqlerrm='trop_d_avis')::text); end;
  begin perform public.lire_avis(); insert into r values (6,'false'); exception when others then insert into r values (6, (sqlerrm='reserve_admin')::text); end;
  insert into r values (7, (not public.est_admin())::text);
  begin perform * from public.avis; insert into r values (8,'false'); exception when others then insert into r values (8, 'true'); end;
  begin perform public.avis_pour_mail(1); insert into r values (9,'false'); exception when others then insert into r values (9, 'true'); end;
end $$;
reset role;
insert into public.admins values (current_setting('test.j')::uuid);
set local role authenticated;
do $$ declare n int; begin
  insert into r values (10, public.est_admin()::text);
  select count(*) into n from public.lire_avis(); insert into r values (11, (n=10)::text);
  perform public.marquer_avis((select id from public.lire_avis() where texte = 'm1'), true);
  select count(*) into n from public.lire_avis() where lu; insert into r values (12, (n=1)::text);
  perform public.supprimer_avis((select id from public.lire_avis() where texte = 'm1'));
  select count(*) into n from public.lire_avis(); insert into r values (13, (n=9)::text);
  insert into r select 14, (texte='Bonjour')::text from public.lire_avis() where texte like 'Bon%';
end $$;
reset role;
select set_config('test.m', (select id from public.avis where texte = 'Bonjour')::text, true);
set local role service_role;
insert into r select 15, (array_length(destinataires,1)=1 and pseudo is not null and texte='Bonjour')::text
  from public.avis_pour_mail(current_setting('test.m')::bigint);
reset role;
select * from r order by n;  -- 15 lignes, toutes « true »
rollback;
