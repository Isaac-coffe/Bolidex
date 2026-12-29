-- Tests pirates du parrainage (Claude, IA, 29/12/2026). Il faut au moins deux joueurs : A parraine B.
-- Tout est annulé à la fin (rollback). Résultat attendu : « 1:true 2:true … 16:true ».
begin;
create temp table r (n int, ok text) on commit drop;
grant all on r to authenticated;
do $$ declare a uuid; b uuid; sa uuid; sb uuid; begin
  select id, session_active into a, sa from public.joueurs order by cree_le limit 1;
  select id, session_active into b, sb from public.joueurs where id <> a order by cree_le limit 1;
  perform set_config('test.a', json_build_object('sub', a, 'role','authenticated','session_id', sa)::text, true);
  perform set_config('test.b', json_build_object('sub', b, 'role','authenticated','session_id', sb)::text, true);
  perform set_config('test.ida', a::text, true); perform set_config('test.pseudoa', (select pseudo from public.joueurs where id = a), true); perform set_config('test.idb', b::text, true);
  -- les deux comptes font comme s'ils venaient d'être créés, sans parrain ni cadeau
  update public.joueurs set cree_le = now(), parrain = null, parraine_le = null, parrain_recompense = false where id in (a, b);
  delete from public.cadeaux where joueur in (a, b);
  delete from public.emails_parraines;
  delete from public.des where joueur = b and statut = 'accepte';
end $$;
-- A lit son code (créé la première fois, toujours le même ensuite)
select set_config('request.jwt.claims', current_setting('test.a'), true);
set local role authenticated;
do $$ declare m json; begin
  m := public.mon_parrainage();
  insert into r values (1, (m->>'code' ~ '^[A-HJKMNP-Z2-9]{6}$' and public.mon_parrainage()->>'code' = m->>'code')::text);
  perform set_config('test.code', m->>'code', true);
  -- personne ne lit les listes directement
  begin perform 1 from public.cadeaux; insert into r values (2,'false'); exception when others then insert into r values (2,'true'); end;
  begin perform public.recompenser_parrain(auth.uid()); insert into r values (3,'false'); exception when others then insert into r values (3,'true'); end;
end $$;
reset role;
-- B : son propre code, un code inconnu, puis celui de A écrit en minuscules avec des espaces
select set_config('request.jwt.claims', current_setting('test.b'), true);
set local role authenticated;
do $$ declare m json; begin
  m := public.mon_parrainage();
  begin perform public.utiliser_code_parrainage(m->>'code'); insert into r values (4,'false'); exception when others then insert into r values (4,(sqlerrm='propre_code')::text); end;
  begin perform public.utiliser_code_parrainage('ZZZZZZ'); insert into r values (5,'false'); exception when others then insert into r values (5,(sqlerrm='code_inconnu')::text); end;
  insert into r values (6, (public.utiliser_code_parrainage(' ' || lower(substr(current_setting('test.code'),1,3)) || ' ' || lower(substr(current_setting('test.code'),4)))
    = current_setting('test.pseudoa'))::text);
  begin perform public.utiliser_code_parrainage(current_setting('test.code')); insert into r values (7,'false'); exception when others then insert into r values (7,(sqlerrm='deja_parraine')::text); end;
  insert into r values (8, (public.mon_parrainage()->>'mon_parrain' is not null and public.mon_parrainage()->>'saisie_jusqu' is null)::text);
