-- La fonction rls_auto_enable() a été créée par Supabase (réglage « activer RLS automatiquement »).
-- Elle n'a pas à être appelée depuis l'appli : on la ferme aux joueurs et aux visiteurs. (Claude, IA)
revoke execute on function public.rls_auto_enable() from public, anon, authenticated;
