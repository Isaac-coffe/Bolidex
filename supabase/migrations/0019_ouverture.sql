-- Ouverture du jeu (Isaac Coffe et Claude, 30/12/2026).
-- Le compte devient obligatoire pour jouer. Tant que le Bolidex n'est pas sorti, seuls les comptes
-- administrateurs peuvent jouer : un autre joueur ne peut ni créer de compte (pseudo) ni enregistrer de paquet.
-- La date de sortie se règle ici, sans nouvelle version de l'appli (l'appli affiche alors un compte à rebours) :
--   update public.reglages set ouverture = '2027-06-01 18:00+02';
-- Tant qu'elle est vide (null), le jeu est fermé et l'appli dit « date de sortie pas encore prévue ».

create table public.reglages (
  id integer primary key default 1 check (id = 1),
  ouverture timestamptz
);
insert into public.reglages (id, ouverture) values (1, null);
alter table public.reglages enable row level security;
revoke all on table public.reglages from anon, authenticated;

-- Date de sortie (ou null), lisible par tous, même sans compte.
create function public.date_ouverture() returns timestamptz
language sql stable security definer set search_path = '' as $$
  select ouverture from public.reglages where id = 1;
$$;

-- Le jeu est-il ouvert pour ce joueur ? Oui pour un administrateur, et pour tous après la date de sortie.
create function public.jeu_ouvert_pour(p_joueur uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.admins where joueur = p_joueur)
      or coalesce((select ouverture <= now() from public.reglages where id = 1), false);
$$;

create function public.jeu_ouvert() returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and public.jeu_ouvert_pour(auth.uid());
$$;

revoke all on function public.date_ouverture(), public.jeu_ouvert_pour(uuid), public.jeu_ouvert() from public;
grant execute on function public.date_ouverture() to anon, authenticated;
grant execute on function public.jeu_ouvert() to authenticated;
grant execute on function public.jeu_ouvert_pour(uuid) to service_role;

-- Pas de nouveau compte avant la sortie (un nouveau compte ne peut pas encore être administrateur).
create or replace function public.choisir_pseudo(p text) returns text
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  propre text := btrim(p);
begin
  if moi is null then raise exception 'non_connecte'; end if;
  if exists (select 1 from public.joueurs where id = moi) then raise exception 'pseudo_deja_choisi'; end if;
  if not coalesce((select ouverture <= now() from public.reglages where id = 1), false) then raise exception 'jeu_ferme'; end if;
  if propre is null or char_length(propre) not between 3 and 26 or propre ~ '[[:cntrl:]]' then
    raise exception 'pseudo_invalide';
  end if;
  if exists (select 1 from public.joueurs where lower(pseudo) = lower(propre)) then raise exception 'pseudo_pris'; end if;
  insert into public.joueurs (id, pseudo, session_active) values (moi, propre, public.session_courante());
  return propre;
exception when unique_violation then
  raise exception 'pseudo_pris';
end $$;
