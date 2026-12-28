-- Retour d'expérience (Isaac Coffe et Claude, 28/12/2026) : un joueur connecté peut écrire un message au
-- développeur (bouton « Donner mon avis » des Paramètres). Seul le compte administrateur peut les lire.
-- Règles choisies par Isaac : 5 000 caractères au plus, 10 messages par jour et par joueur, compte obligatoire,
-- un e-mail à l'administrateur à chaque message (envoyé par la fonction « avis »).

-- Les comptes administrateurs. On l'ajoute à la main (voir supabase/README.md) : aucune adresse ici.
create table public.admins (
  joueur uuid primary key references public.joueurs (id) on delete cascade
);
alter table public.admins enable row level security;
revoke all on table public.admins from anon, authenticated;

create function public.est_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select auth.uid() is not null and exists (select 1 from public.admins where joueur = auth.uid());
$$;

-- Les messages. Ils sont effacés avec le compte de leur auteur.
create table public.avis (
  id bigint generated always as identity primary key,
  cle uuid not null unique,                 -- envoyé par l'appli : renvoyer le même message ne le double pas
  joueur uuid not null references public.joueurs (id) on delete cascade,
  texte text not null check (char_length(texte) between 1 and 5000),
  appareil text not null default '' check (char_length(appareil) <= 200),
  version integer check (version between 0 and 1000000),
  envoye_le timestamptz not null default now(),
  lu boolean not null default false
);
create index avis_joueur_date on public.avis (joueur, envoye_le);
alter table public.avis enable row level security;
revoke all on table public.avis from anon, authenticated;

-- Écrire un message (appelé par la fonction « avis » avec le jeton du joueur).
-- Renvoie le numéro du message, et « nouveau » = faux si ce message était déjà arrivé (envoi répété).
create function public.envoyer_avis(cle uuid, texte text, appareil text, version integer)
returns table (id bigint, nouveau boolean)
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  t text := btrim(coalesce(texte, ''));
  deja bigint;
begin
  perform public.verifier_appareil();
  select a.id into deja from public.avis a where a.cle = envoyer_avis.cle and a.joueur = moi;
  if deja is not null then return query select deja, false; return; end if;
  if t = '' then raise exception 'avis_vide'; end if;
  if char_length(t) > 5000 then raise exception 'avis_trop_long'; end if;
  perform pg_advisory_xact_lock(hashtext('avis:' || moi::text));
  if (select count(*) from public.avis a where a.joueur = moi and a.envoye_le > now() - interval '1 day') >= 10 then
    raise exception 'trop_d_avis';
  end if;
  return query insert into public.avis (cle, joueur, texte, appareil, version)
    values (envoyer_avis.cle, moi, t, left(coalesce(envoyer_avis.appareil, ''), 200), envoyer_avis.version)
    returning avis.id, true;
end $$;

-- Pour l'e-mail : le message, son auteur et l'adresse du ou des administrateurs (seulement pour le serveur).
create function public.avis_pour_mail(p_id bigint)
returns table (pseudo text, texte text, appareil text, version integer, envoye_le timestamptz, destinataires text[])
language sql stable security definer set search_path = '' as $$
  select j.pseudo, a.texte, a.appareil, a.version, a.envoye_le,
    (select coalesce(array_agg(u.email), '{}') from public.admins ad join auth.users u on u.id = ad.joueur where u.email is not null)
  from public.avis a join public.joueurs j on j.id = a.joueur where a.id = p_id;
$$;

-- Pour l'administrateur : lire, marquer comme lu ou non, supprimer.
create function public.lire_avis()
returns table (id bigint, pseudo text, texte text, appareil text, version integer, envoye_le timestamptz, lu boolean)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.est_admin() then raise exception 'reserve_admin'; end if;
  return query select a.id, j.pseudo, a.texte, a.appareil, a.version, a.envoye_le, a.lu
    from public.avis a join public.joueurs j on j.id = a.joueur order by a.envoye_le desc limit 500;
end $$;

create function public.marquer_avis(p_id bigint, p_lu boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not public.est_admin() then raise exception 'reserve_admin'; end if;
  update public.avis set lu = p_lu where id = p_id;
end $$;

create function public.supprimer_avis(p_id bigint) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not public.est_admin() then raise exception 'reserve_admin'; end if;
  delete from public.avis where id = p_id;
end $$;

revoke all on function public.est_admin(), public.envoyer_avis(uuid, text, text, integer), public.avis_pour_mail(bigint),
  public.lire_avis(), public.marquer_avis(bigint, boolean), public.supprimer_avis(bigint) from public, anon;
grant execute on function public.est_admin(), public.envoyer_avis(uuid, text, text, integer),
  public.lire_avis(), public.marquer_avis(bigint, boolean), public.supprimer_avis(bigint) to authenticated;
revoke all on function public.avis_pour_mail(bigint) from authenticated;
grant execute on function public.avis_pour_mail(bigint) to service_role;
