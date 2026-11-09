/* The icon and animation come from the unmodified AnimateIcons Vanilla build. */
(() => {
 const params = new URLSearchParams(location.search);
 const lib = params.get('lib'), name = params.get('name');
 if (!['lucide', 'huge'].includes(lib) || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(name || '')) return;
 const icon = document.querySelector('animate-icons');
 icon.setAttribute('name', name);
 const script = document.createElement('script');
 script.src = `./${lib}.js`;
 script.onerror = () => { document.querySelector('p').textContent = '원본 아이콘을 불러오지 못했습니다.'; };
 script.onload = async () => {
  await customElements.whenDefined('animate-icons');
  if (typeof icon.startAnimation !== 'function') return;
  document.body.dataset.ready = 'true';
  document.dispatchEvent(new Event('uiux-demo-state'));
 };
 document.querySelector('#icon-button').addEventListener('click', () => icon.startAnimation?.());
 document.addEventListener('uiux-set-slow', event => {
  icon.setAttribute('duration', event.detail.slow ? '4' : '1');
  document.body.dataset.demoSlow = String(!!event.detail.slow);
  icon.stopAnimation?.();
  icon.startAnimation?.();
 });
 document.head.append(script);
})();
