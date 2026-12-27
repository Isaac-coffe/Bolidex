-- Test des échanges (migration 0013), y compris les essais de triche. Tout est annulé à la fin (rollback). (Claude, IA)
-- A et B sont amis, C ne l'est pas. A a a1, a2, commun et une carte secrète ; B a b1, b2 et commun.
begin;
insert into auth.users (id, email, aud, role) values
 ('00000000-0000-0000-0000-0000000000a1','ech-a@test.invalid','authenticated','authenticated'),
 ('00000000-0000-0000-0000-0000000000b2','ech-b@test.invalid','authenticated','authenticated'),
 ('00000000-0000-0000-0000-0000000000c3','ech-c@test.invalid','authenticated','authenticated');
insert into public.joueurs (id, pseudo) values
 ('00000000-0000-0000-0000-0000000000a1','Test A'),('00000000-0000-0000-0000-0000000000b2','Test B'),('00000000-0000-0000-0000-0000000000c3','Test C');
insert into public.cartes_possedees (joueur, carte, origine) values
 ('00000000-0000-0000-0000-0000000000a1','t-a1','paquet'),('00000000-0000-0000-0000-0000000000a1','t-a2','paquet'),
 ('00000000-0000-0000-0000-0000000000a1','t-commun','paquet'),('00000000-0000-0000-0000-0000000000a1','t-sec','paquet'),
 ('00000000-0000-0000-0000-0000000000b2','t-b1','paquet'),('00000000-0000-0000-0000-0000000000b2','t-b2','paquet'),
 ('00000000-0000-0000-0000-0000000000b2','t-commun','paquet');
update public.joueurs set vue = public.cartes_de(id) where pseudo like 'Test _';
insert into public.amities (de, a, statut) values ('00000000-0000-0000-0000-0000000000a1','00000000-0000-0000-0000-0000000000b2','ami');
insert into public.catalogues (empreinte, cartes, vu_le) values ('test-0013', '[{"id":"t-sec","rar":"secret"},{"id":"t-a1","rar":"com"}]', now() + interval '1 day');
create temp table r(n serial, t text) on commit drop; grant all on r to authenticated, service_role; grant usage on sequence r_n_seq to authenticated, service_role;

