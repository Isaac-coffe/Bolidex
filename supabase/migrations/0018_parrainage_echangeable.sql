-- Bolidex : les cartes gagnées par parrainage s'échangent comme les autres (décision d'Isaac, 29/12/2026).
-- Un parrain et son filleul peuvent par exemple échanger leurs deux légendaires. On revient à la règle d'avant
-- la migration 0017 ; les cartes gardent seulement leur origine « parrainage », pour information.
create or replace function public.verifier_proposition(moi uuid, ami uuid, p_donne text[], p_demande text[]) returns void
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.sont_amis(moi, ami) then raise exception 'pas_ami'; end if;
  perform public.verifier_liste(p_donne);
  perform public.verifier_liste(p_demande);
  if coalesce(array_length(p_donne, 1), 0) + coalesce(array_length(p_demande, 1), 0) = 0 then raise exception 'echange_vide'; end if;
  if public.contient_secrete(p_donne || p_demande) then raise exception 'carte_secrete'; end if;
  if not public.echange_possible(moi, ami, p_donne, p_demande) then raise exception 'carte_indisponible'; end if;
end $$;
revoke all on function public.verifier_proposition(uuid, uuid, text[], text[]) from public, anon, authenticated;
