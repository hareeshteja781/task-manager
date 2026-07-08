document.addEventListener('DOMContentLoaded', function () {
    const forms = document.querySelectorAll('form');
    const overlay = document.createElement('div');
    overlay.className = 'spinner-overlay';
    overlay.innerHTML = '<div class="spinner-border text-primary" role="status"></div>';
    document.body.appendChild(overlay);

    forms.forEach(function (form) {
        form.addEventListener('submit', function () {
            overlay.style.display = 'flex';
        });
    });
});
