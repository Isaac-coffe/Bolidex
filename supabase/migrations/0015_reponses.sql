-- Réponses du développeur aux messages « Donner mon avis » (Isaac Coffe et Claude, 28/12/2026).
-- L'administrateur peut répondre à un message ; le joueur la trouve à sa prochaine ouverture du jeu (fenêtre
-- « Message du développeur », et un bouton qui n'apparaît dans les Paramètres que s'il a reçu une réponse).
-- Le texte du message d'origine est recopié avec la réponse. (Depuis la migration 0016, supprimer le message
-- efface aussi ses réponses.)
-- Effacées avec le compte du joueur.
create table public.reponses (
  id bigint generated always as identity primary key,
  joueur uuid not null references public.joueurs (id) on delete cascade,
  avis_id bigint references public.avis (id) on delete set null,
  avis_texte text not null default '',
  avis_le timestamptz,
  texte text not null check (char_length(texte) between 1 and 5000),
  envoye_le timestamptz not null default now(),
  lu_le timestamptz
);
create index reponses_joueur on public.reponses (joueur, envoye_le);
create index reponses_avis on public.reponses (avis_id);
alter table public.reponses enable row level security;
revoke all on table public.reponses from anon, authenticated;

-- Répondre (administrateur seulement).
create function public.repondre_avis(p_avis bigint, p_texte text) returns bigint
language plpgsql security definer set search_path = '' as $$
declare
  t text := btrim(coalesce(p_texte, ''));
  a record;
  n bigint;
begin
  if not public.est_admin() then raise exception 'reserve_admin'; end if;
  if t = '' then raise exception 'avis_vide'; end if;
  if char_length(t) > 5000 then raise exception 'avis_trop_long'; end if;
  select av.joueur, av.texte, av.envoye_le into a from public.avis av where av.id = p_avis;
  if not found then raise exception 'avis_introuvable'; end if;
  insert into public.reponses (joueur, avis_id, avis_texte, avis_le, texte)
    values (a.joueur, p_avis, a.texte, a.envoye_le, t) returning id into n;
  return n;
end $$;

-- La liste de l'administrateur donne aussi les réponses déjà envoyées (et si le joueur les a lues).
drop function public.lire_avis();
create function public.lire_avis()
returns table (id bigint, pseudo text, texte text, appareil text, version integer, envoye_le timestamptz, lu boolean, reponses jsonb)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.est_admin() then raise exception 'reserve_admin'; end if;
  return query select a.id, j.pseudo, a.texte, a.appareil, a.version, a.envoye_le, a.lu,
    coalesce((select jsonb_agg(jsonb_build_object('texte', r.texte, 'envoye_le', r.envoye_le, 'lu', r.lu_le is not null) order by r.envoye_le)
      from public.reponses r where r.avis_id = a.id), '[]'::jsonb)
    from public.avis a join public.joueurs j on j.id = a.joueur order by a.envoye_le desc limit 500;
end $$;

-- Pour le joueur : ses réponses, et les marquer comme lues.
create function public.mes_reponses()
returns table (id bigint, texte text, envoye_le timestamptz, avis_texte text, avis_le timestamptz, lu boolean)
language sql stable security definer set search_path = '' as $$
  select r.id, r.texte, r.envoye_le, r.avis_texte, r.avis_le, r.lu_le is not null
  from public.reponses r where r.joueur = auth.uid() order by r.envoye_le desc limit 200;
$$;

create function public.vu_reponses(ids bigint[]) returns void
language sql security definer set search_path = '' as $$
  update public.reponses set lu_le = now() where joueur = auth.uid() and id = any(ids) and lu_le is null;
$$;

revoke all on function public.repondre_avis(bigint, text), public.lire_avis(), public.mes_reponses(), public.vu_reponses(bigint[]) from public, anon;
grant execute on function public.repondre_avis(bigint, text), public.lire_avis(), public.mes_reponses(), public.vu_reponses(bigint[]) to authenticated;
