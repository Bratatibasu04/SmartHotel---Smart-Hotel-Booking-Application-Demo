/**
 * SmartHotel – Global JavaScript Utilities
 */

// ─── Toast Notifications ───────────────────────────────────────────────────

/**
 * Show a Bootstrap-style toast notification.
 * @param {string} message  - Text to display
 * @param {string} type     - Bootstrap color: 'success' | 'danger' | 'warning' | 'info'
 */
function showToast(message, type = 'info') {
  const iconMap = {
    success: 'bi-check-circle-fill',
    danger:  'bi-x-circle-fill',
    warning: 'bi-exclamation-triangle-fill',
    info:    'bi-info-circle-fill',
  };
  const icon = iconMap[type] || 'bi-info-circle-fill';
  const id   = 'toast-' + Date.now();

  const html = `
    <div id="${id}" class="toast custom-toast align-items-center text-white bg-${type} border-0 mb-2" role="alert" aria-live="assertive">
      <div class="d-flex">
        <div class="toast-body d-flex align-items-center gap-2">
          <i class="bi ${icon}"></i> ${message}
        </div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
      </div>
    </div>`;

  document.getElementById('toast-container').insertAdjacentHTML('beforeend', html);
  const toastEl = document.getElementById(id);
  const toast   = new bootstrap.Toast(toastEl, { delay: 4000 });
  toast.show();
  toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
}


// ─── Auth: Logout ──────────────────────────────────────────────────────────

async function logout() {
  await fetch('/logout', { method: 'POST' });
  showToast('Logged out successfully', 'success');
  setTimeout(() => window.location.href = '/', 800);
}


// ─── Utility: Format Currency (Indian) ────────────────────────────────────

function formatINR(amount) {
  return '₹' + parseFloat(amount).toLocaleString('en-IN', { minimumFractionDigits: 0 });
}


// ─── Utility: Format Date ─────────────────────────────────────────────────

function formatDate(dateStr) {
  if (!dateStr) return '-';
  return new Date(dateStr).toLocaleDateString('en-IN', {
    day: '2-digit', month: 'short', year: 'numeric'
  });
}


// ─── Jinja2 helper stub (not used in JS, but kept for clarity) ─────────────
// Templates use server-side rendering; JS handles dynamic API interactions.
