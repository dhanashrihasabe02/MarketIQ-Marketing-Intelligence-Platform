/**
 * MarketIQ - Global JavaScript
 * Handles CSRF tokens for AJAX requests, sidebar responsiveness, and global UI components.
 */

document.addEventListener('DOMContentLoaded', function () {
  // Extract CSRF token from meta tag
  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
  const csrfToken = csrfMeta ? csrfMeta.getAttribute('content') : '';

  // Intercept native fetch to automatically attach CSRF token and JSON headers
  const originalFetch = window.fetch;
  window.fetch = function (url, options = {}) {
    options.headers = options.headers || {};
    if (csrfToken && !options.headers['X-CSRFToken'] && !options.headers['X-CSRF-Token']) {
      if (typeof options.headers.set === 'function') {
        options.headers.set('X-CSRFToken', csrfToken);
      } else {
        options.headers['X-CSRFToken'] = csrfToken;
      }
    }
    return originalFetch(url, options);
  };

  // Mobile sidebar toggle
  const sidebarToggleBtn = document.getElementById('sidebarToggleBtn');
  const sidebar = document.querySelector('.sidebar');
  if (sidebarToggleBtn && sidebar) {
    sidebarToggleBtn.addEventListener('click', function () {
      sidebar.classList.toggle('show');
    });
  }

  // Auto-dismiss standard alerts after 6 seconds
  const autoAlerts = document.querySelectorAll('.alert-dismissible');
  autoAlerts.forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 6000);
  });
});
