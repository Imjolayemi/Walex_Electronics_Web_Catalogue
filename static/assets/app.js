'use strict';
const menu = document.querySelector('.menu-toggle');
menu?.addEventListener('click', () => {
  const open = menu.getAttribute('aria-expanded') !== 'true';
  menu.setAttribute('aria-expanded', String(open));
  document.getElementById('main-nav').classList.toggle('open', open);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu?.getAttribute('aria-expanded') === 'true') {
    menu.click(); menu.focus();
  }
});
document.querySelectorAll('[data-gallery]').forEach(button => button.addEventListener('click', () => {
  document.getElementById('main-product-image').src = button.dataset.gallery;
  document.querySelectorAll('[data-gallery]').forEach(other => other.setAttribute('aria-pressed', String(other === button)));
}));
document.querySelectorAll('form').forEach(form => form.addEventListener('submit', event => {
  const button = event.submitter;
  const message = button?.dataset.confirm || (button?.hasAttribute('data-action-confirm') && form.elements.action.value === 'delete' ? 'Permanently delete this product and all its images? This cannot be undone.' : '');
  if (message && !window.confirm(message)) event.preventDefault();
}));
document.querySelectorAll('img').forEach(img => {
  const fallback = () => {
  if (img.dataset.fallback) return;
  img.dataset.fallback = 'true';
  img.src = '/static/assets/placeholder.svg';
  };
  img.addEventListener('error', fallback);
  if (img.complete && !img.naturalWidth) fallback();
});

// Indicate native submission without disabling named action buttons.
document.querySelectorAll('form').forEach(form => form.addEventListener('submit', event => {
  if (event.defaultPrevented) return;
  form.setAttribute('aria-busy', 'true');
  event.submitter?.classList.add('is-loading');
}));
window.addEventListener('pageshow', () => {
  document.querySelectorAll('form[aria-busy]').forEach(form => form.removeAttribute('aria-busy'));
  document.querySelectorAll('.is-loading').forEach(button => button.classList.remove('is-loading'));
});
