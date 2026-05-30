/* CareerForge AI - Global JS utilities */

// ── Theme toggle ──────────────────────────────────────────────────────────
function toggleTheme() {
  const html = document.documentElement;
  html.classList.toggle('dark');
  localStorage.setItem('cf-theme', html.classList.contains('dark') ? 'dark' : 'light');
}
(function() {
  const saved = localStorage.getItem('cf-theme');
  if (saved === 'light') document.documentElement.classList.remove('dark');
})();

// ── Sidebar mobile toggle ─────────────────────────────────────────────────
function toggleSidebar() {
  document.getElementById('sidebar')?.classList.toggle('open');
}

// ── CSRF helper ───────────────────────────────────────────────────────────
function getCsrf() {
  return document.querySelector('[name=csrfmiddlewaretoken]')?.value ||
         document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='))?.split('=')[1] || '';
}

// ── Confirm delete helper ─────────────────────────────────────────────────
document.addEventListener('click', e => {
  const btn = e.target.closest('[data-confirm]');
  if (btn && !confirm(btn.dataset.confirm)) e.preventDefault();
});

// ── Auto-dismiss alerts ───────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  setTimeout(() => {
    document.querySelectorAll('.alert').forEach(el => {
      el.style.transition = 'opacity 0.6s, transform 0.6s';
      el.style.opacity = '0';
      el.style.transform = 'translateY(-8px)';
      setTimeout(() => el.remove(), 600);
    });
  }, 4500);
});

// ── Animated number counter ───────────────────────────────────────────────
function animateCounter(el, target, duration = 1200) {
  let start = 0;
  const step = Math.ceil(target / (duration / 16));
  const timer = setInterval(() => {
    start = Math.min(start + step, target);
    el.textContent = start;
    if (start >= target) clearInterval(timer);
  }, 16);
}

// ── Progress bar animate-in ───────────────────────────────────────────────
function animateProgressBars() {
  document.querySelectorAll('.progress-fill[data-width]').forEach(bar => {
    const w = bar.dataset.width;
    requestAnimationFrame(() => {
      bar.style.width = '0%';
      setTimeout(() => { bar.style.width = w + '%'; }, 100);
    });
  });
}
document.addEventListener('DOMContentLoaded', animateProgressBars);

// ── Toast notification ────────────────────────────────────────────────────
function showToast(message, type = 'info') {
  const colors = {
    success: { bg: 'rgba(14,203,129,0.1)', border: 'rgba(14,203,129,0.3)', text: '#34d399', icon: 'fa-check-circle' },
    error:   { bg: 'rgba(240,68,68,0.1)',  border: 'rgba(240,68,68,0.3)',  text: '#f87171', icon: 'fa-exclamation-circle' },
    info:    { bg: 'rgba(124,92,252,0.1)', border: 'rgba(124,92,252,0.3)', text: '#a78bfa', icon: 'fa-info-circle' },
  };
  const c = colors[type] || colors.info;
  const toast = document.createElement('div');
  toast.style.cssText = `
    position:fixed;top:80px;right:20px;z-index:9999;
    background:${c.bg};border:1px solid ${c.border};color:${c.text};
    padding:12px 18px;border-radius:12px;font-size:0.85rem;font-weight:500;
    display:flex;align-items:center;gap:8px;
    backdrop-filter:blur(12px);
    animation:slideUp 0.3s ease-out;
    max-width:360px;
  `;
  toast.innerHTML = `<i class="fas ${c.icon}"></i><span>${message}</span>`;
  document.body.appendChild(toast);
  setTimeout(() => { toast.style.opacity = '0'; toast.style.transition = 'opacity 0.5s'; setTimeout(() => toast.remove(), 500); }, 3500);
}

// ── Copy to clipboard ─────────────────────────────────────────────────────
function copyToClipboard(text, feedbackEl) {
  navigator.clipboard.writeText(text).then(() => {
    if (feedbackEl) { feedbackEl.textContent = 'Copied!'; setTimeout(() => feedbackEl.textContent = 'Copy', 2000); }
    showToast('Copied to clipboard', 'success');
  });
}
