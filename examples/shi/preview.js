/* Render the original SHIUI markup and Astro islands, isolated to one card. */
(async () => {
 const key = new URLSearchParams(location.search).get('id');
 if (!/^(?:element|block)-[0-9]{3}$/.test(key || '')) return;
 const target = document.querySelector('#preview');
 try {
  const response = await fetch('./cards.json');
  if (!response.ok) throw new Error('cards unavailable');
  const cards = await response.json();
  if (!cards[key]) throw new Error('card unavailable');
  target.innerHTML = cards[key];
  target.addEventListener('submit', event => event.preventDefault(), true);
  target.addEventListener('click', event => { const link = event.target.closest('a'); if (link) event.preventDefault(); }, true);
 } catch (_) { target.textContent = '원본 화면을 불러오지 못했습니다.'; }
})();
