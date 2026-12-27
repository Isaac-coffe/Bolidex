-- Bolidex, étape 3 : les amis. (Isaac Coffe et Claude, 27/12/2026)
--
-- On cherche un joueur par son pseudo, on lui envoie une demande d'ami ; il l'accepte ou la refuse.
-- 20 amis au plus (décision d'Isaac). Entre amis, on voit la collection de l'autre.
-- Tout passe par les fonctions ci-dessous, qui vérifient chaque demande ; personne ne lit la liste directement.

create table public.amities (
  de uuid not null references public.joueurs (id) on delete cascade,   -- celui qui a demandé
  a uuid not null references public.joueurs (id) on delete cascade,    -- celui qui a reçu la demande
  statut text not null default 'demande' check (statut in ('demande', 'ami')),
  cree_le timestamptz not null default now(),
  accepte_le timestamptz,
  primary key (de, a),
  check (de <> a)
);
-- Une seule amitié par paire, quel que soit le sens de la demande.
create unique index amities_paire on public.amities (least(de, a), greatest(de, a));
create index amities_a on public.amities (a);
alter table public.amities enable row level security;
revoke all on table public.amities from anon, authenticated;

create function public.sont_amis(x uuid, y uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.amities where statut = 'ami' and ((de = x and a = y) or (de = y and a = x)));
$$;

create function public.nb_amis(x uuid) returns integer
language sql stable security definer set search_path = '' as $$
  select count(*)::integer from public.amities where statut = 'ami' and (de = x or a = x);
$$;

-- Chercher des joueurs dont le pseudo contient le texte tapé (au moins 2 caractères, 20 résultats au plus).
create function public.chercher_joueurs(texte text) returns table (id uuid, pseudo text, lien text)
language plpgsql stable security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  t text := lower(btrim(texte));
begin
  perform public.verifier_appareil();
  if char_length(t) < 2 then return; end if;
  return query
    select j.id, j.pseudo,
      coalesce((select case when m.statut = 'ami' then 'ami' when m.de = moi then 'envoyee' else 'recue' end
                from public.amities m where (m.de = moi and m.a = j.id) or (m.de = j.id and m.a = moi)), '')
    from public.joueurs j
    where j.id <> moi and strpos(lower(j.pseudo), t) > 0
    order by (lower(j.pseudo) = t) desc, (strpos(lower(j.pseudo), t) = 1) desc, char_length(j.pseudo), lower(j.pseudo)
    limit 20;
end $$;

-- Envoyer une demande d'ami. Si l'autre m'avait déjà demandé, on devient amis tout de suite.
create function public.demander_ami(joueur uuid) returns text
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  m public.amities;
begin
  perform public.verifier_appareil();
  if joueur is null or joueur = moi or not exists (select 1 from public.joueurs where id = joueur) then
    raise exception 'joueur_inconnu';
  end if;
  select * into m from public.amities where (de = moi and a = joueur) or (de = joueur and a = moi);
  if found then
    if m.statut = 'ami' then return 'ami'; end if;
    if m.de = moi then return 'envoyee'; end if;
    -- Il m'avait déjà demandé : j'accepte.
    if public.nb_amis(moi) >= 20 then raise exception 'trop_amis_moi'; end if;
    if public.nb_amis(joueur) >= 20 then raise exception 'trop_amis_lui'; end if;
    update public.amities set statut = 'ami', accepte_le = now() where de = joueur and a = moi;
    return 'ami';
  end if;
  if public.nb_amis(moi) >= 20 then raise exception 'trop_amis_moi'; end if;
  if (select count(*) from public.amities where de = moi and statut = 'demande') >= 20 then raise exception 'trop_demandes'; end if;
  insert into public.amities (de, a) values (moi, joueur);
  return 'envoyee';
end $$;

-- Accepter ou refuser une demande reçue.
create function public.repondre_ami(joueur uuid, accepter boolean) returns text
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
begin
  perform public.verifier_appareil();
  if not exists (select 1 from public.amities where de = joueur and a = moi and statut = 'demande') then
    raise exception 'demande_introuvable';
  end if;
  if not accepter then
    delete from public.amities where de = joueur and a = moi;
    return 'refusee';
  end if;
  if public.nb_amis(moi) >= 20 then raise exception 'trop_amis_moi'; end if;
  if public.nb_amis(joueur) >= 20 then raise exception 'trop_amis_lui'; end if;
  update public.amities set statut = 'ami', accepte_le = now() where de = joueur and a = moi;
  return 'ami';
end $$;

-- Retirer un ami, ou annuler une demande envoyée.
create function public.retirer_ami(joueur uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
begin
  perform public.verifier_appareil();
  delete from public.amities where (de = moi and a = joueur) or (de = joueur and a = moi);
end $$;

-- Mes amis et mes demandes : pseudo, état (ami, demande reçue, demande envoyée), nombre de cartes des amis.
create function public.mes_amis() returns table (id uuid, pseudo text, lien text, cartes integer)
language plpgsql stable security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
begin
  perform public.verifier_appareil();
  return query
    select j.id, j.pseudo,
      case when m.statut = 'ami' then 'ami' when m.de = moi then 'envoyee' else 'recue' end,
      case when m.statut = 'ami' then (select count(*)::integer from public.cartes_possedees c where c.joueur = j.id) end
    from public.amities m
    join public.joueurs j on j.id = case when m.de = moi then m.a else m.de end
    where m.de = moi or m.a = moi
    order by lower(j.pseudo);
end $$;

-- La collection d'un ami (seulement entre amis).
create function public.collection_ami(joueur uuid) returns text[]
language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.verifier_appareil();
  if not public.sont_amis(auth.uid(), joueur) then raise exception 'pas_ami'; end if;
  return (select coalesce(array_agg(c.carte), '{}') from public.cartes_possedees c where c.joueur = collection_ami.joueur);
end $$;

revoke all on function public.sont_amis(uuid, uuid), public.nb_amis(uuid) from public, anon, authenticated;
revoke all on function public.chercher_joueurs(text), public.demander_ami(uuid), public.repondre_ami(uuid, boolean),
  public.retirer_ami(uuid), public.mes_amis(), public.collection_ami(uuid) from public, anon;
grant execute on function public.chercher_joueurs(text), public.demander_ami(uuid), public.repondre_ami(uuid, boolean),
  public.retirer_ami(uuid), public.mes_amis(), public.collection_ami(uuid) to authenticated;
