/**
 * Custom Admin Dashboard JavaScript
 * AJAX CRUD, DataTables, SweetAlert, Charts, Dark Mode, CKEditor
 */

document.addEventListener('DOMContentLoaded', function () {
    initDataTables();
    initAjaxForms();
    initDeleteButtons();
    initToggleReadButtons();
    initSidebarToggle();
    initDarkMode();
});

/* DataTables */
function initDataTables() {
    const table = document.getElementById('dataTable');
    if (table && typeof $ !== 'undefined' && $.fn.DataTable) {
        $(table).DataTable({
            pageLength: 10,
            order: [],
            language: { search: '', searchPlaceholder: 'Search...' },
            dom: '<"d-flex justify-content-between align-items-center mb-3"lf>rtip',
        });
    }
}

/* AJAX Form Submission */
function initAjaxForms() {
    document.querySelectorAll('.ajax-form').forEach(function (form) {
        form.addEventListener('submit', function (e) {
            e.preventDefault();
            submitForm(form);
        });
    });
}

function submitForm(form) {
    const btn = form.querySelector('[type="submit"]');
    const spinner = btn ? btn.querySelector('.spinner-border') : null;
    const submitText = btn ? btn.querySelector('.submit-text') : null;

    if (btn) btn.disabled = true;
    if (spinner) spinner.classList.remove('d-none');
    if (submitText) submitText.classList.add('d-none');

    clearFormErrors(form);

    const formData = new FormData(form);

    fetch(form.action || window.location.href, {
        method: form.method || 'POST',
        body: formData,
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
    })
        .then(function (res) { return res.json().then(function (data) { return { ok: res.ok, data: data }; }); })
        .then(function (result) {
            if (result.ok && result.data.success) {
                Swal.fire({
                    icon: 'success',
                    title: 'Success',
                    text: result.data.message,
                    timer: 2000,
                    showConfirmButton: false,
                }).then(function () {
                    const redirect = result.data.redirect || form.dataset.redirect;
                    if (redirect) window.location.href = redirect;
                    else if (form.id === 'galleryUploadForm') {
                        form.reset();
                        window.location.reload();
                    }
                });
            } else {
                showFormErrors(form, result.data.errors);
                Swal.fire({ icon: 'error', title: 'Error', text: result.data.message || 'Something went wrong.' });
            }
        })
        .catch(function () {
            Swal.fire({ icon: 'error', title: 'Error', text: 'Network error. Please try again.' });
        })
        .finally(function () {
            if (btn) btn.disabled = false;
            if (spinner) spinner.classList.add('d-none');
            if (submitText) submitText.classList.remove('d-none');
        });
}

function clearFormErrors(form) {
    form.querySelectorAll('.is-invalid').forEach(function (el) { el.classList.remove('is-invalid'); });
    form.querySelectorAll('.invalid-feedback').forEach(function (el) { el.remove(); });
}

function showFormErrors(form, errors) {
    if (!errors) return;
    if (typeof errors === 'string') {
        try { errors = JSON.parse(errors); } catch (e) { return; }
    }
    Object.keys(errors).forEach(function (field) {
        const input = form.querySelector('[name="' + field + '"]');
        if (input) {
            input.classList.add('is-invalid');
            const fb = document.createElement('div');
            fb.className = 'invalid-feedback';
            const msgs = Array.isArray(errors[field]) ? errors[field] : [errors[field]];
            fb.textContent = msgs.map(function (m) { return typeof m === 'object' ? m.message : m; }).join(', ');
            input.parentNode.appendChild(fb);
        }
    });
}

