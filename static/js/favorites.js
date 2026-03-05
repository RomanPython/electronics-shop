document.addEventListener('DOMContentLoaded', function() {
  const favoriteBtns = document.querySelectorAll('.favorite-btn,.favorite-btn-detail');

  favoriteBtns.forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.preventDefault();
      e.stopPropagation();

      const productId = this.dataset.productId;
      const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]').value;

      fetch(`/favorites/toggle/${productId}/`, {
        method: 'POST',
        headers: {
          'X-CSRFToken': csrftoken,
          'Content-Type': 'application/json'
        }
      })
      .then(response => response.json())
      .then(data => {
        const svg = this.querySelector('svg');

        if (data.is_favorite) {
          svg.innerHTML = '<path d="M8 1.314C12.438-3.248 23.534 4.735 8 15-7.534 4.736 3.562-3.248 8 1.314z"/>';
          svg.setAttribute('fill', '#ff477e');
        } else {
          svg.innerHTML = '<path d="m8 2.748-.717-.737C5.6.281 2.514.878 1.4 3.053c-.523 1.023-.641 2.5.314 4.385.92 1.815 2.834 3.989 6.286 6.357 3.452-2.368 5.365-4.542 6.286-6.357.955-1.886.838-3.362.314-4.385C13.486.878 10.4.28 8.717 2.01L8 2.748zM8 15C-7.333 4.868 3.279-3.04 7.824 1.143c.06.055.119.112.176.171a3.12 3.12 0 0 1 .176-.17C12.72-3.042 23.333 4.867 8 15z"/>';
          svg.setAttribute('fill', '#888');
        }

        const navbarBadge = document.querySelector('a[href*="favorites"] .badge');
        if (navbarBadge) {
          navbarBadge.textContent = data.favorites_count;
          if (data.favorites_count === 0) {
            navbarBadge.style.display = 'none';
          } else {
            navbarBadge.style.display = 'inline-block';
          }
        } else if (data.favorites_count > 0) {
          const favLink = document.querySelector('a[href*="favorites"]');
          if (favLink) {
            const badge = document.createElement('span');
            badge.className = 'badge bg-warning text-dark position-absolute top-0 start-100 translate-middle';
            badge.style.fontSize = '12.5px';
            badge.style.borderRadius = '12px';
            badge.textContent = data.favorites_count;
            favLink.appendChild(badge);
          }
        }

        // Обновляем счётчик в мобильном - нижнее меню)
        const bottomNavBadge = document.querySelector('.bottom-nav a[href*="favorites"] .badge');
        if (bottomNavBadge) {
          bottomNavBadge.textContent = data.favorites_count;
          if (data.favorites_count === 0) {
            bottomNavBadge.remove(); // Удаляем бейдж, если избранных нет
          }
        } else if (data.favorites_count > 0) {
          const bottomFavLink = document.querySelector('.bottom-nav a[href*="favorites"]');
          if (bottomFavLink) {
            const badge = document.createElement('span');
            badge.className = 'badge bg-warning text-dark';
            badge.style.position = 'absolute';
            badge.style.top = '-5px';
            badge.style.right = '20%';
            badge.style.fontSize = '0.7rem';
            badge.style.padding = '0.2rem 0.4rem';
            badge.style.borderRadius = '50%';
            badge.textContent = data.favorites_count;
            bottomFavLink.appendChild(badge);
          }
        }
      })
      .catch(error => {
        console.error('Ошибка при добавлении в избранное:', error);
      });
    });
  });
});
