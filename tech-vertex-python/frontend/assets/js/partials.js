// partials.js — injects shared navbar + footer + floating widgets into every page

const NAV_ITEMS = [
  ['/index.html', 'Home'],
  ['/about.html', 'About'],
  ['/services.html', 'Services'],
  ['/portfolio.html', 'Portfolio'],
  ['/pricing.html', 'Pricing'],
  ['/blog.html', 'Blog'],
  ['/careers.html', 'Careers'],
  ['/contact.html', 'Contact'],
];

function currentPath() {
  let p = window.location.pathname;
  if (p === '/' || p === '') p = '/index.html';
  return p;
}

function renderHeader() {
  const path = currentPath();
  const links = NAV_ITEMS.map(([href, label]) =>
    `<a href="${href}" class="${path === href ? 'active' : ''}">${label}</a>`
  ).join('');

  return `
  <header class="navbar" id="navbar">
    <div class="container">
      <a href="/index.html" class="logo">
        <svg class="logo-mark" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <defs><linearGradient id="lgMark" x1="0" y1="0" x2="32" y2="32"><stop offset="0" stop-color="#4f46e5"/><stop offset="1" stop-color="#7c3aed"/></linearGradient></defs>
          <path d="M16 2L29 9V23L16 30L3 23V9L16 2Z" stroke="url(#lgMark)" stroke-width="2" fill="rgba(129,140,248,0.08)"/>
          <circle cx="16" cy="16" r="3.2" fill="url(#lgMark)"/>
          <circle cx="16" cy="6" r="2" fill="#818cf8"/>
          <circle cx="27" cy="12" r="2" fill="#818cf8"/>
          <circle cx="27" cy="21" r="2" fill="#818cf8"/>
          <circle cx="16" cy="27" r="2" fill="#818cf8"/>
          <circle cx="5" cy="21" r="2" fill="#818cf8"/>
          <circle cx="5" cy="12" r="2" fill="#818cf8"/>
        </svg>
        Tech Vertex
      </a>
      <nav class="nav-links" id="navLinks" aria-label="Primary">${links}</nav>
      <div class="nav-cta">
        <a href="/contact.html" class="btn btn-ghost btn-sm">Get in touch</a>
        <button class="nav-toggle" id="navToggle" aria-label="Toggle menu" aria-expanded="false">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
        </button>
      </div>
    </div>
  </header>`;
}

