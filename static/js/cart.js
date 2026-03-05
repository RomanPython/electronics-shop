document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.add-to-cart-form').forEach(form => {
    form.addEventListener('submit', (e) => {
      if (typeof isUserAuthenticated !== 'undefined' && !isUserAuthenticated) {
        e.preventDefault();
        showMessage('Войдите, чтобы добавить товар в корзину.', 'warning');
        return false;
      }

      e.preventDefault();
      const formData = new FormData(form);

      fetch(form.action, {
        method: 'POST',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRFToken': form.querySelector('[name=csrfmiddlewaretoken]').value,
        },
        body: formData
      })
        .then(r => r.json())
        .then(data => {
          const count = document.getElementById('cart-count-badge');
          const total = document.getElementById('cart-total-value');

          if (typeof data.cart_total_items !== 'undefined' && count) {
            count.textContent = data.cart_total_items;
          }

          if (typeof data.cart_total_sum !== 'undefined' && total) {
            total.textContent = Math.floor(data.cart_total_sum);
          }

          const bottomNavBadge = document.querySelector('.bottom-nav-item[href*="cart"] .badge');
          if (typeof data.cart_total_items !== 'undefined' && bottomNavBadge) {
            bottomNavBadge.textContent = data.cart_total_items;
            if (data.cart_total_items > 0) {
              bottomNavBadge.style.display = 'flex';
            }
          } else if (typeof data.cart_total_items !== 'undefined' && data.cart_total_items > 0) {
            const cartLink = document.querySelector('.bottom-nav-item[href*="cart"]');
            if (cartLink && !cartLink.querySelector('.badge')) {
              const badge = document.createElement('span');
              badge.className = 'badge';
              badge.textContent = data.cart_total_items;
              cartLink.appendChild(badge);
            }
          }

          if (data.message) {
            showMessage(data.message, data.success === false ? 'error' : 'success');
          }
        })
        .catch(err => {
          console.error('Ошибка добавления в корзину:', err);
          showMessage('Произошла ошибка.', 'error');
        });
    });
  });
});
