(() => {
  'use strict';
  const key = 'walex-theme';
  const media = window.matchMedia('(prefers-color-scheme: dark)');
  const valid = v => ['light', 'dark', 'system'].includes(v) ? v : 'system';
  let preference = 'system';
  try { preference = valid(localStorage.getItem(key)); } catch (_) {}
  const apply = () => {
    document.documentElement.dataset.theme = preference === 'system' ? (media.matches ? 'dark' : 'light') : preference;
    document.documentElement.dataset.themePreference = preference;
    document.querySelectorAll('[data-theme-picker]').forEach(p => { p.value = preference; });
  };
  apply();
  media.addEventListener('change', apply);
  window.addEventListener('storage', e => { if (e.key === key || e.key === null) { preference = valid(e.newValue); apply(); } });
  document.addEventListener('DOMContentLoaded', () => {
    apply();
    document.querySelectorAll('[data-theme-picker]').forEach(p => p.addEventListener('change', () => {
      preference = valid(p.value);
      try { localStorage.setItem(key, preference); } catch (_) {}
      apply();
    }));
  });
})();
