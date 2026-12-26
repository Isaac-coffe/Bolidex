-- Réinitialiser sur un appareil doit vider la collection sur tous les autres. (Claude, IA, 26/12/2026)
-- Le serveur note l'heure de la dernière réinitialisation ; un appareil qui ne l'a pas encore vue vide
-- sa collection avant de renvoyer ses cartes (sinon il remettrait les anciennes cartes sur le compte).
alter table public.joueurs add column reinit_le timestamptz;

drop function public.reinitialiser_collection();
create function public.reinitialiser_collection() returns timestamptz
language plpgsql security definer set search_path = '' as $$
declare
  t timestamptz := clock_timestamp();
begin
  if auth.uid() is null then raise exception 'non_connecte'; end if;
  delete from public.cartes_possedees where joueur = auth.uid();
  update public.joueurs set reinit_le = t where id = auth.uid();
  return t;
end $$;

revoke all on function public.reinitialiser_collection() from public, anon;
grant execute on function public.reinitialiser_collection() to authenticated;

-- Lire son profil et ses cartes par des fonctions (POST) plutôt que par des lectures (GET) :
-- dans Firefox sur PC, la lecture GET du profil restait « en attente » sans fin (vu chez Isaac le
-- 27/12/2026). Les fonctions s'appellent comme les autres, et ne lisent que les lignes du joueur.
create function public.mon_profil() returns table (pseudo text, reinit_le timestamptz)
language sql stable security invoker set search_path = '' as $$
  select j.pseudo, j.reinit_le from public.joueurs j where j.id = (select auth.uid());
$$;
create function public.mes_cartes() returns text[]
language sql stable security invoker set search_path = '' as $$
  select coalesce(array_agg(c.carte), '{}') from public.cartes_possedees c where c.joueur = (select auth.uid());
$$;
revoke all on function public.mon_profil(), public.mes_cartes() from public, anon;
grant execute on function public.mon_profil(), public.mes_cartes() to authenticated;
