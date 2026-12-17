(() => {
  const buttons = Array.from(document.querySelectorAll('.filter-btn[data-filter]'));
  const rows = Array.from(document.querySelectorAll('.contrib-table tbody tr'));
  const cards = Array.from(document.querySelectorAll('.pr-card'));
  const statusEl = document.getElementById('tracker-status');

  const labels = {
    all: 'staged open-source Pull Requests',
    rst: 'Sphinx / reStructuredText Pull Requests',
    myst: 'MyST Markdown Pull Request',
  };

  function applyFilter(fmt) {
    let count = 0;
    rows.forEach((row) => {
      const show = fmt === 'all' || row.dataset.format === fmt;
      row.hidden = !show;
      if (show) {
        count += 1;
      }
    });
    cards.forEach((card) => {
      card.hidden = !(fmt === 'all' || card.dataset.format === fmt);
    });
    if (statusEl) {
      statusEl.textContent = `Showing ${count} ${labels[fmt] || 'Pull Requests'}.`;
    }
  }

  buttons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const fmt = btn.dataset.filter || 'all';
      buttons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      applyFilter(fmt);
    });
  });
})();
