// main.js — shared site behavior across all pages

// ---- Page loader ----
window.addEventListener('load', () => {
  const loader = document.querySelector('.loader-screen');
  if (loader) setTimeout(() => loader.classList.add('hide'), 250);
});

// ---- Mobile nav toggle ----
const navToggle = document.querySelector('.nav-toggle');
const navLinks = document.querySelector('.nav-links');
if (navToggle && navLinks) {
  navToggle.addEventListener('click', () => {
    navLinks.classList.toggle('open');
    const expanded = navLinks.classList.contains('open');
    navToggle.setAttribute('aria-expanded', String(expanded));
  });
  navLinks.querySelectorAll('a').forEach(a => a.addEventListener('click', () => navLinks.classList.remove('open')));
}

// ---- Navbar scroll state ----
const navbar = document.querySelector('.navbar');
if (navbar) {
  const onScroll = () => navbar.classList.toggle('scrolled', window.scrollY > 20);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });
}

// ---- Back to top ----
const backToTop = document.querySelector('.back-to-top');
if (backToTop) {
  window.addEventListener('scroll', () => {
    backToTop.classList.toggle('show', window.scrollY > 500);
  }, { passive: true });
  backToTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
}

// ---- Scroll reveal ----
const revealEls = document.querySelectorAll('.reveal');
if (revealEls.length) {
  const io = new IntersectionObserver((entries) => {
    entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  revealEls.forEach(el => io.observe(el));
}

// ---- Animated stat counters ----
function animateCounter(el) {
  const target = Number(el.dataset.count);
  const suffix = el.dataset.suffix || '';
  const duration = 1400;
  const start = performance.now();
  function tick(now) {
    const progress = Math.min((now - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    el.textContent = Math.round(eased * target) + suffix;
    if (progress < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}
const counterEls = document.querySelectorAll('[data-count]');
if (counterEls.length) {
  const cio = new IntersectionObserver((entries) => {
    entries.forEach(e => { if (e.isIntersecting) { animateCounter(e.target); cio.unobserve(e.target); } });
  }, { threshold: 0.4 });
  counterEls.forEach(el => cio.observe(el));
}

// ---- FAQ accordion ----
document.querySelectorAll('.faq-q').forEach(btn => {
  btn.addEventListener('click', () => {
    const item = btn.closest('.faq-item');
    const wasOpen = item.classList.contains('open');
    item.parentElement.querySelectorAll('.faq-item').forEach(i => i.classList.remove('open'));
    if (!wasOpen) item.classList.add('open');
  });
});

// ---- Cookie consent ----
const cookieBanner = document.querySelector('.cookie-banner');
if (cookieBanner) {
  if (!sessionStorage.getItem('tv_cookie_ack')) {
    setTimeout(() => cookieBanner.classList.add('show'), 900);
  }
  cookieBanner.querySelector('[data-cookie-accept]')?.addEventListener('click', () => {
    sessionStorage.setItem('tv_cookie_ack', '1');
    cookieBanner.classList.remove('show');
  });
}

// ---- Simple client-side search filter (used on blog/portfolio pages) ----
function wireSearchFilter(inputSelector, itemSelector, textAccessor) {
  const input = document.querySelector(inputSelector);
  if (!input) return;
  input.addEventListener('input', () => {
    const q = input.value.trim().toLowerCase();
    document.querySelectorAll(itemSelector).forEach(item => {
      const text = (textAccessor ? textAccessor(item) : item.textContent).toLowerCase();
      item.style.display = text.includes(q) ? '' : 'none';
    });
  });
}
window.wireSearchFilter = wireSearchFilter;
