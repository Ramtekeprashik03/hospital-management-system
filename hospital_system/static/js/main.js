// MediCare HMS — vanilla JS (no framework)

document.addEventListener('DOMContentLoaded', function () {

    // ---- Mobile navbar toggle ----
    var toggler = document.querySelector('.navbar-toggler');
    var collapseMenu = document.getElementById('navMenu');
    if (toggler && collapseMenu) {
        toggler.addEventListener('click', function () {
            collapseMenu.classList.toggle('show');
        });
    }

    // ---- Dismissible alerts ----
    document.querySelectorAll('.alert .btn-close').forEach(function (btn) {
        btn.addEventListener('click', function () {
            var alertBox = btn.closest('.alert');
            if (!alertBox) return;
            alertBox.classList.add('fade-out');
            setTimeout(function () { alertBox.remove(); }, 300);
        });
    });

    // Auto-hide success/info alerts after 5 seconds
    document.querySelectorAll('.alert-success, .alert-info').forEach(function (alertBox) {
        setTimeout(function () {
            alertBox.classList.add('fade-out');
            setTimeout(function () { alertBox.remove(); }, 300);
        }, 5000);
    });

    // ---- Simple client-side validation feedback (nice-to-have) ----
    document.querySelectorAll('form').forEach(function (form) {
        form.addEventListener('submit', function () {
            var submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.dataset.originalText = submitBtn.textContent;
                submitBtn.textContent = 'Please wait...';
                // Re-enable shortly after in case of validation errors reloading the page
                setTimeout(function () { submitBtn.disabled = false; }, 4000);
            }
        });
    });
});
