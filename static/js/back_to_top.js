document.addEventListener('DOMContentLoaded', function () {
  const btn = document.getElementById('btn-back-to-top');
  if (!btn) return;

  function toggleBtn() {
    const scrollY = window.scrollY || document.documentElement.scrollTop;

    if (scrollY > 500) {
      btn.style.setProperty('display', 'block', 'important');
    } else {
      btn.style.setProperty('display', 'none', 'important');
    }
  }

  window.addEventListener('scroll', toggleBtn);
  toggleBtn();

  btn.addEventListener('click', function () {
    window.scrollTo({
      top: 0,
      behavior: 'smooth'
    });
  });
});
