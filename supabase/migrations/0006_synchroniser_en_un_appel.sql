-- Synchronisation en un seul aller-retour au lieu de trois (profil, envoi, lecture des cartes) :
-- beaucoup plus rapide avec une connexion faible (demande d'Isaac, 27/12/2026). (Claude, IA)
-- Le téléphone n'envoie que les cartes que le serveur n'a pas encore ; le serveur renvoie le profil et
-- toute la collection du compte.
create function public.synchroniser(nouvelles text[]) returns json
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
begin
  if moi is null then raise exception 'non_connecte'; end if;
  if not exists (select 1 from public.joueurs where id = moi) then raise exception 'pas_de_pseudo'; end if;
  perform public.verifier_appareil();
  if coalesce(array_length(nouvelles, 1), 0) > 5000 then raise exception 'trop_de_cartes'; end if;
  insert into public.cartes_possedees (joueur, carte, origine)
    select moi, c, 'test' from unnest(coalesce(nouvelles, '{}')) as c
    where char_length(c) between 1 and 80
  on conflict do nothing;
  return (select json_build_object(
    'pseudo', j.pseudo,
    'reinit_le', j.reinit_le,
    'cartes', (select coalesce(json_agg(c.carte), '[]'::json) from public.cartes_possedees c where c.joueur = moi))
    from public.joueurs j where j.id = moi);
end $$;

revoke all on function public.synchroniser(text[]) from public, anon;
grant execute on function public.synchroniser(text[]) to authenticated;
