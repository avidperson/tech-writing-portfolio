(() => {
  const releaseButtons = Array.from(document.querySelectorAll('[data-filter-release]'));
  const categoryButtons = Array.from(document.querySelectorAll('[data-filter-category]'));
  const releaseCards = Array.from(document.querySelectorAll('.release-card'));
  const statusEl = document.getElementById('filter-status');

  const categoryLabels = {
    all: 'all categories',
    features: 'New Features',
    improvements: 'Improvements',
    fixes: 'Bug Fixes',
    migration: 'Breaking Changes & Migration Notes',
  };

  let activeRelease = 'all';
  let activeCategory = 'all';

  function applyFilters() {
    let visibleReleases = 0;

    releaseCards.forEach((card) => {
      const matchesRelease = activeRelease === 'all' || card.dataset.release === activeRelease;
      card.hidden = !matchesRelease;
      if (!matchesRelease) {
        return;
      }
      visibleReleases += 1;

      const blocks = card.querySelectorAll('.category-block');
      blocks.forEach((block) => {
        const matchesCategory = activeCategory === 'all' || block.dataset.category === activeCategory;
        block.hidden = !matchesCategory;
      });
    });

    const releaseWord = visibleReleases === 1 ? 'release' : 'releases';
    const releaseText = activeRelease === 'all' ? `${visibleReleases} ${releaseWord}` : `${activeRelease}`;
    const catText = categoryLabels[activeCategory] || activeCategory;
    if (statusEl) {
      statusEl.textContent = `Showing ${releaseText} — ${catText}.`;
    }
  }

  releaseButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      activeRelease = btn.dataset.filterRelease || 'all';
      releaseButtons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      applyFilters();
    });
  });

  categoryButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      activeCategory = btn.dataset.filterCategory || 'all';
      categoryButtons.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      applyFilters();
    });
  });

  applyFilters();
})();
