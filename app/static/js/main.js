/* HostelOS — Main JavaScript */
'use strict';

// ─── Sidebar toggle ────────────────────────────────────────────
const sidebarToggle = document.getElementById('sidebarToggle');
const sidebar = document.getElementById('sidebar-wrapper');

if (sidebarToggle && sidebar) {
  sidebarToggle.addEventListener('click', () => {
    const isMobile = window.innerWidth < 768;
    if (isMobile) {
      sidebar.classList.toggle('mobile-open');
    } else {
      sidebar.classList.toggle('collapsed');
      localStorage.setItem('sidebarCollapsed', sidebar.classList.contains('collapsed'));
    }
  });

  // Restore sidebar state on desktop
  if (window.innerWidth >= 768 && localStorage.getItem('sidebarCollapsed') === 'true') {
    sidebar.classList.add('collapsed');
  }
}

// ─── Theme toggle ──────────────────────────────────────────────
const themeToggle = document.getElementById('themeToggle');
const themeIcon = document.getElementById('themeIcon');
const htmlEl = document.documentElement;

function applyTheme(theme) {
  htmlEl.setAttribute('data-bs-theme', theme);
  if (themeIcon) {
    themeIcon.className = theme === 'dark' ? 'bi bi-sun' : 'bi bi-moon-stars';
  }
  localStorage.setItem('theme', theme);
}

// Load saved theme
applyTheme(localStorage.getItem('theme') || 'light');

if (themeToggle) {
  themeToggle.addEventListener('click', () => {
    const current = htmlEl.getAttribute('data-bs-theme');
    applyTheme(current === 'dark' ? 'light' : 'dark');
  });
}

// ─── Auto-dismiss toasts ────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const toastEls = document.querySelectorAll('.toast');
  toastEls.forEach(el => {
    const toast = bootstrap.Toast.getOrCreateInstance(el, { delay: 5000 });
    toast.show();
  });
});

// ─── Confirm dialogs ────────────────────────────────────────────
document.addEventListener('click', e => {
  const el = e.target.closest('[data-confirm]');
  if (el) {
    const msg = el.dataset.confirm || 'Are you sure?';
    if (!confirm(msg)) e.preventDefault();
  }
});

// ─── CSRF token helper for fetch() ─────────────────────────────
function getCsrfToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute('content') : '';
}

async function apiPost(url, data) {
  const resp = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCsrfToken(),
    },
    body: JSON.stringify(data),
  });
  return resp.json();
}
