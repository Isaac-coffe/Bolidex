-- Un compte ne peut être ouvert que sur un appareil à la fois (décision d'Isaac, 27/12/2026) :
-- comme on joue hors ligne, deux appareils ouverts en même temps créeraient des conflits.
-- Se connecter sur un nouvel appareil déconnecte l'ancien (téléphone cassé : on ne perd rien).
-- Le serveur retient la session de l'appareil actif ; les autres sessions sont supprimées, et toute
-- demande venant d'un autre appareil est refusée (« autre_appareil »). (Claude, IA)
alter table public.joueurs add column session_active uuid;

-- Session de l'appel en cours (Supabase la met dans le jeton de connexion).
create function public.session_courante() returns uuid
language sql stable set search_path = '' as $$
  select nullif(auth.jwt() ->> 'session_id', '')::uuid;
$$;

-- Refuse la demande si le compte a été ouvert depuis sur un autre appareil.
create function public.verifier_appareil() returns void
language plpgsql stable security definer set search_path = '' as $$
declare
  active uuid;
begin
  if auth.uid() is null then raise exception 'non_connecte'; end if;
  select session_active into active from public.joueurs where id = auth.uid();
  if active is not null and active is distinct from public.session_courante() then
    raise exception 'autre_appareil';
  end if;
end $$;

-- Ouvrir le compte sur cet appareil : il devient l'appareil actif, les autres sont déconnectés.
create function public.prendre_la_main() returns void
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  ici uuid := public.session_courante();
begin
  if moi is null or ici is null then raise exception 'non_connecte'; end if;
  update public.joueurs set session_active = ici where id = moi;
  delete from auth.sessions where user_id = moi and id <> ici;
end $$;

-- Le profil dit aussi si le compte est ouvert ailleurs (pour prévenir avant de déconnecter l'autre appareil).
drop function public.mon_profil();
create function public.mon_profil() returns table (pseudo text, reinit_le timestamptz, autre_appareil boolean)
language sql stable security definer set search_path = '' as $$
  select j.pseudo, j.reinit_le,
    j.session_active is not null and j.session_active is distinct from public.session_courante()
      and exists (select 1 from auth.sessions s where s.id = j.session_active)
  from public.joueurs j where j.id = auth.uid();
$$;

create or replace function public.mes_cartes() returns text[]
language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.verifier_appareil();
  return (select coalesce(array_agg(c.carte), '{}') from public.cartes_possedees c where c.joueur = auth.uid());
end $$;

create or replace function public.envoyer_collection_test(cartes text[]) returns integer
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  n integer;
begin
  if moi is null then raise exception 'non_connecte'; end if;
  if not exists (select 1 from public.joueurs where id = moi) then raise exception 'pas_de_pseudo'; end if;
  perform public.verifier_appareil();
  if coalesce(array_length(cartes, 1), 0) > 5000 then raise exception 'trop_de_cartes'; end if;
  insert into public.cartes_possedees (joueur, carte, origine)
    select moi, c, 'test' from unnest(cartes) as c
    where char_length(c) between 1 and 80
  on conflict do nothing;
  get diagnostics n = row_count;
  return n;
end $$;

create or replace function public.reinitialiser_collection() returns timestamptz
language plpgsql security definer set search_path = '' as $$
declare
  t timestamptz := clock_timestamp();
begin
  perform public.verifier_appareil();
  delete from public.cartes_possedees where joueur = auth.uid();
  update public.joueurs set reinit_le = t where id = auth.uid();
  return t;
end $$;

-- Un nouveau joueur qui choisit son pseudo devient aussi l'appareil actif.
create or replace function public.choisir_pseudo(p text) returns text
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  propre text := btrim(p);
begin
  if moi is null then raise exception 'non_connecte'; end if;
  if exists (select 1 from public.joueurs where id = moi) then raise exception 'pseudo_deja_choisi'; end if;
  if propre is null or char_length(propre) not between 3 and 26 or propre ~ '[[:cntrl:]]' then
    raise exception 'pseudo_invalide';
  end if;
  if exists (select 1 from public.joueurs where lower(pseudo) = lower(propre)) then raise exception 'pseudo_pris'; end if;
  insert into public.joueurs (id, pseudo, session_active) values (moi, propre, public.session_courante());
  return propre;
exception when unique_violation then
  raise exception 'pseudo_pris';
end $$;

revoke all on function public.session_courante(), public.verifier_appareil(), public.prendre_la_main(),
  public.mon_profil(), public.mes_cartes() from public, anon;
revoke all on function public.session_courante(), public.verifier_appareil() from authenticated;
grant execute on function public.prendre_la_main(), public.mon_profil(), public.mes_cartes() to authenticated;