end $$;
reset role;
do $$ declare ja uuid := current_setting('test.ida')::uuid; jb uuid := current_setting('test.idb')::uuid; n int; begin
  -- A ne peut pas prendre B pour parrain (parrainage croisé) ; B a un paquet, A pas encore
  perform set_config('request.jwt.claims', current_setting('test.a'), true);
  begin perform public.utiliser_code_parrainage((select code_parrainage from public.joueurs where id = jb)); insert into r values (9,'false');
  exception when others then insert into r values (9,(sqlerrm='parrainage_croise')::text); end;
  insert into r values (10, ((select count(*) from public.cadeaux where joueur = jb and raison = 'filleul') = 1
                          and (select count(*) from public.cadeaux where joueur = ja) = 0)::text);
  -- B ouvre 5 paquets : A reçoit son paquet, une seule fois
  insert into public.des (joueur, numero, valeur, session, statut)
    select jb, 900000 + i, 1, gen_random_uuid(), 'accepte' from generate_series(1, 5) i;
  perform public.recompenser_parrain(jb); perform public.recompenser_parrain(jb);
  insert into r values (11, ((select count(*) from public.cadeaux where joueur = ja and raison = 'parrain' and de_qui = (select pseudo from public.joueurs where id = jb)) = 1)::text);
  -- Plafond : A a déjà 5 paquets de parrain, un nouveau filleul ne lui en donne pas de 6e
  insert into public.cadeaux (joueur, valeur, raison) select ja, 1, 'parrain' from generate_series(1, 4);
  update public.joueurs set parrain_recompense = false where id = jb;
  perform public.recompenser_parrain(jb);
  insert into r values (12, ((select count(*) from public.cadeaux where joueur = ja and raison = 'parrain') = 5
                          and (select parrain_recompense from public.joueurs where id = jb))::text);
  -- Même adresse e-mail (compte supprimé puis recréé) : refusé
  update public.joueurs set parrain = null, parraine_le = null where id = jb;
  perform set_config('request.jwt.claims', current_setting('test.b'), true);
  begin perform public.utiliser_code_parrainage((select code_parrainage from public.joueurs where id = ja)); insert into r values (13,'false');
  exception when others then insert into r values (13,(sqlerrm='email_deja_parraine')::text); end;
  -- Trop tard (plus de 7 jours)
  update public.joueurs set cree_le = now() - interval '8 days' where id = jb;
  begin perform public.utiliser_code_parrainage((select code_parrainage from public.joueurs where id = ja)); insert into r values (14,'false');
  exception when others then insert into r values (14,(sqlerrm='parrainage_trop_tard')::text); end;
  -- Variantes d'une même boîte
  insert into r values (15, (public.empreinte_email('I.Saac+bolidex@GoogleMail.com') = public.empreinte_email('isaac@gmail.com')
                          and public.empreinte_email('a+1@proton.me') = public.empreinte_email('A@proton.me')
                          and public.empreinte_email('a.b@proton.me') <> public.empreinte_email('ab@proton.me'))::text);
  -- Le paquet offert, rendu et accepté : la carte est marquée « parrainage »
  select id into n from public.cadeaux where joueur = jb and raison = 'filleul';
  perform public.enregistrer_des(jb, (select session_active from public.joueurs where id = jb),
    jsonb_build_array(jsonb_build_object('cadeau', n, 'statut', 'accepte', 'ouvert_le', now(), 'cartes', jsonb_build_array('zz-test-leg'))),
    jsonb_build_object('n', 3, 'prochain', null, 'maj', now(), 'jour_choix', null), '[]'::jsonb);
  insert into public.amities (de, a, statut) values (ja, jb, 'ami') on conflict do nothing;
  update public.amities am set statut = 'ami' where (am.de = ja and am.a = jb) or (am.de = jb and am.a = ja);
  -- depuis la migration 0018, elle s'échange comme les autres
  begin perform public.verifier_proposition(jb, ja, array['zz-test-leg'], '{}');
    insert into r values (16, ((public.vue_apres_des(jb)->'parrainage')::jsonb ? 'zz-test-leg'
      and jsonb_array_length((public.vue_apres_des(jb)->'cadeaux')::jsonb) = 0)::text);
  exception when others then insert into r values (16, 'false : ' || sqlerrm); end;
end $$;
select string_agg(n || ':' || ok, ' ' order by n) from r;
rollback;
