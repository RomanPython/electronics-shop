document.addEventListener("DOMContentLoaded", function() {
    const updateCartUI = (data) => {
        const count = document.getElementById('cart-count-badge');
        if (count && typeof data.cart_total_items !== "undefined") {
            count.textContent = data.cart_total_items;
            count.style.display = data.cart_total_items === 0 ? 'none' : 'inline-block';
        }

        const totalSum = document.getElementById('cart-total-value');
        if (totalSum && typeof data.cart_total_sum !== "undefined") {
            totalSum.textContent = Math.floor(data.cart_total_sum);
        }

        const bottomNavBadge = document.querySelector('.bottom-nav-item[href*="cart"] .badge');
        if (bottomNavBadge && typeof data.cart_total_items !== "undefined") {
            bottomNavBadge.textContent = data.cart_total_items;
            bottomNavBadge.style.display = data.cart_total_items === 0 ? 'none' : 'flex';
        }

        const cartTotal = document.getElementById('cart-total');
        if (cartTotal && typeof data.cart_total_sum !== "undefined") {
            cartTotal.textContent = Math.floor(data.cart_total_sum);
        }
    };

    const updateQuantityButtons = (input, isDesktop) => {
        const productId = input.dataset.productId;
        const prefix = isDesktop ? 'desktop' : 'mobile';
        const minusBtn = document.querySelector(`.${prefix}-quantity-minus[data-product-id="${productId}"]`);
        const plusBtn = document.querySelector(`.${prefix}-quantity-plus[data-product-id="${productId}"]`);

        if (minusBtn && plusBtn) {
            const currentValue = parseInt(input.value) || 1;
            const maxValue = parseInt(input.max);

            minusBtn.disabled = currentValue <= 1;
            plusBtn.disabled = currentValue >= maxValue;
        }
    };

    document.querySelectorAll('.desktop-update-quantity, .mobile-update-quantity').forEach(input => {
        input.setAttribute('data-prev', input.value);
        const isDesktop = input.classList.contains('desktop-update-quantity');
        updateQuantityButtons(input, isDesktop);
    });


    document.querySelectorAll('.desktop-quantity-plus').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();

            const productId = this.dataset.productId;
            const input = document.querySelector(`.desktop-update-quantity[data-product-id="${productId}"]`);

            if (!input) return;

            const currentValue = parseInt(input.value) || 1;
            const maxValue = parseInt(input.max);

            if (currentValue < maxValue) {
                input.value = currentValue + 1;

                if (input.value == maxValue) {
                    showMessage(`Максимальное количество: ${maxValue}`, 'warning');
                }

                updateQuantityButtons(input, true);
                input.dispatchEvent(new Event('change'));
            } else {
                showMessage(`Нельзя добавить больше ${maxValue} шт.`, 'warning');
            }
        });
    });

    document.querySelectorAll('.desktop-quantity-minus').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();

            const productId = this.dataset.productId;
            const input = document.querySelector(`.desktop-update-quantity[data-product-id="${productId}"]`);

            if (!input) return;

            const currentValue = parseInt(input.value) || 1;

            if (currentValue > 1) {
                input.value = currentValue - 1;
                updateQuantityButtons(input, true);
                input.dispatchEvent(new Event('change'));
            }
        });
    });


    document.querySelectorAll('.mobile-quantity-plus').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();

            const productId = this.dataset.productId;
            const input = document.querySelector(`.mobile-update-quantity[data-product-id="${productId}"]`);

            if (!input) return;

            const currentValue = parseInt(input.value) || 1;
            const maxValue = parseInt(input.max);

            if (currentValue < maxValue) {
                input.value = currentValue + 1;

                if (input.value == maxValue) {
                    showMessage(`Максимальное количество: ${maxValue}`, 'warning');
                }

                updateQuantityButtons(input, false);
                input.dispatchEvent(new Event('change'));
            } else {
                showMessage(`Нельзя добавить больше ${maxValue} шт.`, 'warning');
            }
        });
    });

    // Мобильные кнопки -
    document.querySelectorAll('.mobile-quantity-minus').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();

            const productId = this.dataset.productId;
            const input = document.querySelector(`.mobile-update-quantity[data-product-id="${productId}"]`);

            if (!input) return;

            const currentValue = parseInt(input.value) || 1;

            if (currentValue > 1) {
                input.value = currentValue - 1;
                updateQuantityButtons(input, false);
                input.dispatchEvent(new Event('change'));
            }
        });
    });


    const handleQuantityChange = (input) => {
        const form = input.closest('form');
        if (!form) return;

        const productRow = input.closest('tr') || input.closest('.cart-item-mobile');
        const formData = new FormData(form);
        const isDesktop = input.classList.contains('desktop-update-quantity');

        fetch(form.action, {
            method: "POST",
            headers: {
                "X-Requested-With": "XMLHttpRequest",
                "X-CSRFToken": form.querySelector("[name=csrfmiddlewaretoken]").value
            },
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success === false) {
                showMessage(data.message || "Ошибка!", 'error');
                input.value = input.getAttribute('data-prev') || 1;
                updateQuantityButtons(input, isDesktop);
                return;
            }

            updateCartUI(data);

            if ("item_total" in data && productRow) {
                const itemTotalCell = productRow.querySelector('.item-total-cell, .cart-item-mobile-total');
                if (itemTotalCell) {
                    itemTotalCell.textContent = Math.floor(data.item_total) + ' ₽';
                }
            }

            if (data.message) {
                showMessage(data.message, 'success');
            }

            if (data.cart_total_items === 0) {
                window.location.reload();
            }

            input.setAttribute('data-prev', input.value);
            updateQuantityButtons(input, isDesktop);
        })
        .catch(error => {
            console.error('Ошибка:', error);
            showMessage('Произошла ошибка', 'error');
            input.value = input.getAttribute('data-prev') || 1;
            updateQuantityButtons(input, isDesktop);
        });
    };

    document.querySelectorAll('.desktop-update-quantity, .mobile-update-quantity').forEach(input => {
        input.addEventListener('change', function() {
            clearTimeout(this.debounceTimeout);
            this.debounceTimeout = setTimeout(() => {
                handleQuantityChange(this);
            }, 300);
        });
    });


    document.querySelectorAll('.remove-from-cart').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();

            const url = this.href;
            const productRow = this.closest('tr') || this.closest('.cart-item-mobile');

            this.style.color = '#dc3545';
            this.style.transform = 'scale(1.1)';

            const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]')?.value;
            if (!csrftoken) {
                console.error('CSRF токен не найден');
                showMessage('Ошибка: не найден токен безопасности', 'error');
                return;
            }

            fetch(url, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': csrftoken,
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                updateCartUI(data);

                if (data.message) {
                    showMessage(data.message, 'success');
                }

                if (productRow) {
                    productRow.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
                    productRow.style.opacity = '0';
                    productRow.style.transform = 'translateX(-20px)';

                    setTimeout(() => {
                        productRow.remove();
                        if (data.cart_total_items === 0) {
                            window.location.reload();
                        }
                    }, 300);
                } else if (data.cart_total_items === 0) {
                    window.location.reload();
                }
            })
            .catch(error => {
                console.error('Ошибка при удалении:', error);
                showMessage('Произошла ошибка при удалении товара', 'error');
                this.style.color = '';
                this.style.transform = '';
            });
        });
    });
});