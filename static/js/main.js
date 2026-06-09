/**
 * Premier Builders — Premium UI JavaScript
 * Carousel, Swiper, AOS, Counters, Filters, Lightbox, Sticky Header
 */

document.addEventListener('DOMContentLoaded', function () {
    initAOS();
    initStickyHeader();
    initCounters();
    initFeaturedSwiper();
    initTestimonialSwiper();
    initProjectFilters();
    initLightbox();
    initAjaxForms();
    initFilterAutoSubmit();
    initMegaMenu();
});

/* Mega menu — desktop hover, mobile tap */
function initMegaMenu() {
    document.querySelectorAll('.mega-dropdown').forEach(function (dropdown) {
        dropdown.addEventListener('mouseenter', function () {
            if (!window.matchMedia('(min-width: 992px)').matches) return;
            var toggle = dropdown.querySelector('.dropdown-toggle');
            var menu = dropdown.querySelector('.dropdown-menu');
            if (toggle && menu) {
                toggle.classList.add('show');
                menu.classList.add('show');
                toggle.setAttribute('aria-expanded', 'true');
            }
        });
        dropdown.addEventListener('mouseleave', function () {
            if (!window.matchMedia('(min-width: 992px)').matches) return;
            var toggle = dropdown.querySelector('.dropdown-toggle');
            var menu = dropdown.querySelector('.dropdown-menu');
            if (toggle && menu) {
                toggle.classList.remove('show');
                menu.classList.remove('show');
                toggle.setAttribute('aria-expanded', 'false');
            }
        });
    });
}

/* AOS Scroll Animations */
function initAOS() {
    if (typeof AOS !== 'undefined') {
        AOS.init({ duration: 800, easing: 'ease-out-cubic', once: true, offset: 60 });
    }
}

/* Sticky Glass Header */
function initStickyHeader() {
    const header = document.getElementById('siteHeader');
    if (!header) return;
    window.addEventListener('scroll', function () {
        header.classList.toggle('scrolled', window.scrollY > 60);
    }, { passive: true });
}

/* Animated Counters */
function initCounters() {
    const counters = document.querySelectorAll('.stat-num');
    if (!counters.length) return;

    const animate = function (el) {
        const target = parseInt(el.getAttribute('data-count'), 10) || 0;
        const duration = 2200;
        const start = performance.now();

        const step = function (now) {
            const progress = Math.min((now - start) / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            el.textContent = Math.floor(eased * target) + '+';
            if (progress < 1) requestAnimationFrame(step);
            else el.textContent = target + '+';
        };
        requestAnimationFrame(step);
    };

    const observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (entry.isIntersecting && !entry.target.classList.contains('counted')) {
                entry.target.classList.add('counted');
                animate(entry.target);
            }
        });
    }, { threshold: 0.4 });

    counters.forEach(function (c) { observer.observe(c); });
}

/* Featured Projects Swiper */
function initFeaturedSwiper() {
    if (typeof Swiper === 'undefined') return;
    const el = document.querySelector('.featuredSwiper');
    if (!el) return;

    new Swiper('.featuredSwiper', {
        slidesPerView: 1,
        spaceBetween: 20,
        loop: true,
        autoplay: { delay: 3500, disableOnInteraction: false },
        navigation: { nextEl: '.featured-next', prevEl: '.featured-prev' },
        breakpoints: {
            576: { slidesPerView: 1.5 },
            768: { slidesPerView: 2 },
            1200: { slidesPerView: 2.2 },
        },
    });
}

/* Testimonials Swiper */
function initTestimonialSwiper() {
    if (typeof Swiper === 'undefined') return;
    const el = document.querySelector('.testimonialSwiper');
    if (!el) return;

    new Swiper('.testimonialSwiper', {
        slidesPerView: 1,
        spaceBetween: 24,
        loop: true,
        autoplay: { delay: 4500, disableOnInteraction: false },
        pagination: { el: '.testimonialSwiper .swiper-pagination', clickable: true },
        breakpoints: {
            768: { slidesPerView: 2 },
            1200: { slidesPerView: 3 },
        },
    });
}

