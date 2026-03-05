document.addEventListener('DOMContentLoaded', function() {
  const mobileMenuToggle = document.getElementById('mobileMenuToggle');
  const mobileMenu = document.getElementById('mobileMenu');

  if (mobileMenuToggle && mobileMenu) {
    mobileMenuToggle.addEventListener('click', function(e) {
      e.stopPropagation();
      mobileMenu.classList.toggle('active');
      const icon = this.querySelector('i');
      if (mobileMenu.classList.contains('active')) {
        icon.classList.remove('bi-list');
        icon.classList.add('bi-x');
        document.body.style.overflow = 'hidden';
      } else {
        icon.classList.remove('bi-x');
        icon.classList.add('bi-list');
        document.body.style.overflow = '';
      }
    });

    mobileMenu.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', function() {
        mobileMenu.classList.remove('active');
        mobileMenuToggle.querySelector('i').classList.remove('bi-x');
        mobileMenuToggle.querySelector('i').classList.add('bi-list');
        document.body.style.overflow = '';
      });
    });

    document.addEventListener('click', function(e) {
      if (!mobileMenu.contains(e.target) && !mobileMenuToggle.contains(e.target)) {
        mobileMenu.classList.remove('active');
        if (mobileMenuToggle.querySelector('i')) {
          mobileMenuToggle.querySelector('i').classList.remove('bi-x');
          mobileMenuToggle.querySelector('i').classList.add('bi-list');
        }
        document.body.style.overflow = '';
      }
    });
  }
});
