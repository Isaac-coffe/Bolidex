-- La fonction « des » lit les versions du catalogue directement : il faut le lui permettre, à elle seule.
-- (Les nouvelles listes ne sont ouvertes à personne par défaut, réglage choisi à la création du projet.) (Claude, IA)
grant select on table public.catalogues to service_role;
