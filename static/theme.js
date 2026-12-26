// theme.js
const themeBtn = document.getElementById('theme-btn');

if (themeBtn) {
  themeBtn.addEventListener('click', () => {
    const isBright = document.documentElement.classList.toggle('bright-mode');
    localStorage.setItem('theme', isBright ? 'bright' : 'dark');
  });
}
