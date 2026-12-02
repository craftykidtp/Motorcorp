(function () {
  const loader = document.getElementById('pageLoader');
  document.querySelectorAll('a[href]').forEach((link) => {
    link.addEventListener('click', (event) => {
      const href = link.getAttribute('href');
      if (!loader || !href || href.startsWith('#') || link.target === '_blank' || event.ctrlKey || event.metaKey) return;
      loader.classList.add('active');
    });
  });
  window.addEventListener('pageshow', () => loader && loader.classList.remove('active'));
  const menu = document.getElementById('mobileMenu');
  const nav = document.getElementById('mainNav');
  if (menu && nav) menu.addEventListener('click', () => nav.classList.toggle('open'));
  const consent = document.getElementById('cookieConsent');
  const accept = document.getElementById('acceptCookies');
  if (consent && accept) {
    try { if (!localStorage.getItem('motorcorp-essential-cookie-choice')) consent.hidden = false; } catch (_) { consent.hidden = false; }
    accept.addEventListener('click', () => {
      try { localStorage.setItem('motorcorp-essential-cookie-choice', 'accepted'); } catch (_) { /* session cookies remain controlled by Django */ }
      consent.hidden = true;
    });
  }
  const paintInput = document.getElementById('paint_hex');
  const paintLabel = document.getElementById('paintLabel');
  document.querySelectorAll('[data-paint]').forEach((swatch) => {
    swatch.addEventListener('click', () => {
      const colour = swatch.getAttribute('data-paint');
      if (paintInput) paintInput.value = colour;
      document.querySelectorAll('[data-paint]').forEach((item) => item.classList.remove('active'));
      swatch.classList.add('active');
      if (paintLabel) paintLabel.textContent = 'Selected finish: ' + (swatch.getAttribute('aria-label') || 'Custom') + ' · ' + colour;
    });
  });
})();
