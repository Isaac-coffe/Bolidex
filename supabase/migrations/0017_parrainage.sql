-- Bolidex : le parrainage. (Isaac Coffe et Claude, 29/12/2026)
--
-- Règles (décisions d'Isaac) :
--   * chaque joueur a un code permanent de 6 caractères, sans lettres qu'on confond (pas de O, 0, I, 1, L) ;
--   * un nouveau joueur peut entrer le code d'un ami juste après son pseudo, ou dans les Paramètres pendant
--     les 7 jours qui suivent la création de son compte ; un seul parrain par compte ;
--   * le filleul reçoit tout de suite un paquet légendaire ; le parrain reçoit le sien quand le filleul a
--     ouvert 5 paquets ; un parrain est récompensé pour 5 filleuls au plus ;
--   * une même adresse e-mail ne profite qu'une fois du parrainage, même si le compte est supprimé puis
--     recréé : on garde pour cela une empreinte (SHA-256) de l'adresse, jamais l'adresse elle-même. Les
--     variantes d'une même boîte comptent pour une seule adresse (« nom+1@… », et les points chez Gmail) ;
--   * pas son propre code, pas de parrainage croisé (A parraine B et B parraine A) ;
--   * une carte gagnée dans un paquet de parrainage ne s'échange pas (sinon de faux comptes pourraient
--     donner leur légendaire à un compte principal).
--
-- Le paquet légendaire offert est un « cadeau » : un dé à part, qui tire une carte légendaire (thème
-- « legende » de js/tirage.js) avec la collection du moment, comme un paquet normal. Le téléphone l'ouvre,
-- même hors ligne, et la fonction « des » le vérifie en refaisant le tirage : aucun doublon possible.

-- ----- Les listes -----

alter table public.joueurs
  add column code_parrainage text unique check (code_parrainage ~ '^[A-HJKMNP-Z2-9]{6}$'),
  add column parrain uuid references public.joueurs (id) on delete set null,
  add column parraine_le timestamptz,
  add column parrain_recompense boolean not null default false; -- le parrain a eu son paquet (ou son plafond était atteint)
create index joueurs_parrain on public.joueurs (parrain) where parrain is not null;

