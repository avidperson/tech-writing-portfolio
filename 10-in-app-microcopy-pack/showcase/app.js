(() => {
  const buttons = Array.from(document.querySelectorAll('.filter-btn[data-filter]'));
  const rows = Array.from(document.querySelectorAll('.matrix-table tbody tr'));
  const statusEl = document.getElementById('matrix-status');

  const labelMap = {
    all: 'all audited microcopy entries',
    tooltip: 'tooltips and empty states',
    error: 'actionable error-recovery messages',
  };

  function applyFilter(kind) {
    let count = 0;
    rows.forEach((row) => {
      const show = kind === 'all' || row.dataset.kind === kind;
      row.hidden = !show;
      if (show) {
        count += 1;
      }
    });
    if (statusEl) {
      statusEl.textContent = `Showing ${count} ${labelMap[kind] || 'entries'}.`;
    }
  }

  buttons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const kind = btn.dataset.filter || 'all';
      buttons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      applyFilter(kind);
    });
  });
})();