/* Project Filter Pills — All, Residential, Commercial, Ongoing, Completed */
function initProjectFilters() {
    const pills = document.querySelectorAll('#primaryFilters .filter-pill');
    const items = document.querySelectorAll('.project-item');

    if (!pills.length || !items.length) return;

    const residentialTypes = ['apartment', 'villa', 'plot'];
    const commercialTypes = ['commercial', 'mixed'];

    function isResidential(type) { return residentialTypes.includes(type); }
    function isCommercial(type) { return commercialTypes.includes(type); }

    function applyFilters(filter) {
        items.forEach(function (item, i) {
            const type = item.getAttribute('data-type');
            const status = item.getAttribute('data-status');
            let show = true;

            if (filter === 'residential' && !isResidential(type)) show = false;
            else if (filter === 'commercial' && !isCommercial(type)) show = false;
            else if (filter === 'ongoing' && status !== 'ongoing') show = false;
            else if (filter === 'completed' && status !== 'completed') show = false;

            item.classList.toggle('hidden', !show);
            if (show) {
                item.style.animation = 'none';
                item.offsetHeight;
                item.style.animation = 'fadeInUp 0.5s ease ' + (i * 0.05) + 's both';
            }
        });
    }

    pills.forEach(function (pill) {
        pill.addEventListener('click', function () {
            pills.forEach(function (p) { p.classList.remove('active'); });
            pill.classList.add('active');
            applyFilters(pill.getAttribute('data-filter'));
        });
    });
}

/* GLightbox Gallery */
function initLightbox() {
    if (typeof GLightbox !== 'undefined') {
        GLightbox({
            selector: '.glightbox',
            touchNavigation: true,
            loop: true,
            zoomable: true,
        });
    }
}

/* AJAX Forms */
function initAjaxForms() {
    document.querySelectorAll('form[data-ajax="true"]').forEach(function (form) {
        form.addEventListener('submit', function (e) {
            e.preventDefault();
            submitAjaxForm(form);
        });
    });
}

function submitAjaxForm(form) {
    const btn = form.querySelector('[type="submit"]');
    const txt = btn ? btn.querySelector('.submit-text') : null;
    const spin = btn ? btn.querySelector('.spinner-border') : null;
    const alert = form.querySelector('.alert') || document.getElementById('generalInquiryAlert');

    if (btn) btn.disabled = true;
    if (txt) txt.classList.add('d-none');
    if (spin) spin.classList.remove('d-none');

    fetch(form.action, {
        method: 'POST',
        body: new FormData(form),
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
    })
        .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, data: d }; }); })
        .then(function (res) {
            if (alert) {
                alert.classList.remove('d-none', 'alert-success', 'alert-danger');
                if (res.ok && res.data.success) {
                    alert.textContent = res.data.message;
                    alert.classList.add('alert-success');
                    form.reset();
                } else {
                    alert.textContent = res.data.message || 'Please check your input.';
                    alert.classList.add('alert-danger');
                }
            }
        })
        .catch(function () {
            if (alert) { alert.textContent = 'Network error.'; alert.classList.remove('d-none'); alert.classList.add('alert-danger'); }
        })
        .finally(function () {
            if (btn) btn.disabled = false;
            if (txt) txt.classList.remove('d-none');
            if (spin) spin.classList.add('d-none');
        });
}

function initFilterAutoSubmit() {
    const f = document.getElementById('filterForm');
    if (!f) return;
    f.querySelectorAll('select').forEach(function (s) {
        s.addEventListener('change', function () { f.submit(); });
    });
}

/* FadeInUp keyframe injected */
(function () {
    const s = document.createElement('style');
    s.textContent = '@keyframes fadeInUp{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:translateY(0)}}';
    document.head.appendChild(s);
})();
