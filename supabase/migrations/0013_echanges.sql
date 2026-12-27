-- Bolidex, étape 4 : les échanges de cartes entre amis. (Isaac Coffe et Claude, 27/12/2026)
--
-- Règles (décisions d'Isaac, plan « Amis et échanges ») :
--   * une proposition = ce que je donne + ce que je demande ; 15 cartes au plus de chaque côté ;
--   * je ne donne que des cartes que j'ai et que mon ami n'a pas, je ne demande que des cartes qu'il a et
--     que je n'ai pas : aucun doublon possible ; les cartes secrètes ne s'échangent pas ;
--   * donner sans rien demander, ou demander sans rien donner, est permis ;
--   * celui qui reçoit accepte, refuse ou modifie (la proposition repart alors dans l'autre sens) ;
--     celui qui a envoyé la dernière version peut l'annuler ; sans réponse, elle expire après 7 jours ;
--   * à l'acceptation, le serveur revérifie tout et déplace toutes les cartes d'un seul coup, ou rien ;
--     les autres propositions devenues impossibles sont annulées.
--
-- Hors ligne : le téléphone tire ses paquets avec la collection qu'il connaît, plus les cartes qu'il attend
-- d'un échange en cours (elles ne peuvent pas sortir d'un paquet : pas de doublon si l'ami accepte pendant
-- que je suis hors ligne). Le serveur garde exactement cette même liste dans joueurs.vue, et la fonction
-- « des » refait les tirages avec elle. Elle est recalculée à chaque passage de la fonction « des ».

alter table public.joueurs add column vue text[] not null default '{}';
update public.joueurs j set vue = coalesce((select array_agg(c.carte) from public.cartes_possedees c where c.joueur = j.id), '{}');

create table public.echanges (
  id bigint generated always as identity primary key,
  cle uuid not null unique,                -- donnée par l'appli : une proposition renvoyée deux fois n'est créée qu'une fois
  de uuid not null references public.joueurs (id) on delete cascade, -- a envoyé la dernière version
  a uuid not null references public.joueurs (id) on delete cascade,  -- doit répondre
  donne text[] not null default '{}',      -- cartes qui vont de « de » à « a »
  demande text[] not null default '{}',    -- cartes qui vont de « a » à « de »
  version integer not null default 1,
  statut text not null default 'attente'
    check (statut in ('attente', 'acceptee', 'refusee', 'annulee', 'expiree', 'impossible')),
  motif text,
  cree_le timestamptz not null default now(),
  maj_le timestamptz not null default now(),
  vu_de boolean not null default true,     -- le dernier état a-t-il été vu par chacun ?
  vu_a boolean not null default false,
  check (de <> a)
);
create index echanges_de on public.echanges (de);
create index echanges_a on public.echanges (a);
alter table public.echanges enable row level security; -- aucune règle : on passe par les fonctions ci-dessous
revoke all on table public.echanges from anon, authenticated;

-- ----- Outils internes (personne ne peut les appeler directement) -----

create function public.cartes_de(j uuid) returns text[]
language sql stable security definer set search_path = '' as $$
  select coalesce(array_agg(c.carte), '{}') from public.cartes_possedees c where c.joueur = j;
$$;

-- Les propositions sans réponse depuis 7 jours expirent.
create function public.expirer_echanges() returns void
language sql security definer set search_path = '' as $$
  update public.echanges set statut = 'expiree', motif = 'delai', vu_de = false, vu_a = false
  where statut = 'attente' and maj_le < now() - interval '7 days';
$$;

-- Les cartes qu'un joueur attend d'un échange en cours : elles ne doivent pas sortir de ses paquets.
create function public.exclues(j uuid) returns text[]
language sql stable security definer set search_path = '' as $$
  select coalesce(array_agg(distinct x), '{}') from (
    select unnest(e.demande) x from public.echanges e where e.de = j and e.statut = 'attente'
    union all
    select unnest(e.donne) from public.echanges e where e.a = j and e.statut = 'attente'
  ) t;
$$;

-- Ajoute des cartes à la liste que le téléphone utilise pour tirer ses paquets (le téléphone fait pareil).
create function public.ajouter_vue(j uuid, c text[]) returns void
language sql security definer set search_path = '' as $$
  update public.joueurs set vue = array(select distinct x from unnest(vue || c) x) where id = j;
$$;

-- Les cartes secrètes ne s'échangent pas (d'après la dernière version connue du catalogue).
create function public.contient_secrete(c text[]) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (
    select 1 from (select cartes from public.catalogues order by vu_le desc limit 1) k,
      jsonb_array_elements(k.cartes) e
    where e ->> 'rar' = 'secret' and e ->> 'id' = any (c));
