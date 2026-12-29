// Verrou de la version admin (Isaac Coffe et Claude, 28/12/2026).
// Seul un compte noté administrateur sur le serveur ouvre la version admin (…/?admin) et la page Choix des photos.
// Une fois vérifié sur un appareil, l'accès y reste ouvert, même hors ligne ; il est revérifié à chaque ouverture
// avec internet, et se referme si le serveur dit non. Les données du jeu (cartes, photos) sont publiques de
// toute façon : ce qui est vraiment protégé, ce sont les messages des joueurs, que le serveur ne donne qu'au
// compte administrateur.
(() => {
  const ici = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname); // ordinateur de développement : pas de verrou
  // Le mode test (…/?test) est réservé aussi aux administrateurs depuis que le compte est obligatoire (30/12/2026).
  const q = new URLSearchParams(location.search);
  const admin = q.has('admin') || q.has('test') || /photos\.html$/.test(location.pathname);
  if (!admin || ici || typeof SERVEUR === 'undefined') return;
  const CLE = 'bolidex-admin-ok';
  const deja = () => { try { return !!localStorage.getItem(CLE); } catch (e) { return false; } };
  const ouvrir = () => { try { localStorage.setItem(CLE, '1'); } catch (e) {} document.documentElement.classList.remove('verrou-admin'); };
  const fermer = texte => {
    try { localStorage.removeItem(CLE); } catch (e) {}
    document.documentElement.classList.add('verrou-admin');
    let v = document.getElementById('verrou');
    if (!v) {
      v = document.createElement('div'); v.id = 'verrou';
      v.style.cssText = 'position:fixed;inset:0;z-index:100;display:flex;align-items:center;justify-content:center;padding:24px;background:#0c0d11;color:#eef0f4;font:16px/1.5 Inter,system-ui,sans-serif;text-align:center';
      document.body.appendChild(v);
    }
    v.innerHTML = '<div style="max-width:380px"><p style="font-size:40px;margin:0 0 8px" aria-hidden="true">🔒</p>'
      + '<h1 style="font-size:20px;margin:0 0 10px">Accès réservé</h1><p style="color:#a3abb9;margin:0 0 20px"></p>'
      + '<a href="./" style="display:inline-block;padding:10px 18px;border:1px solid #5a4a24;border-radius:10px;background:#211c10;color:#e8c66a;font-weight:700;text-decoration:none">Ouvrir le jeu</a></div>';
    v.querySelector('p+h1+p').textContent = texte;
  };
  const SANS = (q.has('test') ? 'Le mode test est réservé' : 'La version admin est réservée') + ' au compte administrateur. Connecte-toi au jeu avec ce compte, puis reviens ici.';
  if (!SERVEUR.connecte) { if (deja()) ouvrir(); else fermer(SANS); return; }
  SERVEUR.estAdmin().then(oui => oui ? ouvrir() : fermer(SANS)).catch(e => {
    if (deja()) ouvrir();
    else fermer(e.code === 'reseau' ? 'Il faut internet la première fois, pour vérifier que c\'est bien le compte administrateur.' : SANS);
  });
})();
