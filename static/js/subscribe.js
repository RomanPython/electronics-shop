document.addEventListener('DOMContentLoaded', function() {
  const form = document.querySelector('.subscribe-form');

  if (!form) return;
  form.addEventListener('submit', function(e) {
    e.preventDefault();


    const data = new FormData(form);
    fetch(form.action, {
      method: 'POST',
      headers: {'X-Requested-With': 'XMLHttpRequest'},
      body: data
    })
    .then(resp => resp.json())
    .then(data => {


      let msg = document.createElement('div');
      msg.textContent = data.success
        ? "Спасибо! Вы успешно подписались."
        : (data.error || "Ошибка, попробуйте ещё раз.");
      msg.style = "position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);background:#fff;padding:22px 36px;border-radius:16px;z-index:3000;box-shadow:0 4px 24px rgba(0,0,0,0.17);font-size:1.12rem;";
      document.body.appendChild(msg);
      setTimeout(() => msg.remove(), 2200);
      if (data.success) form.reset();
    });
  });
});
