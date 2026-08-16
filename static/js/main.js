// Umumiy JS: til dropdown yopish, savatga qo'shish (AJAX), miqdor tugmalari

document.addEventListener('click', function (e) {
  const dropdown = document.getElementById('langDropdown');
  const btn = e.target.closest('.lang-btn');
  if (!btn && dropdown && !dropdown.contains(e.target)) {
    dropdown.classList.remove('open');
  }
});

function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(';').shift();
}

// Savatga AJAX orqali qo'shish (mahsulot kartalaridagi tez-qo'shish tugmasi uchun)
document.addEventListener('submit', function (e) {
  const form = e.target;
  if (form.classList.contains('quick-add-form')) {
    e.preventDefault();
    fetch(form.action, {
      method: 'POST',
      headers: { 'X-Requested-With': 'XMLHttpRequest' },
      body: new FormData(form),
    })
      .then((res) => res.json())
      .then((data) => {
        if (data.success) {
          const badge = document.querySelector('.cart-badge');
          const cartBtn = document.querySelector('.cart-btn');
          if (badge) {
            badge.textContent = data.cart_count;
          } else if (cartBtn) {
            const span = document.createElement('span');
            span.className = 'cart-badge';
            span.textContent = data.cart_count;
            cartBtn.appendChild(span);
          }
          const addBtn = form.querySelector('.add-btn');
          if (addBtn) {
            const original = addBtn.textContent;
            addBtn.textContent = '✓';
            setTimeout(() => (addBtn.textContent = original), 900);
          }
        }
      });
  }
});
