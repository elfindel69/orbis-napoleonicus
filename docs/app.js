{
  // Timeline filter
  const q = document.getElementById('q');
  if (q) {
    const ents = [...document.querySelectorAll('.ent')];
    const blocks = [...document.querySelectorAll('.era-block')];
    const count = document.getElementById('count');
    const run = () => {
      const v = q.value.trim().toLowerCase();
      let n = 0;
      for (const e of ents) {
        const hit = !v || e.textContent.toLowerCase().includes(v);
        e.hidden = !hit;
        if (hit) n++;
      }
      for (const b of blocks) b.hidden = !b.querySelector('.ent:not([hidden])');
      count.textContent = v ? n + (n === 1 ? ' entry' : ' entries') : '';
    };
    q.addEventListener('input', run);
  }
  // Map legend filter
  const lq = document.getElementById('lq');
  if (lq) {
    const lis = [...document.querySelectorAll('.legend li')];
    lq.addEventListener('input', () => {
      const v = lq.value.trim().toLowerCase();
      for (const li of lis) li.hidden = v && !li.textContent.toLowerCase().includes(v);
    });
  }
  // Countries filter
  const cq = document.getElementById('cq');
  if (cq) {
    const trs = [...document.querySelectorAll('.ctab tbody tr')];
    cq.addEventListener('input', () => {
      const v = cq.value.trim().toLowerCase();
      for (const tr of trs) tr.hidden = v && !tr.textContent.toLowerCase().includes(v);
    });
  }
  // Offline support when served from a web host
  if ('serviceWorker' in navigator && window.top === window) {
    try { navigator.serviceWorker.register('sw.js').catch(() => {}); } catch (e) {}
  }
}
