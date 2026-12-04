// Runs before the page is painted: marks that JavaScript works, so CSS can
// collapse the mobile menu. Without JS the menu simply stays open (FR-08).
document.documentElement.classList.add('js');
