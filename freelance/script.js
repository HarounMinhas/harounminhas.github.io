document.documentElement.classList.add('js');
const menuButton = document.querySelector('.menu-button');
const nav = document.querySelector('.site-nav');
if (menuButton && nav) {
  const closeMenu = (restoreFocus = false) => {
    nav.classList.remove('open');
    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.textContent = 'Menu';
    if (restoreFocus) menuButton.focus();
  };
  menuButton.addEventListener('click', () => {
    if (nav.classList.contains('open')) {
      closeMenu();
    } else {
      nav.classList.add('open');
      menuButton.setAttribute('aria-expanded', 'true');
      menuButton.textContent = 'Sluiten';
    }
  });
  nav.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', (event) => {
      if (!nav.classList.contains('open') || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      closeMenu();
      if (link.origin !== location.origin || link.pathname !== location.pathname || !link.hash) return;
      const target = document.getElementById(link.hash.slice(1));
      if (target) {
        if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
        target.focus({ preventScroll: true });
      }
    });
  });
  document.addEventListener('focusin', (event) => {
    if (nav.classList.contains('open') && !nav.contains(event.target) && event.target !== menuButton) closeMenu();
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && nav.classList.contains('open')) closeMenu(true);
  });
  document.addEventListener('click', (event) => {
    if (nav.classList.contains('open') && !nav.contains(event.target) && !menuButton.contains(event.target)) closeMenu();
  });
  window.matchMedia('(max-width: 1040px)').addEventListener('change', () => closeMenu());
}
document.querySelectorAll('a[href="#top"]').forEach((link) => {
  link.addEventListener('click', (event) => {
    event.preventDefault();
    window.scrollTo({ top: 0, left: 0, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    if (window.location.hash) history.replaceState(null, '', window.location.pathname + window.location.search);
  });
});
