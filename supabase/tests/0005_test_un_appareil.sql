-- Test de la règle « un seul appareil » (migration 0005). Tout est annulé à la fin (rollback). (Claude, IA)
-- Résultat le 27/12/2026 : le PC voit que le compte est ouvert ailleurs, ne peut rien lire avant de prendre
-- la main ; après la prise, la session du téléphone est supprimée et ses envois sont refusés.
begin;
insert into auth.users (id, email, aud, role) values ('00000000-0000-0000-0000-0000000000e5','pirate-e@test.invalid','authenticated','authenticated');
insert into auth.sessions (id, user_id, created_at, updated_at) values
 ('11111111-0000-0000-0000-000000000001','00000000-0000-0000-0000-0000000000e5',now(),now()),
 ('22222222-0000-0000-0000-000000000002','00000000-0000-0000-0000-0000000000e5',now(),now());
create temp table r(t text) on commit drop; grant all on r to authenticated;
set local role authenticated;
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000e5","role":"authenticated","session_id":"11111111-0000-0000-0000-000000000001"}',true);
select public.choisir_pseudo('Testeur E');
select public.envoyer_collection_test(array['lohner']);
insert into r select 'téléphone, autre_appareil (attendu : false) : '||autre_appareil from public.mon_profil();
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000e5","role":"authenticated","session_id":"22222222-0000-0000-0000-000000000002"}',true);
insert into r select 'PC, autre_appareil (attendu : true) : '||autre_appareil from public.mon_profil();
do $$ begin perform public.mes_cartes(); insert into r values ('PC lit les cartes avant de prendre la main : PROBLÈME'); exception when others then insert into r values ('PC avant la prise : '||sqlerrm); end $$;
select public.prendre_la_main();
insert into r select 'PC, cartes après la prise : '||array_to_string(public.mes_cartes(),',');
reset role;
insert into r select 'sessions restantes (attendu : la 2222… seule) : '||string_agg(id::text,',') from auth.sessions where user_id='00000000-0000-0000-0000-0000000000e5';
set local role authenticated;
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000e5","role":"authenticated","session_id":"11111111-0000-0000-0000-000000000001"}',true);
do $$ begin perform public.envoyer_collection_test(array['fer-f40']); insert into r values ('le téléphone envoie encore : PROBLÈME'); exception when others then insert into r values ('téléphone après la prise : '||sqlerrm); end $$;
do $$ begin perform public.reinitialiser_collection(); insert into r values ('le téléphone réinitialise : PROBLÈME'); exception when others then insert into r values ('téléphone, réinitialiser : '||sqlerrm); end $$;
reset role;
select * from r;
rollback;
