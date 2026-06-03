document.addEventListener('DOMContentLoaded', function () {
  var html = document.documentElement;
  var a11yToggle = document.querySelector('[data-a11y-toggle]');
  var a11yToggleText = document.querySelector('[data-a11y-toggle-text]');
  var mobileToggle = document.querySelector('[data-mobile-toggle]');
  var mobileToggleText = document.querySelector('[data-mobile-toggle-text]');


  function applyMobilePreviewState(enabled) {
    html.classList.toggle('mobile-preview', enabled);
    html.dataset.mobilePreview = enabled ? 'on' : 'off';
    if (mobileToggle) {
      mobileToggle.classList.toggle('is-active', enabled);
      mobileToggle.setAttribute('aria-pressed', enabled ? 'true' : 'false');
    }
    if (mobileToggleText) {
      mobileToggleText.textContent = enabled ? 'Компьютер' : 'Телефон';
    }
  }

  function applyA11yState(enabled) {
    html.classList.toggle('a11y-enabled', enabled);
    html.dataset.a11y = enabled ? 'on' : 'off';
    if (a11yToggle) {
      a11yToggle.classList.toggle('is-active', enabled);
      a11yToggle.setAttribute('aria-pressed', enabled ? 'true' : 'false');
    }
    if (a11yToggleText) {
      a11yToggleText.textContent = enabled ? 'Обычная версия' : 'Версия';
    }
  }

  try {
    applyA11yState(localStorage.getItem('fitclub_a11y_enabled') === '1');
    applyMobilePreviewState(localStorage.getItem('fitclub_mobile_preview') === '1');
  } catch (error) {
    applyA11yState(false);
    applyMobilePreviewState(false);
  }

  if (a11yToggle) {
    a11yToggle.addEventListener('click', function () {
      var enabled = !(localStorage.getItem('fitclub_a11y_enabled') === '1');
      localStorage.setItem('fitclub_a11y_enabled', enabled ? '1' : '0');
      applyA11yState(enabled);
    });
  }

  if (mobileToggle) {
    mobileToggle.addEventListener('click', function () {
      var enabled = !(localStorage.getItem('fitclub_mobile_preview') === '1');
      localStorage.setItem('fitclub_mobile_preview', enabled ? '1' : '0');
      applyMobilePreviewState(enabled);
    });
  }

  document.querySelectorAll('[data-faq-item]').forEach(function (item) {
    var button = item.querySelector('[data-faq-trigger]');
    var body = item.querySelector('[data-faq-body]');
    if (!button || !body) return;
    button.addEventListener('click', function () {
      var opened = item.classList.toggle('is-open');
      body.style.maxHeight = opened ? body.scrollHeight + 'px' : '0px';
    });
  });

  var dashboard = document.querySelector('[data-dashboard-tabs]');
  if (dashboard) {
    var buttons = dashboard.querySelectorAll('[data-tab-button]');
    var panels = dashboard.querySelectorAll('[data-tab-panel]');
    var initial = dashboard.getAttribute('data-initial-tab') || 'bookings';

    function activate(tabName) {
      buttons.forEach(function (button) {
        button.classList.toggle('is-active', button.getAttribute('data-tab-button') === tabName);
      });
      panels.forEach(function (panel) {
        panel.hidden = panel.getAttribute('data-tab-panel') !== tabName;
      });
      var url = new URL(window.location.href);
      url.searchParams.set('tab', tabName);
      window.history.replaceState({}, '', url.toString());
    }

    buttons.forEach(function (button) {
      button.addEventListener('click', function () {
        activate(button.getAttribute('data-tab-button'));
      });
    });

    activate(initial);
  }

  document.querySelectorAll('[data-auto-submit-form]').forEach(function (form) {
    form.querySelectorAll('select').forEach(function (field) {
      field.addEventListener('change', function () {
        if (form.requestSubmit) {
          form.requestSubmit();
        } else {
          form.submit();
        }
      });
    });
  });
});
