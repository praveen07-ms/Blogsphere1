/* BlogSphere – comments (talks to the Django REST API: /api/posts/<id>/comments/ and /api/comments/<id>/) */
(function () {
  const root = document.getElementById('comments-app');
  if (!root) return;

  const postId = root.dataset.postId;
  const isAuth = root.dataset.auth === 'true';
  const listEl = document.getElementById('comment-list');
  const countEl = document.getElementById('comment-count');
  const feedback = document.getElementById('comment-feedback');
  const form = document.getElementById('comment-form');
  const textarea = document.getElementById('comment-content');
  const errorEl = document.getElementById('comment-error');
  const submitBtn = document.getElementById('comment-submit');
  const listUrl = `/api/posts/${postId}/comments/`;
  let pendingDeleteId = null;

  const csrfToken = () => (document.cookie.split('; ').find((r) => r.startsWith('csrftoken=')) || '').split('=')[1] || '';
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = (iso) => new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });

  async function api(url, method = 'GET', body = null) {
    const options = { method, credentials: 'same-origin', headers: { Accept: 'application/json' } };
    if (method !== 'GET') {
      options.headers['Content-Type'] = 'application/json';
      options.headers['X-CSRFToken'] = csrfToken(); // CSRF protection for AJAX
    }
    if (body) options.body = JSON.stringify(body);
    const response = await fetch(url, options);
    let data = null;
    if (response.status !== 204) { try { data = await response.json(); } catch (e) { data = null; } }
    if (!response.ok) { const err = new Error('Request failed'); err.status = response.status; err.data = data; throw err; }
    return data;
  }

  function errorText(err) {
    if (err.status === 403 || err.status === 401) return 'You need to be logged in as the author to do that.';
    if (err.status === 404) return 'That comment no longer exists.';
    const d = err.data;
    if (d && typeof d === 'object') {
      const parts = [];
      Object.values(d).forEach((v) => parts.push(Array.isArray(v) ? v.join(' ') : String(v)));
      if (parts.length) return parts.join(' ');
    }
    return 'Something went wrong. Please try again.';
  }

  function notify(message, type = 'success') {
    feedback.innerHTML = `<div class="alert alert-${type} alert-dismissible fade show py-2">${esc(message)}<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>`;
    setTimeout(() => { feedback.innerHTML = ''; }, 5000);
  }

  function avatar(c, size) {
    if (c.author_image) return `<img class="avatar" src="${esc(c.author_image)}" alt="${esc(c.author_name)}" style="width:${size}px;height:${size}px">`;
    return `<span class="avatar avatar-initial" style="width:${size}px;height:${size}px;font-size:${Math.round(size * 0.42)}px">${esc(c.author_name.charAt(0).toUpperCase())}</span>`;
  }

  function renderComment(c, isReply) {
    const actions = [];
    if (isAuth && !isReply) actions.push(`<button data-action="reply" data-id="${c.id}"><i class="bi bi-reply me-1"></i>Reply</button>`);
    if (c.can_edit) {
      actions.push(`<button data-action="edit" data-id="${c.id}"><i class="bi bi-pencil me-1"></i>Edit</button>`);
      actions.push(`<button class="danger" data-action="delete" data-id="${c.id}"><i class="bi bi-trash me-1"></i>Delete</button>`);
    }
    const replies = (c.replies || []).map((r) => renderComment(r, true)).join('');
    return `
      <div class="comment" id="comment-${c.id}" data-id="${c.id}">
        ${avatar(c, isReply ? 34 : 42)}
        <div class="comment-body">
          <div><a class="fw-semibold text-reset text-decoration-none" href="${esc(c.author_url)}">${esc(c.author_name)}</a>
            <span class="text-muted small ms-2">${esc(fmt(c.created_at))}${c.is_edited ? ' · edited' : ''}</span></div>
          <div class="comment-text">${esc(c.content)}</div>
          <div class="comment-actions">${actions.join('')}</div>
          <div class="comment-slot"></div>
          ${replies ? `<div class="replies">${replies}</div>` : ''}
        </div>
      </div>`;
  }

  async function load() {
    try {
      const comments = await api(listUrl);
      const total = comments.reduce((n, c) => n + 1 + (c.replies ? c.replies.length : 0), 0);
      countEl.textContent = total;
      listEl.innerHTML = comments.length
        ? comments.map((c) => renderComment(c, false)).join('')
        : '<div class="text-center text-muted py-4"><i class="bi bi-chat-square-text fs-2 d-block mb-2"></i>No comments yet. Be the first to share your thoughts!</div>';
    } catch (err) {
      listEl.innerHTML = '<div class="alert alert-danger">Could not load comments. <a href="#" id="retry-comments">Try again</a></div>';
      const retry = document.getElementById('retry-comments');
      if (retry) retry.addEventListener('click', (e) => { e.preventDefault(); load(); });
    }
  }

  function setBusy(btn, busy, label) {
    btn.disabled = busy;
    btn.innerHTML = busy ? '<span class="spinner-border spinner-border-sm me-2"></span>Saving…' : label;
  }

  // ----- Add a top-level comment -----
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      textarea.classList.remove('is-invalid');
      const content = textarea.value.trim();
      if (!content) { textarea.classList.add('is-invalid'); errorEl.textContent = 'Comment cannot be empty.'; return; }
      setBusy(submitBtn, true);
      try {
        await api(listUrl, 'POST', { content });
        textarea.value = '';
        await load();                 // success is shown only after the DB save succeeded
        notify('Your comment was posted.');
      } catch (err) {
        textarea.classList.add('is-invalid'); errorEl.textContent = errorText(err);
      } finally { setBusy(submitBtn, false, 'Post comment'); }
    });
  }

  // ----- Inline reply / edit forms -----
  function openInlineForm(commentEl, mode, initial) {
    closeInlineForms();
    const slot = commentEl.querySelector('.comment-slot');
    slot.innerHTML = `
      <div class="mt-2">
        <textarea class="form-control" rows="2" maxlength="2000" aria-label="${mode} comment">${esc(initial || '')}</textarea>
        <div class="invalid-feedback"></div>
        <div class="mt-2 d-flex gap-2">
          <button class="btn btn-gradient btn-sm" data-action="save-${mode}" data-id="${commentEl.dataset.id}">${mode === 'edit' ? 'Save' : 'Reply'}</button>
          <button class="btn btn-light btn-sm" data-action="cancel">Cancel</button>
        </div>
      </div>`;
    const ta = slot.querySelector('textarea');
    ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length);
  }
  function closeInlineForms() { listEl.querySelectorAll('.comment-slot').forEach((s) => (s.innerHTML = '')); }

  async function saveInline(btn, mode) {
    const slot = btn.closest('.comment-slot');
    const ta = slot.querySelector('textarea');
    const fb = slot.querySelector('.invalid-feedback');
    const content = ta.value.trim();
    ta.classList.remove('is-invalid');
    if (!content) { ta.classList.add('is-invalid'); fb.textContent = 'Comment cannot be empty.'; return; }
    const label = btn.textContent;
    setBusy(btn, true);
    try {
      if (mode === 'edit') await api(`/api/comments/${btn.dataset.id}/`, 'PATCH', { content });
      else await api(listUrl, 'POST', { content, parent: Number(btn.dataset.id) });
      await load();
      notify(mode === 'edit' ? 'Comment updated.' : 'Reply posted.');
    } catch (err) {
      ta.classList.add('is-invalid'); fb.textContent = errorText(err); setBusy(btn, false, label);
    }
  }

  // ----- Event delegation -----
  listEl.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-action]');
    if (!btn) return;
    const commentEl = btn.closest('.comment');
    switch (btn.dataset.action) {
      case 'reply': openInlineForm(commentEl, 'reply', ''); break;
      case 'edit': openInlineForm(commentEl, 'edit', commentEl.querySelector('.comment-text').textContent); break;
      case 'cancel': closeInlineForms(); break;
      case 'save-edit': saveInline(btn, 'edit'); break;
      case 'save-reply': saveInline(btn, 'reply'); break;
      case 'delete':
        pendingDeleteId = btn.dataset.id;
        bootstrap.Modal.getOrCreateInstance(document.getElementById('deleteCommentModal')).show();
        break;
    }
  });

  document.getElementById('confirm-delete-comment').addEventListener('click', async (e) => {
    if (!pendingDeleteId) return;
    const btn = e.currentTarget;
    btn.disabled = true;
    const modal = bootstrap.Modal.getOrCreateInstance(document.getElementById('deleteCommentModal'));
    try {
      await api(`/api/comments/${pendingDeleteId}/`, 'DELETE');
      modal.hide();
      await load();
      notify('Comment deleted.');
    } catch (err) {
      modal.hide(); notify(errorText(err), 'danger');
    } finally { btn.disabled = false; pendingDeleteId = null; }
  });

  load();
})();
