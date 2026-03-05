
function showMessage(text, type = 'success') {
  let existingMsg = document.getElementById('global-message-block');
  if (existingMsg) {
    existingMsg.remove();
  }

  let msgBlock = document.createElement('div');
  msgBlock.id = 'global-message-block';
  msgBlock.textContent = text;

  let bgColor = '#fff';
  let borderColor = '#ffc93b';
  let textColor = '#232323';

  if (type === 'error' || type === 'danger') {
    borderColor = '#dc3545';
  } else if (type === 'warning') {
    borderColor = '#ffc107';
  } else if (type === 'info') {
    borderColor = '#0dcaf0';
  }

  const isMobile = window.innerWidth <= 767;

  msgBlock.style.cssText = `
    position: fixed;
    ${isMobile ? 'top: 80px;' : 'top: 50%;'}
    ${isMobile ? 'left: 16px;' : 'left: 50%;'}
    ${isMobile ? 'right: 16px;' : ''}
    ${isMobile ? 'transform: none;' : 'transform: translate(-50%, -50%);'}
    z-index: 9999;
    background: ${bgColor};
    color: ${textColor};
    padding: ${isMobile ? '16px 20px' : '20px 36px'};
    border-radius: ${isMobile ? '12px' : '15px'};
    font-weight: 600;
    font-size: ${isMobile ? '1rem' : '1.2rem'};
    line-height: 1.4;
    box-shadow: 0 6px 32px rgba(0, 0, 0, 0.18);
    border: 2px solid ${borderColor};
    opacity: 1;
    transition: opacity 0.5s ease;
    max-width: ${isMobile ? 'calc(100vw - 32px)' : '85vw'};
    text-align: center;
    word-wrap: break-word;
    overflow-wrap: break-word;
  `;

  document.body.appendChild(msgBlock);

  setTimeout(() => {
    msgBlock.style.opacity = '0';
    setTimeout(() => {
      msgBlock.remove();
    }, 500);
  }, 2000);
}

document.addEventListener('DOMContentLoaded', function() {
  const messageContainers = document.querySelectorAll('.alert.alert-success, .alert.alert-error, .alert.alert-warning, .alert.alert-info, .alert.alert-danger');

  messageContainers.forEach(function(alert) {
    const text = alert.textContent.trim();
    let type = 'success';

    if (alert.classList.contains('alert-danger') || alert.classList.contains('alert-error')) {
      type = 'error';
    } else if (alert.classList.contains('alert-warning')) {
      type = 'warning';
    } else if (alert.classList.contains('alert-info')) {
      type = 'info';
    }

    showMessage(text, type);

    alert.style.display = 'none';
  });
});