function renderFooter() {
  return `
  <footer class="footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-col">
          <a href="/index.html" class="logo" style="margin-bottom:14px;">Tech Vertex</a>
          <p style="font-size:14px;max-width:260px;">A full-service digital agency for marketing, design, software and infrastructure — one accountable team instead of five vendors.</p>
          <div class="social-links" style="margin-top:18px;">
            <a href="#" aria-label="LinkedIn">in</a>
            <a href="#" aria-label="X / Twitter">X</a>
            <a href="#" aria-label="Instagram">IG</a>
            <a href="#" aria-label="Dribbble">Dr</a>
          </div>
        </div>
        <div class="footer-col">
          <h4>Services</h4>
          <ul>
            <li><a href="/services.html#digital-marketing">Digital Marketing</a></li>
            <li><a href="/services.html#seo">SEO</a></li>
            <li><a href="/services.html#web-development">Web Development</a></li>
            <li><a href="/services.html#software-development">Software Development</a></li>
            <li><a href="/services.html#branding">Branding</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h4>Company</h4>
          <ul>
            <li><a href="/about.html">About Us</a></li>
            <li><a href="/portfolio.html">Portfolio</a></li>
            <li><a href="/careers.html">Careers</a></li>
            <li><a href="/blog.html">Blog</a></li>
            <li><a href="/pricing.html">Pricing</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h4>Resources</h4>
          <ul>
            <li><a href="/blog.html">Insights</a></li>
            <li><a href="/contact.html">Contact</a></li>
            <li><a href="/admin/login.html">Admin</a></li>
            <li><a href="#" data-cookie-manage>Cookie settings</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h4>Contact</h4>
          <ul>
            <li><a href="mailto:hello@techvertex.agency">hello@techvertex.agency</a></li>
            <li><a href="tel:+15551234567">+1 (555) 123-4567</a></li>
            <li><span style="font-size:14px;color:var(--text-muted);">142 Vertex Ave, Suite 500<br>San Francisco, CA</span></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>&copy; ${new Date().getFullYear()} Tech Vertex. All rights reserved.</span>
        <span>Built with a zero-dependency Node.js backend.</span>
      </div>
    </div>
  </footer>

  <a href="https://wa.me/15551234567" class="whatsapp-fab" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">
    <svg width="26" height="26" viewBox="0 0 24 24" fill="#fff"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.39 1.26 4.81L2 22l5.42-1.35a9.87 9.87 0 0 0 4.62 1.15h.01c5.46 0 9.9-4.45 9.9-9.9C21.95 6.45 17.5 2 12.04 2zm5.8 14.05c-.24.68-1.4 1.3-1.93 1.38-.5.08-1.12.11-1.8-.11-.42-.13-.96-.31-1.65-.6-2.9-1.25-4.8-4.17-4.94-4.36-.14-.19-1.18-1.57-1.18-3 0-1.43.75-2.13 1.02-2.42.27-.29.58-.36.78-.36.19 0 .39 0 .56.01.18.01.42-.07.65.5.24.58.82 2 .89 2.15.07.15.12.32.02.51-.1.19-.15.31-.29.48-.15.17-.31.38-.44.5-.15.15-.3.31-.13.6.17.29.75 1.24 1.62 2.01 1.11.99 2.05 1.3 2.34 1.44.29.15.46.13.63-.08.17-.2.72-.84.92-1.13.19-.29.39-.24.65-.14.27.1 1.68.79 1.97.94.29.14.48.21.55.33.07.12.07.71-.17 1.39z"/></svg>
  </a>

  <button class="back-to-top btn-ghost" aria-label="Back to top">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg>
  </button>

  <div class="cookie-banner" role="dialog" aria-label="Cookie consent">
    <p>We use cookies to improve your experience and understand how the site is used. See our privacy policy for details.</p>
    <button class="btn btn-primary btn-sm" data-cookie-accept>Accept all</button>
  </div>`;
}

document.addEventListener('DOMContentLoaded', () => {
  const headerMount = document.getElementById('site-header');
  const footerMount = document.getElementById('site-footer');
  if (headerMount) headerMount.outerHTML = renderHeader();
  if (footerMount) footerMount.outerHTML = renderFooter();

  // re-run behaviors that depend on injected DOM (main.js already loaded before this in most cases,
  // so we re-init the pieces that touch injected elements)
  const navToggle = document.getElementById('navToggle');
  const navLinksEl = document.getElementById('navLinks');
  if (navToggle && navLinksEl) {
    navToggle.addEventListener('click', () => {
      navLinksEl.classList.toggle('open');
      navToggle.setAttribute('aria-expanded', String(navLinksEl.classList.contains('open')));
    });
  }
  const nav = document.getElementById('navbar');
  if (nav) {
    const onScroll = () => nav.classList.toggle('scrolled', window.scrollY > 20);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }
  const backToTop = document.querySelector('.back-to-top');
  if (backToTop) {
    window.addEventListener('scroll', () => backToTop.classList.toggle('show', window.scrollY > 500), { passive: true });
    backToTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }
  const cookieBanner = document.querySelector('.cookie-banner');
  if (cookieBanner) {
    if (!sessionStorage.getItem('tv_cookie_ack')) setTimeout(() => cookieBanner.classList.add('show'), 900);
    cookieBanner.querySelector('[data-cookie-accept]')?.addEventListener('click', () => {
      sessionStorage.setItem('tv_cookie_ack', '1');
      cookieBanner.classList.remove('show');
    });
  }

  document.dispatchEvent(new CustomEvent('partials:ready'));
});
