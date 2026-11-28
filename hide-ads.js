// Run in the Browser pane after a page loads. Hides common ad slots and stops popups.
// Cosmetic only: it does not stop ad network requests. A reload undoes it.
(() => {
  const selectors = [
    'ins.adsbygoogle', '[id^="google_ads_iframe"]', '[id^="div-gpt-ad"]',
    'iframe[src*="doubleclick.net"]', 'iframe[src*="googlesyndication.com"]',
    'iframe[src*="amazon-adsystem.com"]', '[id^="taboola-"]', '.trc_related_container',
    '.OUTBRAIN', '[data-ad-slot]'
  ];
  let style = document.getElementById('claude-ad-hider');
  if (!style) {
    style = document.createElement('style');
    style.id = 'claude-ad-hider';
    document.documentElement.appendChild(style);
  }
  style.textContent = selectors.join(',') + '{display:none!important}';
  window.open = () => null;
  return { hidden: document.querySelectorAll(selectors.join(',')).length };
})();
