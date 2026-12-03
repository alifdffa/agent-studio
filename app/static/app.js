const jobsEl = document.getElementById('jobs');

document.querySelectorAll('[data-fill]').forEach(b =>
  b.addEventListener('click', () => {
    document.getElementById('scenario').value = b.dataset.fill;
  }));

document.getElementById('new-job').addEventListener('submit', async e => {
  e.preventDefault();
  const scenario = document.getElementById('scenario').value.trim();
  if (!scenario) return;
  await fetch('/api/jobs', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({scenario}),
  });
  document.getElementById('scenario').value = '';
  loadJobs();
});

const STAGE_NAMES = ['script', 'visuals', 'animation', 'voice', 'edit', 'qa'];

function stageRow(name, r) {
  if (!r) return `<li>${name}: <span class="muted">pending</span></li>`;
  const cls = r.status === 'done' || r.status === 'pass' || r.status === 'reused'
    ? 'ok' : (r.status === 'fail' ? 'bad' : 'warn');
  const note = r.note ? ` — ${escapeHtml(r.note)}` : '';
  return `<li>${name}: <span class="${cls}">${escapeHtml(r.status)}</span>${note}</li>`;
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c =>
    ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
}

function jobCard(j) {
  const stages = STAGE_NAMES.map(n => stageRow(n, j.stages && j.stages[n])).join('');
  const approve = j.status === 'qa_pass'
    ? `<button data-approve="${j.id}">✅ Approve (publish gate)</button>
       <button data-approve-no="${j.id}">↩️ Send back</button>`
    : '';
  const err = j.error ? `<p class="bad">Blocked: ${escapeHtml(j.error)}</p>` : '';
  return `<article class="job">
    <h3>${escapeHtml(j.scenario)}</h3>
    <p>Status: <b>${escapeHtml(j.status)}</b>${j.approved ? ' · approved' : ''}</p>
    ${err}<ul>${stages}</ul>${approve}
  </article>`;
}

async function loadJobs() {
  const res = await fetch('/api/jobs');
  const jobs = await res.json();
  jobsEl.innerHTML = jobs.length ? jobs.map(jobCard).join('') : '<p class="hint">No jobs yet.</p>';
  jobsEl.querySelectorAll('[data-approve]').forEach(b =>
    b.addEventListener('click', async () => {
      await fetch(`/api/jobs/${b.dataset.approve}/approve`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({approve: true}),
      });
      loadJobs();
    }));
  jobsEl.querySelectorAll('[data-approve-no]').forEach(b =>
    b.addEventListener('click', async () => {
      await fetch(`/api/jobs/${b.dataset.approveNo}/approve`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({approve: false}),
      });
      loadJobs();
    }));
}

loadJobs();
setInterval(loadJobs, 5000);
