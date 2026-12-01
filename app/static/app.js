// Amélioration progressive : le formulaire de recherche peut être filtré sans rechargement.
document.addEventListener('DOMContentLoaded', () => {
  const search = document.querySelector('.search-field input');
  const cards = [...document.querySelectorAll('.offer-card')];
  if (!search || !cards.length) return;
  let timer;
  search.addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(async () => {
      const params = new URLSearchParams({q: search.value});
      try {
        const response = await fetch(`/api/offres?${params.toString()}`, {headers: {'Accept':'application/json'}});
        if (!response.ok) return;
        const offers = await response.json();
        const visible = new Set(offers.map(o => String(o.id)));
        cards.forEach(card => {
          const link = card.querySelector('h3 a');
          const id = link?.getAttribute('href')?.split('/').pop();
          card.hidden = !visible.has(id);
        });
      } catch (_) { /* Le formulaire GET classique reste disponible sans JavaScript. */ }
    }, 220);
  });
});