$$;

-- Une liste de cartes propre : pas de vide, pas de répétition, 15 au plus.
create function public.verifier_liste(c text[]) returns void
language plpgsql immutable set search_path = '' as $$
begin
  if c is null then raise exception 'echange_invalide'; end if;
  if coalesce(array_length(c, 1), 0) > 15 then raise exception 'trop_de_cartes'; end if;
  if exists (select 1 from unnest(c) x where x is null or char_length(x) not between 1 and 80) then raise exception 'echange_invalide'; end if;
  if (select count(distinct x) from unnest(c) x) <> coalesce(array_length(c, 1), 0) then raise exception 'echange_invalide'; end if;
end $$;

-- Les cartes sont-elles toujours là où il faut ? (« de » donne « donne », « a » donne « demande »)
create function public.echange_possible(p_de uuid, p_a uuid, p_donne text[], p_demande text[]) returns boolean
language sql stable security definer set search_path = '' as $$
  select (select count(*) from public.cartes_possedees where joueur = p_de and carte = any (p_donne)) = coalesce(array_length(p_donne, 1), 0)
     and (select count(*) from public.cartes_possedees where joueur = p_a and carte = any (p_demande)) = coalesce(array_length(p_demande, 1), 0)
     and not exists (select 1 from public.cartes_possedees where joueur = p_a and carte = any (p_donne))
     and not exists (select 1 from public.cartes_possedees where joueur = p_de and carte = any (p_demande));
$$;

-- Toutes les règles d'une nouvelle version, vue par celui qui l'envoie (moi donne p_donne, demande p_demande).
create function public.verifier_proposition(moi uuid, ami uuid, p_donne text[], p_demande text[]) returns void
language plpgsql stable security definer set search_path = '' as $$
begin
  if not public.sont_amis(moi, ami) then raise exception 'pas_ami'; end if;
  perform public.verifier_liste(p_donne);
  perform public.verifier_liste(p_demande);
  if coalesce(array_length(p_donne, 1), 0) + coalesce(array_length(p_demande, 1), 0) = 0 then raise exception 'echange_vide'; end if;
  if public.contient_secrete(p_donne || p_demande) then raise exception 'carte_secrete'; end if;
  if not public.echange_possible(moi, ami, p_donne, p_demande) then raise exception 'carte_indisponible'; end if;
end $$;

-- ----- Ce que l'appli appelle -----

-- Proposer un échange à un ami. Renvoie le numéro de la proposition.
create function public.proposer_echange(cle uuid, ami uuid, donne text[], demande text[]) returns bigint
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  n bigint;
begin
  perform public.verifier_appareil();
  select e.id into n from public.echanges e where e.cle = proposer_echange.cle and e.de = moi;
  if found then return n; end if; -- déjà reçue (réponse perdue puis renvoyée)
  perform public.verifier_proposition(moi, ami, donne, demande);
  if (select count(*) from public.echanges e where e.de = moi and e.statut = 'attente') >= 30 then raise exception 'trop_echanges'; end if;
  insert into public.echanges (cle, de, a, donne, demande) values (proposer_echange.cle, moi, ami, donne, demande) returning id into n;
  perform public.ajouter_vue(moi, demande);
  return n;
end $$;

-- Modifier une proposition reçue : elle repart vers l'ami. p_donne = ce que je donne maintenant.
create function public.modifier_echange(echange bigint, version integer, donne text[], demande text[]) returns void
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  e public.echanges;
begin
  perform public.verifier_appareil();
  perform public.expirer_echanges();
  select * into e from public.echanges x where x.id = echange for update;
  if not found then raise exception 'echange_introuvable'; end if;
  -- Déjà fait (réponse perdue puis renvoyée) : rien à refaire.
  if e.statut = 'attente' and e.de = moi and e.version = modifier_echange.version + 1
     and e.donne = modifier_echange.donne and e.demande = modifier_echange.demande then return; end if;
  if e.statut <> 'attente' or e.a <> moi or e.version <> modifier_echange.version then raise exception 'echange_introuvable'; end if;
  perform public.verifier_proposition(moi, e.de, donne, demande);
  update public.echanges x set de = moi, a = e.de, donne = modifier_echange.donne, demande = modifier_echange.demande,
    version = e.version + 1, maj_le = now(), vu_de = true, vu_a = false
  where x.id = echange;
  perform public.ajouter_vue(moi, demande);
