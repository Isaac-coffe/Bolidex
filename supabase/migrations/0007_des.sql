-- Bolidex, étape 2 : les dés tirés d'avance contre la triche. (Isaac Coffe et Claude, 27/12/2026)
--
-- Le serveur donne 40 « dés » (des nombres au hasard) à l'appareil actif. Chaque paquet ouvert utilise le
-- dé suivant ; tout le hasard du paquet vient de lui (js/tirage.js). Au retour du réseau, la fonction
-- « des » (supabase/functions/des) refait chaque tirage avec le même dé et n'accepte que les cartes qui
-- correspondent, au rythme permis (1 paquet toutes les 20 minutes, réserve de 3).
-- Personne ne lit ni n'écrit ces listes directement : seule la fonction « des », côté serveur, y touche.

create table public.des (
  joueur uuid not null references public.joueurs (id) on delete cascade,
  numero integer not null,
  valeur bigint not null check (valeur between 0 and 4294967295),
  session uuid not null,              -- appareil qui l'a reçu
  donne_le timestamptz not null default now(),
  -- Rempli quand le paquet est rendu au serveur :
  statut text check (statut in ('accepte', 'refuse', 'annule')),
  ouvert_le timestamptz,              -- heure d'ouverture (heure du téléphone, recalée sur celle du serveur)
  verifie_le timestamptz,
  choix jsonb,                        -- {marque, theme, premier, jour}
  cartes text[],
  motif text,                         -- pourquoi un paquet a été refusé
  primary key (joueur, numero)
);
create index des_libres on public.des (joueur) where statut is null;
alter table public.des enable row level security; -- aucune règle : fermé à tous sauf au serveur

-- Versions du catalogue déjà vues (allégées aux champs du tirage), pour refaire un tirage fait avec une
-- version un peu ancienne du jeu (téléphone resté hors ligne pendant une mise à jour).
create table public.catalogues (
  empreinte text primary key,
  cartes jsonb not null,
  vu_le timestamptz not null default now()
);
alter table public.catalogues enable row level security;

-- La réserve de paquets appartient au compte, et le serveur la suit avec sa propre horloge.
alter table public.joueurs
  add column paquets_n integer not null default 3,      -- 3 paquets offerts au départ
  add column paquets_prochain timestamptz,             -- quand le prochain paquet arrive
  add column paquets_maj timestamptz not null default now(), -- dernière mise à jour de la réserve
  add column jour_choix text;                          -- dernier jour (date du téléphone) où le paquet à marques a été choisi

revoke all on table public.des, public.catalogues from anon, authenticated;

-- État d'un joueur pour la fonction « des » : profil, réserve, collection, dés libres.
create function public.etat_des(p_joueur uuid) returns json
language sql stable security definer set search_path = '' as $$
  select json_build_object(
    'pseudo', j.pseudo, 'session_active', j.session_active,
    'paquets_n', j.paquets_n, 'paquets_prochain', j.paquets_prochain, 'paquets_maj', j.paquets_maj,
    'jour_choix', j.jour_choix,
    'cartes', (select coalesce(json_agg(c.carte), '[]'::json) from public.cartes_possedees c where c.joueur = j.id),
    'des', (select coalesce(json_agg(json_build_object('numero', d.numero, 'valeur', d.valeur, 'session', d.session) order by d.numero), '[]'::json)
            from public.des d where d.joueur = j.id and d.statut is null),
    'dernier', (select coalesce(max(d.numero), 0) from public.des d where d.joueur = j.id))
  from public.joueurs j where j.id = p_joueur;
$$;

-- Enregistre d'un seul coup le résultat d'une vérification : paquets acceptés ou refusés, cartes gagnées,
-- réserve, jour du paquet à marques, nouveaux dés. Si un dé a déjà servi entre-temps, rien n'est écrit.
create function public.enregistrer_des(p_joueur uuid, p_session uuid, p_resultats jsonb, p_reserve jsonb, p_nouveaux jsonb)
returns void language plpgsql security definer set search_path = '' as $$
declare
  r jsonb;
  active uuid;
begin
  select session_active into active from public.joueurs where id = p_joueur for update;
  if not found then raise exception 'pas_de_pseudo'; end if;
  if active is not null and active <> p_session then raise exception 'autre_appareil'; end if;
  for r in select * from jsonb_array_elements(coalesce(p_resultats, '[]'::jsonb)) loop
    update public.des set statut = r ->> 'statut', ouvert_le = (r ->> 'ouvert_le')::timestamptz, verifie_le = now(),
      choix = r -> 'choix', cartes = array(select jsonb_array_elements_text(coalesce(r -> 'cartes', '[]'::jsonb))),
      motif = r ->> 'motif'
    where joueur = p_joueur and numero = (r ->> 'numero')::integer and session = p_session and statut is null;
    if not found then raise exception 'de_deja_utilise'; end if;
    if r ->> 'statut' = 'accepte' then
      insert into public.cartes_possedees (joueur, carte, origine)
        select p_joueur, c, 'paquet' from jsonb_array_elements_text(r -> 'cartes') c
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
end $$;

-- Garde une version du catalogue (la fonction « des » l'appelle quand elle en découvre une nouvelle).
create function public.garder_catalogue(p_empreinte text, p_cartes jsonb) returns void
language sql security definer set search_path = '' as $$
  insert into public.catalogues (empreinte, cartes) values (p_empreinte, p_cartes) on conflict do nothing;
$$;

revoke all on function public.etat_des(uuid), public.enregistrer_des(uuid, uuid, jsonb, jsonb, jsonb),
  public.garder_catalogue(text, jsonb) from public, anon, authenticated;
grant execute on function public.etat_des(uuid), public.enregistrer_des(uuid, uuid, jsonb, jsonb, jsonb),
  public.garder_catalogue(text, jsonb) to service_role;

-- Prendre la main sur un nouvel appareil annule les dés pas encore utilisés des autres appareils.
create or replace function public.prendre_la_main() returns void
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  ici uuid := public.session_courante();
begin
  if moi is null or ici is null then raise exception 'non_connecte'; end if;
  update public.joueurs set session_active = ici where id = moi;
  delete from auth.sessions where user_id = moi and id <> ici;
  update public.des set statut = 'annule', verifie_le = now(), motif = 'autre_appareil'
    where joueur = moi and statut is null and session <> ici;
end $$;

-- Réinitialiser : la collection est vidée, la réserve revient à 3 paquets, le paquet à marques redevient
-- possible. Les dés pas encore utilisés restent valables (le tirage dépend de la collection, pas du dé seul).
create or replace function public.reinitialiser_collection() returns timestamptz
language plpgsql security definer set search_path = '' as $$
declare
  t timestamptz := clock_timestamp();
begin
  perform public.verifier_appareil();
  delete from public.cartes_possedees where joueur = auth.uid();
  update public.joueurs set reinit_le = t, paquets_n = 3, paquets_prochain = null, paquets_maj = t, jour_choix = null
    where id = auth.uid();
  return t;
end $$;
