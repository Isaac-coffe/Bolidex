-- Bolidex, étape 1 : les comptes joueurs. (Isaac Coffe et Claude)
--
-- Deux listes : les joueurs (un pseudo par compte) et les cartes possédées.
-- Un joueur ne peut lire que son profil et ses cartes (les amis viendront à l'étape 3).
-- Personne ne peut écrire directement dans ces listes : tout passe par les fonctions
-- ci-dessous, qui vérifient ce qu'on leur demande. Aucune clé secrète dans ce fichier.

create table public.joueurs (
  id uuid primary key references auth.users (id) on delete cascade,
  pseudo text not null,
  cree_le timestamptz not null default now(),
  constraint pseudo_longueur check (char_length(pseudo) between 3 and 16),
  constraint pseudo_propre check (pseudo = btrim(pseudo) and pseudo !~ '[[:cntrl:]]')
);
-- Pseudo unique, sans tenir compte des majuscules (« Isaac » et « isaac » : un seul des deux).
create unique index joueurs_pseudo_unique on public.joueurs (lower(pseudo));

create table public.cartes_possedees (
  joueur uuid not null references public.joueurs (id) on delete cascade,
  carte text not null check (char_length(carte) between 1 and 80),
  obtenue_le timestamptz not null default now(),
  -- test : recopiée du téléphone pendant l'étape 1 (non vérifiée, effacée avant la sortie publique)
  -- paquet : tirée avec un dé du serveur (étape 2) ; echange : reçue d'un ami (étape 4)
  origine text not null default 'test' check (origine in ('test', 'paquet', 'echange')),
  primary key (joueur, carte)
);

alter table public.joueurs enable row level security;
alter table public.cartes_possedees enable row level security;

revoke all on table public.joueurs, public.cartes_possedees from anon, authenticated;
grant select on table public.joueurs, public.cartes_possedees to authenticated;

create policy "un joueur lit son profil" on public.joueurs
  for select to authenticated using (id = (select auth.uid()));
create policy "un joueur lit ses cartes" on public.cartes_possedees
  for select to authenticated using (joueur = (select auth.uid()));

-- Choisir son pseudo, une seule fois, à la première connexion.
create function public.choisir_pseudo(p text) returns text
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  propre text := btrim(p);
begin
  if moi is null then raise exception 'non_connecte'; end if;
  if exists (select 1 from public.joueurs where id = moi) then raise exception 'pseudo_deja_choisi'; end if;
  if propre is null or char_length(propre) not between 3 and 16 or propre ~ '[[:cntrl:]]' then
    raise exception 'pseudo_invalide';
  end if;
  if exists (select 1 from public.joueurs where lower(pseudo) = lower(propre)) then raise exception 'pseudo_pris'; end if;
  insert into public.joueurs (id, pseudo) values (moi, propre);
  return propre;
exception when unique_violation then
  raise exception 'pseudo_pris';
end $$;

-- Étape 1 seulement (tests d'Isaac) : recopie les cartes du téléphone, sans pouvoir les vérifier.
-- Ajoute seulement, n'enlève jamais. Renvoie le nombre de cartes ajoutées.
create function public.envoyer_collection_test(cartes text[]) returns integer
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  n integer;
begin
  if moi is null then raise exception 'non_connecte'; end if;
  if not exists (select 1 from public.joueurs where id = moi) then raise exception 'pas_de_pseudo'; end if;
  if coalesce(array_length(cartes, 1), 0) > 5000 then raise exception 'trop_de_cartes'; end if;
  insert into public.cartes_possedees (joueur, carte, origine)
    select moi, c, 'test' from unnest(cartes) as c
    where char_length(c) between 1 and 80
  on conflict do nothing;
  get diagnostics n = row_count;
  return n;
end $$;

-- Bouton « Réinitialiser » : vide la collection du joueur. Le compte, le pseudo restent.
create function public.reinitialiser_collection() returns void
language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'non_connecte'; end if;
  delete from public.cartes_possedees where joueur = auth.uid();
end $$;

-- Bouton « Supprimer mon compte » : efface le compte et, par cascade, le profil et les cartes.
-- L'adresse e-mail redevient libre.
create function public.supprimer_mon_compte() returns void
language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'non_connecte'; end if;
  delete from auth.users where id = auth.uid();
end $$;

revoke all on function public.choisir_pseudo(text), public.envoyer_collection_test(text[]),
  public.reinitialiser_collection(), public.supprimer_mon_compte() from public, anon;
grant execute on function public.choisir_pseudo(text), public.envoyer_collection_test(text[]),
  public.reinitialiser_collection(), public.supprimer_mon_compte() to authenticated;
