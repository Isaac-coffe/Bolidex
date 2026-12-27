-- Recherche d'amis insensible aux accents (« helene » trouve « Hélène »), en plus des majuscules.
-- Demande d'Isaac, 27/12/2026. (Claude, IA)
create extension if not exists unaccent with schema extensions;

create or replace function public.chercher_joueurs(texte text) returns table (id uuid, pseudo text, lien text)
language plpgsql stable security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  t text := lower(extensions.unaccent(btrim(texte)));
begin
  perform public.verifier_appareil();
  if char_length(t) < 2 then return; end if;
  return query
    select j.id, j.pseudo,
      coalesce((select case when m.statut = 'ami' then 'ami' when m.de = moi then 'envoyee' else 'recue' end
                from public.amities m where (m.de = moi and m.a = j.id) or (m.de = j.id and m.a = moi)), '')
    from public.joueurs j
    where j.id <> moi and strpos(lower(extensions.unaccent(j.pseudo)), t) > 0
    order by (lower(extensions.unaccent(j.pseudo)) = t) desc, (strpos(lower(extensions.unaccent(j.pseudo)), t) = 1) desc,
      char_length(j.pseudo), lower(j.pseudo)
    limit 20;
end $$;
