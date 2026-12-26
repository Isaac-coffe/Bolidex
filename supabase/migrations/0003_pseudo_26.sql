-- Pseudos plus longs : 3 à 26 caractères au lieu de 16 (demande d'Isaac, 26/12/2026). (Claude, IA)
alter table public.joueurs drop constraint pseudo_longueur;
alter table public.joueurs add constraint pseudo_longueur check (char_length(pseudo) between 3 and 26);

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
  insert into public.joueurs (id, pseudo) values (moi, propre);
  return propre;
exception when unique_violation then
  raise exception 'pseudo_pris';
end $$;