-- Paquets offerts (aujourd'hui : le parrainage). Effacés avec le compte du joueur qui les reçoit.
create table public.cadeaux (
  id bigint generated always as identity primary key,
  joueur uuid not null references public.joueurs (id) on delete cascade,
  valeur bigint not null check (valeur between 0 and 4294967295), -- le dé du paquet
  raison text not null check (raison in ('filleul', 'parrain')),
  de_qui text not null default '',     -- le pseudo du parrain (filleul) ou du filleul (parrain), au moment du cadeau
  cree_le timestamptz not null default now(),
  -- Rempli quand le paquet est rendu au serveur :
  statut text check (statut in ('accepte', 'refuse')),
  ouvert_le timestamptz,
  verifie_le timestamptz,
  cartes text[],
  motif text
);
create index cadeaux_joueur on public.cadeaux (joueur);
alter table public.cadeaux enable row level security; -- aucune règle : on passe par les fonctions ci-dessous
revoke all on table public.cadeaux from anon, authenticated;

-- Empreintes des adresses e-mail qui ont déjà profité d'un parrainage (gardées après la suppression du compte).
create table public.emails_parraines (
  empreinte text primary key,
  le timestamptz not null default now()
);
alter table public.emails_parraines enable row level security;
revoke all on table public.emails_parraines from anon, authenticated;

alter table public.cartes_possedees drop constraint cartes_possedees_origine_check;
alter table public.cartes_possedees add constraint cartes_possedees_origine_check
  check (origine in ('test', 'paquet', 'echange', 'parrainage'));

-- ----- Outils internes (personne ne peut les appeler directement) -----

-- Une adresse ramenée à sa boîte : minuscules, sans « +… », sans les points chez Gmail.
create function public.empreinte_email(e text) returns text
language plpgsql immutable set search_path = '' as $$
declare
  l text := split_part(lower(btrim(coalesce(e, ''))), '@', 1);
  d text := split_part(lower(btrim(coalesce(e, ''))), '@', 2);
begin
  l := split_part(l, '+', 1);
  if d in ('gmail.com', 'googlemail.com') then l := replace(l, '.', ''); d := 'gmail.com'; end if;
  return encode(sha256(convert_to(l || '@' || d, 'UTF8')), 'hex');
end $$;

-- Un dé au hasard (32 bits).
create function public.de_au_hasard() returns bigint
language sql volatile set search_path = '' as $$
  select floor(random() * 4294967296)::bigint;
$$;

-- Le parrain du filleul f reçoit son paquet si f a ouvert 5 paquets (5 filleuls récompensés au plus).
create function public.recompenser_parrain(f uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare
  p uuid;
  fait boolean;
  nom text;
begin
  select j.parrain, j.parrain_recompense, j.pseudo into p, fait, nom from public.joueurs j where j.id = f;
  if p is null or fait then return; end if;
  if (select count(*) from public.des d where d.joueur = f and d.statut = 'accepte') < 5 then return; end if;
  perform pg_advisory_xact_lock(hashtext('parrain:' || p::text)); -- deux filleuls en même temps : pas de 6e paquet
  update public.joueurs set parrain_recompense = true where id = f and not parrain_recompense;
  if not found then return; end if;
  if (select count(*) from public.cadeaux c where c.joueur = p and c.raison = 'parrain') < 5 then
    insert into public.cadeaux (joueur, valeur, raison, de_qui) values (p, public.de_au_hasard(), 'parrain', nom);
  end if;
end $$;

-- ----- Ce que l'appli appelle -----

-- Mon parrainage : mon code (créé la première fois), mes filleuls, et si je peux encore entrer un code.
create function public.mon_parrainage() returns json
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  j public.joueurs;
  c text;
begin
  select * into j from public.joueurs where id = moi;
  if not found then raise exception 'pas_de_pseudo'; end if;
  c := j.code_parrainage;
  while c is null loop
    c := array_to_string(array(select substr('ABCDEFGHJKMNPQRSTUVWXYZ23456789', 1 + floor(random() * 31)::int, 1)
                               from generate_series(1, 6)), '');
    begin
      update public.joueurs set code_parrainage = c where id = moi and code_parrainage is null;
      if not found then select code_parrainage into c from public.joueurs where id = moi; end if;
    exception when unique_violation then c := null; -- code déjà pris : on en tire un autre
    end;
  end loop;
  return json_build_object(
    'code', c,
    'filleuls', (select coalesce(json_agg(json_build_object(
        'pseudo', f.pseudo,
        'paquets', least(5, (select count(*) from public.des d where d.joueur = f.id and d.statut = 'accepte')),
        'recompense', f.parrain_recompense) order by f.parraine_le), '[]'::json)
      from public.joueurs f where f.parrain = moi),
    'recompenses', (select count(*) from public.cadeaux k where k.joueur = moi and k.raison = 'parrain'),
    'mon_parrain', (select p.pseudo from public.joueurs p where p.id = j.parrain),
    'saisie_jusqu', case when j.parraine_le is null and j.cree_le > now() - interval '7 days'
                         then j.cree_le + interval '7 days' end);
end $$;

-- Entrer le code d'un ami. Renvoie le pseudo du parrain ; le paquet légendaire arrive au prochain passage
-- au serveur (fonction « des »).
create function public.utiliser_code_parrainage(code text) returns text
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  j public.joueurs;
  p public.joueurs;
  c text := upper(regexp_replace(coalesce(code, ''), '[^A-Za-z0-9]', '', 'g'));
  e text;
begin
  perform public.verifier_appareil();
  select * into j from public.joueurs where id = moi for update;
  if not found then raise exception 'pas_de_pseudo'; end if;
  if j.parraine_le is not null then raise exception 'deja_parraine'; end if;
  if j.cree_le < now() - interval '7 days' then raise exception 'parrainage_trop_tard'; end if;
  select * into p from public.joueurs where code_parrainage = c;
  if not found then raise exception 'code_inconnu'; end if;
  if p.id = moi then raise exception 'propre_code'; end if;
  if p.parrain = moi then raise exception 'parrainage_croise'; end if;
  select u.email into e from auth.users u where u.id = moi;
  insert into public.emails_parraines (empreinte) values (public.empreinte_email(e)) on conflict do nothing;
  if not found then raise exception 'email_deja_parraine'; end if;
  update public.joueurs set parrain = p.id, parraine_le = now() where id = moi;
  insert into public.cadeaux (joueur, valeur, raison, de_qui) values (moi, public.de_au_hasard(), 'filleul', p.pseudo);
  perform public.recompenser_parrain(moi); -- s'il avait déjà ouvert 5 paquets
  return p.pseudo;
end $$;

-- ----- La fonction « des » vérifie aussi les paquets offerts -----

create or replace function public.etat_des(p_joueur uuid) returns json
language sql stable security definer set search_path = '' as $$
  select json_build_object(
    'pseudo', j.pseudo, 'session_active', j.session_active,
    'paquets_n', j.paquets_n, 'paquets_prochain', j.paquets_prochain, 'paquets_maj', j.paquets_maj,
    'jour_choix', j.jour_choix,
    'cartes', (select coalesce(json_agg(c.carte), '[]'::json) from public.cartes_possedees c where c.joueur = j.id),
    'vue', to_json(j.vue),
    'des', (select coalesce(json_agg(json_build_object('numero', d.numero, 'valeur', d.valeur, 'session', d.session) order by d.numero), '[]'::json)
            from public.des d where d.joueur = j.id and d.statut is null),
    'dernier', (select coalesce(max(d.numero), 0) from public.des d where d.joueur = j.id),
    'cadeaux', (select coalesce(json_agg(json_build_object('id', k.id, 'valeur', k.valeur) order by k.id), '[]'::json)
                from public.cadeaux k where k.joueur = j.id and k.statut is null))
  from public.joueurs j where j.id = p_joueur;
$$;

-- Un résultat avec « cadeau » concerne un paquet offert ; les autres, un dé ordinaire (comme avant).
create or replace function public.enregistrer_des(p_joueur uuid, p_session uuid, p_resultats jsonb, p_reserve jsonb, p_nouveaux jsonb)
returns void language plpgsql security definer set search_path = '' as $$
declare
  r jsonb;
  active uuid;
begin
  select session_active into active from public.joueurs where id = p_joueur for update;
  if not found then raise exception 'pas_de_pseudo'; end if;
  if active is not null and active <> p_session then raise exception 'autre_appareil'; end if;
  for r in select * from jsonb_array_elements(coalesce(p_resultats, '[]'::jsonb)) loop
    if r ? 'cadeau' then
      update public.cadeaux set statut = r ->> 'statut', ouvert_le = (r ->> 'ouvert_le')::timestamptz, verifie_le = now(),
        cartes = array(select jsonb_array_elements_text(coalesce(r -> 'cartes', '[]'::jsonb))), motif = r ->> 'motif'
      where joueur = p_joueur and id = (r ->> 'cadeau')::bigint and statut is null;
      if not found then raise exception 'de_deja_utilise'; end if;
    else
      update public.des set statut = r ->> 'statut', ouvert_le = (r ->> 'ouvert_le')::timestamptz, verifie_le = now(),
        choix = r -> 'choix', cartes = array(select jsonb_array_elements_text(coalesce(r -> 'cartes', '[]'::jsonb))),
        motif = r ->> 'motif'
      where joueur = p_joueur and numero = (r ->> 'numero')::integer and session = p_session and statut is null;
      if not found then raise exception 'de_deja_utilise'; end if;
    end if;
    if r ->> 'statut' = 'accepte' then
      insert into public.cartes_possedees (joueur, carte, origine)
        select p_joueur, c, case when r ? 'cadeau' then 'parrainage' else 'paquet' end from jsonb_array_elements_text(r -> 'cartes') c
      on conflict do nothing;
    end if;
  end loop;
  update public.joueurs set
    paquets_n = (p_reserve ->> 'n')::integer,
    paquets_prochain = (p_reserve ->> 'prochain')::timestamptz,
    paquets_maj = (p_reserve ->> 'maj')::timestamptz,
    jour_choix = p_reserve ->> 'jour_choix'
  where id = p_joueur;
  insert into public.des (joueur, numero, valeur, session)
    select p_joueur, (d ->> 'numero')::integer, (d ->> 'valeur')::bigint, p_session
    from jsonb_array_elements(coalesce(p_nouveaux, '[]'::jsonb)) d;
  perform public.recompenser_parrain(p_joueur);
end $$;

-- Après la vérification : en plus, les paquets offerts pas encore ouverts et les cartes qui ne s'échangent pas.
create or replace function public.vue_apres_des(p_joueur uuid) returns json
language plpgsql security definer set search_path = '' as $$
declare
  c text[];
  x text[];
begin
  perform public.expirer_echanges();
  c := public.cartes_de(p_joueur);
  x := array(select v from unnest(public.exclues(p_joueur)) v where not v = any (c));
  update public.joueurs set vue = c || x where id = p_joueur;
  return json_build_object('cartes', c, 'exclues', x,
    'cadeaux', (select coalesce(json_agg(json_build_object('id', k.id, 'valeur', k.valeur, 'raison', k.raison, 'de_qui', k.de_qui) order by k.id), '[]'::json)
                from public.cadeaux k where k.joueur = p_joueur and k.statut is null),
    'parrainage', (select coalesce(array_agg(p.carte), '{}') from public.cartes_possedees p where p.joueur = p_joueur and p.origine = 'parrainage'));
end $$;

-- Échanges : une carte gagnée par parrainage ne s'échange pas.
create or replace function public.verifier_proposition(moi uuid, ami uuid, p_donne text[], p_demande text[]) returns void
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.sont_amis(moi, ami) then raise exception 'pas_ami'; end if;
  perform public.verifier_liste(p_donne);
  perform public.verifier_liste(p_demande);
  if coalesce(array_length(p_donne, 1), 0) + coalesce(array_length(p_demande, 1), 0) = 0 then raise exception 'echange_vide'; end if;
  if public.contient_secrete(p_donne || p_demande) then raise exception 'carte_secrete'; end if;
  if exists (select 1 from public.cartes_possedees c where c.origine = 'parrainage'
             and ((c.joueur = moi and c.carte = any (p_donne)) or (c.joueur = ami and c.carte = any (p_demande))))
    then raise exception 'carte_parrainage'; end if;
  if not public.echange_possible(moi, ami, p_donne, p_demande) then raise exception 'carte_indisponible'; end if;
end $$;

revoke all on function public.empreinte_email(text), public.de_au_hasard(), public.recompenser_parrain(uuid)
  from public, anon, authenticated;
revoke all on function public.etat_des(uuid), public.enregistrer_des(uuid, uuid, jsonb, jsonb, jsonb), public.vue_apres_des(uuid),
  public.verifier_proposition(uuid, uuid, text[], text[]) from public, anon, authenticated;
grant execute on function public.etat_des(uuid), public.enregistrer_des(uuid, uuid, jsonb, jsonb, jsonb), public.vue_apres_des(uuid)
  to service_role;
revoke all on function public.mon_parrainage(), public.utiliser_code_parrainage(text) from public, anon;
grant execute on function public.mon_parrainage(), public.utiliser_code_parrainage(text) to authenticated;