end $$;

-- Accepter ou refuser une proposition reçue. Renvoie l'état final : acceptee, refusee ou impossible.
create function public.repondre_echange(echange bigint, version integer, accepter boolean) returns text
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
  e public.echanges;
  x public.echanges;
begin
  perform public.verifier_appareil();
  perform public.expirer_echanges();
  -- Les deux joueurs sont verrouillés (toujours dans le même ordre) : aucun autre échange ne bouge leurs cartes en même temps.
  perform 1 from public.joueurs j where j.id in (select y.de from public.echanges y where y.id = echange union select y.a from public.echanges y where y.id = echange)
    order by j.id for update;
  select * into e from public.echanges y where y.id = echange for update;
  if not found or e.a <> moi then raise exception 'echange_introuvable'; end if;
  if e.statut in ('acceptee', 'refusee') and e.version = repondre_echange.version then return e.statut; end if; -- déjà répondu
  if e.statut <> 'attente' or e.version <> repondre_echange.version then raise exception 'echange_introuvable'; end if;
  if not accepter then
    update public.echanges y set statut = 'refusee', maj_le = now(), vu_a = true, vu_de = false where y.id = echange;
    return 'refusee';
  end if;
  -- Dernière vérification : amis, et cartes toujours au bon endroit.
  if not public.sont_amis(e.de, e.a) or not public.echange_possible(e.de, e.a, e.donne, e.demande) then
    update public.echanges y set statut = 'impossible', motif = 'cartes', maj_le = now(), vu_a = true, vu_de = false where y.id = echange;
    return 'impossible';
  end if;
  delete from public.cartes_possedees c where c.joueur = e.de and c.carte = any (e.donne);
  delete from public.cartes_possedees c where c.joueur = e.a and c.carte = any (e.demande);
  insert into public.cartes_possedees (joueur, carte, origine) select e.a, unnest(e.donne), 'echange';
  insert into public.cartes_possedees (joueur, carte, origine) select e.de, unnest(e.demande), 'echange';
  update public.echanges y set statut = 'acceptee', maj_le = now(), vu_a = true, vu_de = false where y.id = echange;
  -- Mon téléphone fait la même chose de son côté : il retire ce que je donne et ajoute ce que je reçois.
  update public.joueurs j set vue = array(select distinct v from unnest(j.vue || e.donne) v where not v = any (e.demande)) where j.id = moi;
  -- Les autres propositions de ces deux joueurs devenues impossibles sont annulées.
  for x in select * from public.echanges y
    where y.statut = 'attente' and y.id <> echange and (y.de in (e.de, e.a) or y.a in (e.de, e.a)) for update loop
    if not public.echange_possible(x.de, x.a, x.donne, x.demande) then
      update public.echanges y set statut = 'impossible', motif = 'cartes', maj_le = now(), vu_a = false, vu_de = false where y.id = x.id;
    end if;
  end loop;
  return 'acceptee';
end $$;

-- Annuler une proposition que j'ai envoyée (tant qu'elle n'est pas acceptée).
create function public.annuler_echange(echange bigint) returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform public.verifier_appareil();
  update public.echanges y set statut = 'annulee', motif = 'annulee', maj_le = now(), vu_de = true, vu_a = false
  where y.id = echange and y.de = auth.uid() and y.statut = 'attente';
end $$;

-- Mes échanges : en cours, et terminés depuis moins de 14 jours. Vus de mon côté (je donne / je reçois).
create function public.mes_echanges() returns table (id bigint, ami uuid, pseudo text, je_donne text[], je_recois text[],
  a_moi boolean, statut text, motif text, version integer, maj_le timestamptz, expire_le timestamptz, vu boolean)
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
begin
  perform public.verifier_appareil();
  perform public.expirer_echanges();
  return query
    select e.id, j.id, j.pseudo,
      case when e.de = moi then e.donne else e.demande end,
      case when e.de = moi then e.demande else e.donne end,
      e.a = moi and e.statut = 'attente', e.statut, e.motif, e.version, e.maj_le, e.maj_le + interval '7 days',
      case when e.de = moi then e.vu_de else e.vu_a end
    from public.echanges e
    join public.joueurs j on j.id = case when e.de = moi then e.a else e.de end
    where (e.de = moi or e.a = moi) and (e.statut = 'attente' or e.maj_le > now() - interval '14 days')
    order by e.maj_le desc
    limit 100;
end $$;