/* Delete with SweetAlert */
function initDeleteButtons() {
    document.querySelectorAll('.btn-delete').forEach(function (btn) {
        btn.addEventListener('click', function () {
            const url = btn.dataset.url;
            const name = btn.dataset.name || 'this item';

            Swal.fire({
                title: 'Are you sure?',
                text: 'Delete ' + name + '? This cannot be undone.',
                icon: 'warning',
                showCancelButton: true,
                confirmButtonColor: '#dc3545',
                confirmButtonText: 'Yes, delete it',
            }).then(function (result) {
                if (result.isConfirmed) {
                    const csrf = document.querySelector('[name=csrfmiddlewaretoken]');
                    const formData = new FormData();
                    if (csrf) formData.append('csrfmiddlewaretoken', csrf.value);

                    fetch(url, {
                        method: 'POST',
                        body: formData,
                        headers: { 'X-Requested-With': 'XMLHttpRequest' },
                    })
                        .then(function (res) { return res.json(); })
                        .then(function (data) {
                            if (data.success) {
                                Swal.fire({ icon: 'success', title: 'Deleted', text: data.message, timer: 1500, showConfirmButton: false });
                                const row = btn.closest('tr') || btn.closest('[data-id]');
                                if (row) row.remove();
                                else window.location.reload();
                            } else {
                                Swal.fire({ icon: 'error', title: 'Error', text: data.message });
                            }
                        });
                }
            });
        });
    });
}

/* Toggle Inquiry Read Status */
function initToggleReadButtons() {
    document.querySelectorAll('.btn-toggle-read').forEach(function (btn) {
        btn.addEventListener('click', function () {
            const url = btn.dataset.url;
            const csrf = document.querySelector('[name=csrfmiddlewaretoken]');
            const formData = new FormData();
            if (csrf) formData.append('csrfmiddlewaretoken', csrf.value);

            fetch(url, {
                method: 'POST',
                body: formData,
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
            })
                .then(function (res) { return res.json(); })
                .then(function (data) {
                    if (data.success) {
                        Swal.fire({ icon: 'success', title: 'Updated', text: data.message, timer: 1200, showConfirmButton: false });
                        window.location.reload();
                    }
                });
        });
    });
}

/* Sidebar Toggle (Mobile) */
function initSidebarToggle() {
    const toggle = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('adminSidebar');
    if (toggle && sidebar) {
        toggle.addEventListener('click', function () {
            sidebar.classList.toggle('show');
        });
    }
}

/* Dark Mode */
function initDarkMode() {
    const toggle = document.getElementById('darkModeToggle');
    const html = document.documentElement;
    const saved = localStorage.getItem('admin-theme') || 'light';
    html.setAttribute('data-bs-theme', saved);
    updateDarkModeIcon(saved);

    if (toggle) {
        toggle.addEventListener('click', function () {
            const current = html.getAttribute('data-bs-theme');
            const next = current === 'dark' ? 'light' : 'dark';
            html.setAttribute('data-bs-theme', next);
            localStorage.setItem('admin-theme', next);
            updateDarkModeIcon(next);
        });
    }
}

function updateDarkModeIcon(theme) {
    const toggle = document.getElementById('darkModeToggle');
    if (toggle) {
        toggle.innerHTML = theme === 'dark'
            ? '<i class="bi bi-sun"></i>'
            : '<i class="bi bi-moon-stars"></i>';
    }
}

/* Dashboard Charts */
function initDashboardCharts(data) {
    if (!data || typeof Chart === 'undefined') return;

    const inquiryCtx = document.getElementById('inquiryChart');
    if (inquiryCtx) {
        new Chart(inquiryCtx, {
            type: 'line',
            data: {
                labels: data.inquiry_labels.length ? data.inquiry_labels : ['No data'],
                datasets: [{
                    label: 'Inquiries',
                    data: data.inquiry_data.length ? data.inquiry_data : [0],
                    borderColor: '#0d6efd',
                    backgroundColor: 'rgba(13, 110, 253, 0.1)',
                    fill: true,
                    tension: 0.4,
                }],
            },
            options: { responsive: true, plugins: { legend: { display: false } } },
        });
    }

    const statusCtx = document.getElementById('statusChart');
    if (statusCtx) {
        new Chart(statusCtx, {
            type: 'doughnut',
            data: {
                labels: data.status_labels.length ? data.status_labels : ['No data'],
                datasets: [{
                    data: data.status_data.length ? data.status_data : [1],
                    backgroundColor: ['#ffc107', '#198754', '#0dcaf0'],
                }],
            },
            options: { responsive: true },
        });
    }
}

/* CKEditor */
function initCKEditor() {
    if (typeof CKEDITOR !== 'undefined') {
        document.querySelectorAll('.ckeditor').forEach(function (el) {
            CKEDITOR.replace(el);
        });
    }
}
