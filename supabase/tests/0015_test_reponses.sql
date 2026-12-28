-- Tests des réponses de l'administrateur (Claude, IA, 28/12/2026). Il faut au moins deux joueurs.
-- Tout est annulé à la fin (rollback). Résultat attendu : « 1:true 2:true … 9:true ».
begin;
create temp table r (n int, ok text) on commit drop;
grant all on r to authenticated;
do $$ declare a uuid; b uuid; sa uuid; sb uuid; begin
  select id, session_active into a, sa from public.joueurs order by cree_le limit 1;
  select id, session_active into b, sb from public.joueurs where id <> a order by cree_le limit 1;
  perform set_config('test.a', json_build_object('sub', a, 'role','authenticated','session_id', sa)::text, true);
  perform set_config('test.b', json_build_object('sub', b, 'role','authenticated','session_id', sb)::text, true);
  delete from public.admins; insert into public.admins values (a);
end $$;
-- B écrit un message ; il ne peut pas répondre lui-même
select set_config('request.jwt.claims', current_setting('test.b'), true);
set local role authenticated;
select set_config('test.id', (select id from public.envoyer_avis(gen_random_uuid(), 'Question de B', '', 1))::text, true);
do $$ begin
  begin perform public.repondre_avis(current_setting('test.id')::bigint, 'x'); insert into r values (1,'false'); exception when others then insert into r values (1,(sqlerrm='reserve_admin')::text); end;
  insert into r values (2, (select count(*)=0 from public.mes_reponses())::text);
end $$;
reset role;
-- A (administrateur) répond
select set_config('request.jwt.claims', current_setting('test.a'), true);
set local role authenticated;
do $$ declare n bigint; begin
  n := public.repondre_avis(current_setting('test.id')::bigint, '  Merci B !  ');
  insert into r values (3, (n is not null)::text);
  begin perform public.repondre_avis(current_setting('test.id')::bigint, '  '); exception when others then insert into r values (4,(sqlerrm='avis_vide')::text); end;
  insert into r values (5, (select reponses->0->>'texte'='Merci B !' and (reponses->0->>'lu')::boolean=false from public.lire_avis() where id=current_setting('test.id')::bigint)::text);
  insert into r values (6, (select count(*)=0 from public.mes_reponses())::text); -- A ne voit pas la réponse faite à B
end $$;
reset role;
-- B la lit
select set_config('request.jwt.claims', current_setting('test.b'), true);
set local role authenticated;
do $$ declare x record; begin
  select * into x from public.mes_reponses() limit 1;
  insert into r values (7, (x.texte='Merci B !' and x.avis_texte='Question de B' and not x.lu)::text);
  perform public.vu_reponses(array[x.id]);
  insert into r values (8, (select bool_and(lu) from public.mes_reponses())::text);
end $$;
reset role;
-- le message effacé par l'administrateur : sa réponse disparaît aussi chez B (migration 0016)
select set_config('request.jwt.claims', current_setting('test.a'), true);
set local role authenticated;
do $$ begin perform public.supprimer_avis(current_setting('test.id')::bigint); end $$;
reset role;
select set_config('request.jwt.claims', current_setting('test.b'), true);
set local role authenticated;
do $$ begin insert into r values (9, (select count(*)=0 from public.mes_reponses())::text); end $$;
reset role;
select string_agg(n||':'||ok, ' ' order by n) from r;
rollback;
