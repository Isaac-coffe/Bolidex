-- Limite d'amis portée de 20 à 200 (Isaac : on collectionne des cartes, pas des amis ; le compteur « / 20 »
-- disparaît de l'appli). Une limite reste, très haute, pour protéger le serveur. Les demandes en attente
-- envoyées restent limitées à 20. Signé Isaac Coffe et Claude (IA).

create or replace function public.demander_ami(joueur uuid) returns text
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
    if public.nb_amis(moi) >= 200 then raise exception 'trop_amis_moi'; end if;
    if public.nb_amis(joueur) >= 200 then raise exception 'trop_amis_lui'; end if;
    update public.amities set statut = 'ami', accepte_le = now() where de = joueur and a = moi;
    return 'ami';
  end if;
  if public.nb_amis(moi) >= 200 then raise exception 'trop_amis_moi'; end if;
  if (select count(*) from public.amities where de = moi and statut = 'demande') >= 20 then raise exception 'trop_demandes'; end if;
  insert into public.amities (de, a) values (moi, joueur);
  return 'envoyee';
end $$;

-- Accepter ou refuser une demande reçue.
create or replace function public.repondre_ami(joueur uuid, accepter boolean) returns text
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
  if public.nb_amis(moi) >= 200 then raise exception 'trop_amis_moi'; end if;
  if public.nb_amis(joueur) >= 200 then raise exception 'trop_amis_lui'; end if;
  update public.amities set statut = 'ami', accepte_le = now() where de = joueur and a = moi;
  return 'ami';
end $$;

