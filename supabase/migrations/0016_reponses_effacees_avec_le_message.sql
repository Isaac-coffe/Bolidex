-- Décision d'Isaac (28/12/2026) : quand l'administrateur supprime un message, ses réponses à ce message sont
-- effacées aussi. Le joueur ne les voit plus, et son bouton « Messages du développeur » disparaît s'il n'en a
-- plus d'autre. Les réponses déjà détachées de leur message (supprimé avant ce changement) sont effacées.
delete from public.reponses where avis_id is null;
alter table public.reponses drop constraint reponses_avis_id_fkey;
alter table public.reponses alter column avis_id set not null;
alter table public.reponses add constraint reponses_avis_id_fkey foreign key (avis_id) references public.avis (id) on delete cascade;
