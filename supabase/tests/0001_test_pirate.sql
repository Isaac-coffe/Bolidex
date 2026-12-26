-- Test pirate de l'étape 1 (comptes). On essaie de tricher avec deux faux joueurs, puis tout est annulé
-- (rollback) : rien ne reste dans la base. À lancer dans l'éditeur SQL de Supabase. (Claude, IA)
-- Résultat attendu le 26/12/2026 : toutes les tricheries refusées, la suppression efface tout.
begin;
insert into auth.users (id, email, aud, role) values
 ('00000000-0000-0000-0000-0000000000a1','pirate-a@test.invalid','authenticated','authenticated'),
 ('00000000-0000-0000-0000-0000000000b2','pirate-b@test.invalid','authenticated','authenticated');
create temp table r(t text, ok text) on commit drop;
grant all on r to authenticated, anon;
set local role authenticated;
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000a1","role":"authenticated"}',true);
insert into r values ('A pseudo (attendu : Isaac)', public.choisir_pseudo('  Isaac  '));
insert into r values ('A cartes ajoutées (attendu : 2)', public.envoyer_collection_test(array['p-356','fer-f40','p-356']));
do $$ begin perform public.choisir_pseudo('Autre'); exception when others then insert into r values ('A 2e pseudo refusé', sqlerrm); end $$;
do $$ begin insert into public.cartes_possedees values ('00000000-0000-0000-0000-0000000000a1','triche',now(),'paquet'); exception when others then insert into r values ('A écriture directe refusée', sqlerrm); end $$;
do $$ begin update public.joueurs set pseudo='Hack'; exception when others then insert into r values ('A modif pseudo refusée', sqlerrm); end $$;
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000b2","role":"authenticated"}',true);
do $$ begin perform public.choisir_pseudo('ISAAC'); exception when others then insert into r values ('B pseudo pris', sqlerrm); end $$;
do $$ begin perform public.choisir_pseudo('ab'); exception when others then insert into r values ('B pseudo trop court', sqlerrm); end $$;
insert into r values ('B pseudo (attendu : Bob)', public.choisir_pseudo('Bob'));
insert into r select 'B voit les cartes de A (attendu : 0)', count(*)::text from public.cartes_possedees where joueur='00000000-0000-0000-0000-0000000000a1';
insert into r select 'B voit les joueurs (attendu : Bob seul)', string_agg(pseudo, ',') from public.joueurs;
set local role anon;
do $$ begin perform count(*) from public.joueurs; insert into r values ('anonyme lit les joueurs ?','OUI : PROBLÈME'); exception when others then insert into r values ('anonyme : lecture refusée', sqlerrm); end $$;
do $$ begin perform public.reinitialiser_collection(); exception when others then insert into r values ('anonyme : fonction refusée', sqlerrm); end $$;
set local role authenticated;
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000a1","role":"authenticated"}',true);
select public.supprimer_mon_compte();
reset role;
insert into r select 'après suppression : compte A (attendu : 0)', count(*)::text from auth.users where id='00000000-0000-0000-0000-0000000000a1';
insert into r select 'après suppression : cartes A (attendu : 0)', count(*)::text from public.cartes_possedees where joueur='00000000-0000-0000-0000-0000000000a1';
select * from r;
rollback;
