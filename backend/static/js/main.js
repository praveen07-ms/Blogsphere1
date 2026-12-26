/* BlogSphere – shared UI behaviour */
document.addEventListener('DOMContentLoaded', () => {
  // Navbar shadow on scroll
  const nav = document.querySelector('.bs-navbar');
  const onScroll = () => nav && nav.classList.toggle('scrolled', window.scrollY > 8);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  // Auto-dismiss flash messages
  document.querySelectorAll('.alert-dismissible').forEach((el) => {
    setTimeout(() => bootstrap.Alert.getOrCreateInstance(el).close(), 6000);
  });

  // Image previews: <input data-preview="#imgId">
  document.querySelectorAll('input[type=file][data-preview]').forEach((input) => {
    input.addEventListener('change', () => {
      const target = document.querySelector(input.dataset.preview);
      const file = input.files && input.files[0];
      if (!target || !file) return;
      if (!file.type.startsWith('image/')) { input.value = ''; alert('Please choose an image file.'); return; }
      if (file.size > 5 * 1024 * 1024) { input.value = ''; alert('Image is too large (max 5 MB).'); return; }
      target.src = URL.createObjectURL(file);
      target.classList.remove('d-none');
      const fallback = document.getElementById('avatar-fallback');
      if (fallback) fallback.classList.add('d-none');
    });
  });

  // Live word counter: <textarea data-counter="#id">
  document.querySelectorAll('textarea[data-counter]').forEach((area) => {
    const out = document.querySelector(area.dataset.counter);
    const update = () => { const n = (area.value.trim().match(/\S+/g) || []).length; if (out) out.textContent = `${n} word${n === 1 ? '' : 's'}`; };
    area.addEventListener('input', update);
    update();
  });

  // Loading state on submit: <form data-loading>
  document.querySelectorAll('form[data-loading]').forEach((form) => {
    form.addEventListener('submit', (e) => {
      const btn = e.submitter || form.querySelector('button[type=submit]');
      if (!btn) return;
      // keep the clicked button's name/value in the request, then disable it
      if (btn.name) {
        const hidden = document.createElement('input');
        hidden.type = 'hidden'; hidden.name = btn.name; hidden.value = btn.value;
        form.appendChild(hidden);
      }
      setTimeout(() => {
        form.querySelectorAll('button[type=submit]').forEach((b) => (b.disabled = true));
        btn.insertAdjacentHTML('afterbegin', '<span class="spinner-border spinner-border-sm me-2"></span>');
      }, 0);
    });
  });

  // Copy-to-clipboard buttons: <button data-copy="text">
  document.querySelectorAll('[data-copy]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(btn.dataset.copy); btn.innerHTML = '<i class="bi bi-check2 me-1"></i>Copied!'; }
      catch (err) { btn.textContent = 'Copy failed'; }
    });
  });
});
