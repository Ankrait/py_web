// Основной JavaScript файл

// Дождемся загрузки DOM
document.addEventListener('DOMContentLoaded', function() {
    // Инициализация компонентов
    initTooltips();
    initSearchSuggestions();
    initLazyLoading();
    initPreloader();
    initAjaxForms();
});

// Инициализация тултипов Bootstrap
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Поиск с автодополнением
function initSearchSuggestions() {
    const searchInput = document.querySelector('input[name="query"]');
    if (!searchInput) return;

    let debounceTimer;
    let currentRequest = null;

    searchInput.addEventListener('input', function(e) {
        const query = e.target.value.trim();
        const suggestionsContainer = document.getElementById('search-suggestions');

        // Отменяем предыдущий запрос
        if (currentRequest) {
            currentRequest.abort();
        }

        clearTimeout(debounceTimer);

        if (query.length >= 2) {
            debounceTimer = setTimeout(() => {
                currentRequest = fetch(`/books/search-ajax/?q=${encodeURIComponent(query)}`);
                currentRequest
                    .then(response => response.json())
                    .then(data => {
                        displaySearchSuggestions(data.results, searchInput);
                    })
                    .catch(error => {
                        console.error('Ошибка поиска:', error);
                    });
            }, 300);
        } else {
            hideSearchSuggestions();
        }
    });

    // Скрываем предложения при клике вне поля
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.search-container')) {
            hideSearchSuggestions();
        }
    });
}

// Отображение предложений поиска
function displaySearchSuggestions(suggestions, inputElement) {
    hideSearchSuggestions();

    if (!suggestions || suggestions.length === 0) return;

    const container = document.createElement('div');
    container.id = 'search-suggestions';
    container.className = 'search-suggestions';

    suggestions.forEach(book => {
        const item = document.createElement('div');
        item.className = 'search-suggestion';
        item.innerHTML = `
            <div class="d-flex align-items-center">
                ${book.cover ? `<img src="${book.cover}" class="me-2" style="width: 40px; height: 60px; object-fit: cover;">` :
                  '<div class="me-2 bg-light d-flex align-items-center justify-content-center" style="width: 40px; height: 60px;"><i class="fas fa-book text-muted"></i></div>'}
                <div>
                    <div class="fw-bold">${book.title}</div>
                    <div class="text-muted small">${book.authors || ''}</div>
                </div>
            </div>
        `;

        item.addEventListener('click', function() {
            inputElement.value = book.title;
            hideSearchSuggestions();
            inputElement.form.submit();
        });

        container.appendChild(item);
    });

    // Добавляем контейнер после поля ввода
    inputElement.parentNode.style.position = 'relative';
    inputElement.parentNode.appendChild(container);
}

// Скрытие предложений поиска
function hideSearchSuggestions() {
    const container = document.getElementById('search-suggestions');
    if (container) {
        container.remove();
    }
}

// Ленивая загрузка изображений
function initLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');

    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });

    images.forEach(img => {
        imageObserver.observe(img);
    });
}

// Прелоадер
function initPreloader() {
    window.addEventListener('load', function() {
        const preloader = document.querySelector('.preloader');
        if (preloader) {
            preloader.style.display = 'none';
        }
    });
}

// AJAX формы
function initAjaxForms() {
    // Форма добавления в избранное
    document.querySelectorAll('.favorite-form').forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();

            const formData = new FormData(form);
            const url = form.action;
            const button = form.querySelector('button[type="submit"]');
            const originalText = button.innerHTML;

            // Показываем загрузку
            button.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
            button.disabled = true;

            fetch(url, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': getCookie('csrftoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'added') {
                    button.innerHTML = '<i class="fas fa-heart"></i>';
                    button.classList.remove('btn-outline-danger');
                    button.classList.add('btn-danger');
                } else if (data.status === 'removed') {
                    button.innerHTML = '<i class="far fa-heart"></i>';
                    button.classList.remove('btn-danger');
                    button.classList.add('btn-outline-danger');
                }
                showToast(data.message || 'Успешно!', 'success');
            })
            .catch(error => {
                console.error('Ошибка:', error);
                showToast('Произошла ошибка', 'danger');
            })
            .finally(() => {
                if (!data || data.status !== 'added') {
                    button.innerHTML = originalText;
                    button.disabled = false;
                }
            });
        });
    });
}

// Утилиты
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Показать уведомление (toast)
function showToast(message, type = 'info') {
    const toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
        const container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;

    document.querySelector('.toast-container').appendChild(toast);
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();

    toast.addEventListener('hidden.bs.toast', function() {
        toast.remove();
    });
}

// Подтверждение действия
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Форматирование даты
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString('ru-RU', options);
}

// Форматирование рейтинга
function formatRating(rating) {
    const fullStars = Math.floor(rating);
    const hasHalfStar = rating % 1 >= 0.5;
    let html = '';

    for (let i = 0; i < fullStars; i++) {
        html += '<i class="fas fa-star text-warning"></i>';
    }

    if (hasHalfStar) {
        html += '<i class="fas fa-star-half-alt text-warning"></i>';
    }

    const emptyStars = 5 - Math.ceil(rating);
    for (let i = 0; i < emptyStars; i++) {
        html += '<i class="far fa-star text-warning"></i>';
    }

    return html;
}

// Экспорт функций для использования в других файлах
window.app = {
    showToast,
    confirmAction,
    formatDate,
    formatRating,
    getCookie
};