-- Marquer des échanges comme vus (pour la pastille de l'onglet Amis).
create function public.vu_echanges(ids bigint[]) returns void
language sql security definer set search_path = '' as $$
  update public.echanges set vu_de = true where id = any (ids) and de = auth.uid();
  update public.echanges set vu_a = true where id = any (ids) and a = auth.uid();
$$;

-- ----- Pour la fonction « des » (serveur seulement) -----

-- Après la vérification des paquets : la collection qui fait foi, les cartes attendues d'un échange, et la
-- liste que le téléphone utilisera pour ses prochains tirages (les deux réunies).
create function public.vue_apres_des(p_joueur uuid) returns json
language plpgsql security definer set search_path = '' as $$
declare
  c text[];
  x text[];
begin
  perform public.expirer_echanges();
  c := public.cartes_de(p_joueur);
  x := array(select v from unnest(public.exclues(p_joueur)) v where not v = any (c));
  update public.joueurs set vue = c || x where id = p_joueur;
  return json_build_object('cartes', c, 'exclues', x);
end $$;

-- La fonction « des » refait les tirages avec la liste du téléphone (joueurs.vue).
create or replace function public.etat_des(p_joueur uuid) returns json
language sql stable security definer set search_path = '' as $$
  select json_build_object(
    'pseudo', j.pseudo, 'session_active', j.session_active,
    'paquets_n', j.paquets_n, 'paquets_prochain', j.paquets_prochain, 'paquets_maj', j.paquets_maj,
    'jour_choix', j.jour_choix,
    'cartes', (select coalesce(json_agg(c.carte), '[]'::json) from public.cartes_possedees c where c.joueur = j.id),
    'vue', to_json(j.vue),
    'des', (select coalesce(json_agg(json_build_object('numero', d.numero, 'valeur', d.valeur, 'session', d.session) order by d.numero), '[]'::json)
            from public.des d where d.joueur = j.id and d.statut is null),
    'dernier', (select coalesce(max(d.numero), 0) from public.des d where d.joueur = j.id))
  from public.joueurs j where j.id = p_joueur;
$$;

-- ----- Réinitialiser et retirer un ami annulent les échanges en cours -----

create or replace function public.reinitialiser_collection() returns timestamptz
language plpgsql security definer set search_path = '' as $$
declare
  t timestamptz := clock_timestamp();
begin
  perform public.verifier_appareil();
  update public.echanges set statut = 'annulee', motif = 'reinit', maj_le = now(), vu_de = de = auth.uid(), vu_a = a = auth.uid()
    where statut = 'attente' and (de = auth.uid() or a = auth.uid());
  delete from public.cartes_possedees where joueur = auth.uid();
  update public.joueurs set reinit_le = t, paquets_n = 3, paquets_prochain = null, paquets_maj = t, jour_choix = null, vue = '{}'
    where id = auth.uid();
  return t;
end $$;

create or replace function public.retirer_ami(joueur uuid) returns void
language plpgsql security definer set search_path = '' as $$
declare
  moi uuid := auth.uid();
begin
  perform public.verifier_appareil();
  delete from public.amities where (de = moi and a = joueur) or (de = joueur and a = moi);
  update public.echanges set statut = 'annulee', motif = 'ami_retire', maj_le = now(), vu_de = de = moi, vu_a = a = moi
    where statut = 'attente' and ((de = moi and a = joueur) or (de = joueur and a = moi));
end $$;

revoke all on function public.cartes_de(uuid), public.expirer_echanges(), public.exclues(uuid), public.ajouter_vue(uuid, text[]),
  public.contient_secrete(text[]), public.verifier_liste(text[]), public.echange_possible(uuid, uuid, text[], text[]),
  public.verifier_proposition(uuid, uuid, text[], text[]), public.vue_apres_des(uuid) from public, anon, authenticated;
grant execute on function public.vue_apres_des(uuid) to service_role;
revoke all on function public.proposer_echange(uuid, uuid, text[], text[]), public.modifier_echange(bigint, integer, text[], text[]),
  public.repondre_echange(bigint, integer, boolean), public.annuler_echange(bigint), public.mes_echanges(),
  public.vu_echanges(bigint[]) from public, anon;
grant execute on function public.proposer_echange(uuid, uuid, text[], text[]), public.modifier_echange(bigint, integer, text[], text[]),
  public.repondre_echange(bigint, integer, boolean), public.annuler_echange(bigint), public.mes_echanges(),
  public.vu_echanges(bigint[]) to authenticated;
