// Site behaviour: mobile menu, remembering the language, contact form.
// All texts come from data- attributes generated from content/*.json,
// so this file contains no language-specific strings (NFR-08).
(function () {
  'use strict';

  // 1. Mobile menu (FR-08, AC-08)
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', String(!open));
      nav.classList.toggle('is-open', !open);
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && nav.classList.contains('is-open')) {
        toggle.setAttribute('aria-expanded', 'false');
        nav.classList.remove('is-open');
        toggle.focus();
      }
    });
  }

  // 2. Remember the chosen language for the root page (FR-11, AC-03)
  var langLinks = document.querySelectorAll('[data-lang]');
  for (var i = 0; i < langLinks.length; i++) {
    langLinks[i].addEventListener('click', function () {
      try { localStorage.setItem('lang', this.getAttribute('data-lang')); } catch (e) { /* storage blocked */ }
    });
  }

  // 3. Contact form: validate, then open the visitor's email app (FR-09, AC-06, AC-07)
  var form = document.getElementById('contact-form');
  if (!form) { return; }

  form.setAttribute('novalidate', ''); // use our translated messages instead of the browser's
  var fields = form.querySelectorAll('[data-min]');
  var status = form.querySelector('.form__status');

  function check(field) {
    var ok = field.value.trim().length >= Number(field.getAttribute('data-min'));
    var error = document.getElementById(field.id + '-error');
    field.setAttribute('aria-invalid', ok ? 'false' : 'true');
    error.textContent = ok ? '' : field.getAttribute('data-error');
    error.hidden = ok;
    return ok;
  }

  for (var j = 0; j < fields.length; j++) {
    fields[j].addEventListener('blur', function () {
      if (this.value !== '') { check(this); }
    });
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    status.textContent = '';

    var firstInvalid = null;
    for (var k = 0; k < fields.length; k++) {
      if (!check(fields[k]) && !firstInvalid) { firstInvalid = fields[k]; }
    }
    if (firstInvalid) { firstInvalid.focus(); return; }

    var name = form.elements.namedItem('name').value.trim();
    var message = form.elements.namedItem('message').value.trim();
    var body = message + '\n\n' + form.getAttribute('data-from') + ': ' + name;
    var url = 'mailto:' + form.getAttribute('data-email') +
      '?subject=' + encodeURIComponent(form.getAttribute('data-subject')) +
      '&body=' + encodeURIComponent(body);

    status.textContent = form.getAttribute('data-success');
    window.location.href = url;
  });
})();
