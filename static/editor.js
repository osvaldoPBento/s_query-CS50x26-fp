// SIDE DRAWERS (QUERIES, Query's STEPS)
    document.querySelectorAll('[data-target]').forEach((btn) => {
        const targetId = btn.dataset.target;
        const sidebar = document.getElementById(targetId);
        if (!sidebar) return;

        const storageKey = `sidebar-collapsed-${targetId}`;

        // 1. Restore saved state when the page loads
        const savedCollapsed = localStorage.getItem(storageKey) === 'true';
        sidebar.classList.toggle('collapsed', savedCollapsed);
        btn.setAttribute('aria-expanded', !savedCollapsed);

        // 2. Toggle state and save to localStorage on click
        btn.addEventListener('click', () => {
        const isCollapsed = sidebar.classList.toggle('collapsed');
        btn.setAttribute('aria-expanded', !isCollapsed);
        localStorage.setItem(storageKey, isCollapsed);
        });
    });