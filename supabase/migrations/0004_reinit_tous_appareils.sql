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