set local role authenticated;
-- A
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000a1","role":"authenticated"}',true);
do $$ begin perform public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000c3', array['t-a1'], '{}'); insert into r(t) values ('C pas ami : PROBLÈME'); exception when others then insert into r(t) values ('1. à un non-ami (attendu pas_ami) : '||sqlerrm); end $$;
do $$ begin perform public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', array['t-commun'], '{}'); insert into r(t) values ('doublon : PROBLÈME'); exception when others then insert into r(t) values ('2. donner une carte qu''il a (attendu carte_indisponible) : '||sqlerrm); end $$;
do $$ begin perform public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', array['t-sec'], '{}'); insert into r(t) values ('secrète : PROBLÈME'); exception when others then insert into r(t) values ('3. carte secrète (attendu carte_secrete) : '||sqlerrm); end $$;
do $$ begin perform public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', '{}', '{}'); insert into r(t) values ('vide : PROBLÈME'); exception when others then insert into r(t) values ('4. échange vide (attendu echange_vide) : '||sqlerrm); end $$;
do $$ begin perform public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', '{}', array(select 'x'||g from generate_series(1,16) g)); insert into r(t) values ('16 cartes : PROBLÈME'); exception when others then insert into r(t) values ('5. 16 cartes (attendu trop_de_cartes) : '||sqlerrm); end $$;
do $$ begin perform public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', '{}', array['t-zzz']); insert into r(t) values ('carte inventée : PROBLÈME'); exception when others then insert into r(t) values ('6. demander une carte qu''il n''a pas (attendu carte_indisponible) : '||sqlerrm); end $$;
do $$ begin perform public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', array['t-b1'], '{}'); insert into r(t) values ('donner la carte de l''autre : PROBLÈME'); exception when others then insert into r(t) values ('7. donner une carte que je n''ai pas (attendu carte_indisponible) : '||sqlerrm); end $$;
do $$ begin perform 1 from public.echanges; insert into r(t) values ('lecture directe de la table : PROBLÈME'); exception when others then insert into r(t) values ('8. lire la table directement : '||sqlerrm); end $$;
do $$ begin perform public.vue_apres_des('00000000-0000-0000-0000-0000000000a1'); insert into r(t) values ('vue_apres_des : PROBLÈME'); exception when others then insert into r(t) values ('9. fonction du serveur : '||sqlerrm); end $$;
create temp table ids(nom text, id bigint) on commit drop; grant all on ids to authenticated;
insert into ids select 'e1', public.proposer_echange('aaaaaaaa-0000-0000-0000-000000000001', '00000000-0000-0000-0000-0000000000b2', array['t-a1'], array['t-b1']);
insert into r(t) select '10. même proposition renvoyée : même numéro ? '||(public.proposer_echange('aaaaaaaa-0000-0000-0000-000000000001', '00000000-0000-0000-0000-0000000000b2', array['t-a1'], array['t-b1']) = (select id from ids where nom='e1'));
insert into ids select 'e2', public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', array['t-a1'], array['t-b2']);
do $$ begin perform public.repondre_echange((select id from ids where nom='e1'), 1, true); insert into r(t) values ('accepter sa propre proposition : PROBLÈME'); exception when others then insert into r(t) values ('11. accepter ma propre proposition (attendu echange_introuvable) : '||sqlerrm); end $$;
-- B modifie e1 : il donne b1 et b2, demande a1
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000b2","role":"authenticated"}',true);
insert into r(t) select '12. B voit : '||string_agg(format('%s donne=%s reçoit=%s à_moi=%s', pseudo, je_donne, je_recois, a_moi), ' | ') from public.mes_echanges();
select public.modifier_echange((select id from ids where nom='e1'), 1, array['t-b1','t-b2'], array['t-a1']);
select public.modifier_echange((select id from ids where nom='e1'), 1, array['t-b1','t-b2'], array['t-a1']); -- renvoyée : sans effet
-- A accepte la version 2
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000a1","role":"authenticated"}',true);
do $$ begin perform public.repondre_echange((select id from ids where nom='e1'), 1, true); insert into r(t) values ('ancienne version : PROBLÈME'); exception when others then insert into r(t) values ('13. accepter l''ancienne version (attendu echange_introuvable) : '||sqlerrm); end $$;
insert into r(t) select '14. A accepte la version 2 : '||public.repondre_echange((select id from ids where nom='e1'), 2, true);
insert into r(t) select '15. réponse renvoyée : '||public.repondre_echange((select id from ids where nom='e1'), 2, true);
reset role;
insert into r(t) select '16. cartes de A : '||array_to_string(array(select carte from public.cartes_possedees where joueur='00000000-0000-0000-0000-0000000000a1' order by 1),',');
insert into r(t) select '17. cartes de B : '||array_to_string(array(select carte from public.cartes_possedees where joueur='00000000-0000-0000-0000-0000000000b2' order by 1),',');
insert into r(t) select '18. e2 (a1 n''est plus à A) : '||statut||' '||coalesce(motif,'') from public.echanges where id=(select id from ids where nom='e2');
insert into r(t) select '19. vue de A (téléphone de A) : '||array_to_string(array(select unnest(vue) order by 1),',') from public.joueurs where id='00000000-0000-0000-0000-0000000000a1';
insert into r(t) select '20. vue de B (inchangée, B peut être hors ligne) : '||array_to_string(array(select unnest(vue) order by 1),',') from public.joueurs where id='00000000-0000-0000-0000-0000000000b2';
set local role authenticated;
-- Refuser, annuler, expirer, retirer un ami
insert into ids select 'e3', public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', array['t-a2'], '{}');
insert into ids select 'e4', public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', array['t-a2'], '{}');
insert into ids select 'e5', public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', '{}', array['t-a1']);
select public.annuler_echange((select id from ids where nom='e4'));
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000b2","role":"authenticated"}',true);
do $$ begin perform public.annuler_echange((select id from ids where nom='e3')); end $$;
insert into r(t) select '21. B refuse e3 : '||public.repondre_echange((select id from ids where nom='e3'), 1, false);
reset role;
update public.echanges set maj_le = now() - interval '8 days' where id = (select id from ids where nom='e5');
insert into r(t) select '22. vue_apres_des(B) par le serveur : '||public.vue_apres_des('00000000-0000-0000-0000-0000000000b2')::text;
set local role authenticated;
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000a1","role":"authenticated"}',true);
insert into ids select 'e6', public.proposer_echange(gen_random_uuid(), '00000000-0000-0000-0000-0000000000b2', array['t-a2'], '{}');
insert into r(t) select '23. A voit : '||string_agg(format('%s %s vu=%s', id - (select min(id) from ids), statut, vu), ' | ' order by id) from public.mes_echanges();
select public.vu_echanges(array(select id from ids));
insert into r(t) select '24. après « vu », non vus : '||count(*) from public.mes_echanges() where not vu;
select set_config('request.jwt.claims','{"sub":"00000000-0000-0000-0000-0000000000b2","role":"authenticated"}',true);
select public.retirer_ami('00000000-0000-0000-0000-0000000000a1');
reset role;
insert into r(t) select '25. e6 après « retirer un ami » : '||statut||' '||motif from public.echanges where id=(select id from ids where nom='e6');
select t from r order by n;
rollback;
rollback;
