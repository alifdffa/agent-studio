// Agent Studio demo screencast driver (Node 24, built-in WebSocket + fetch).
// Drives chrome-headless-shell over CDP: loads the app, types a scenario,
// runs the pipeline, waits for QA pass, clicks Approve. Captures JPEG frames
// at 4 fps into OUT_DIR/frame-%05d.jpg for ffmpeg assembly.
const fs = require('fs');
const path = require('path');

const CHROME_WS_LIST = 'http://127.0.0.1:9222/json/list';
const APP_URL = 'http://localhost:8000/';
const API = 'http://localhost:8000/api/jobs';
const OUT_DIR = process.argv[2] || '/home/hatch/workspace/kiroween/agent-studio/demo/.frames';
const SCENARIO = 'What if humans never discovered fire?';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function getPageTarget() {
  for (let i = 0; i < 30; i++) {
    try {
      const res = await fetch(CHROME_WS_LIST);
      const list = await res.json();
      const page = list.find((t) => t.type === 'page');
      if (page) return page;
    } catch (e) { /* chrome not up yet */ }
    await sleep(1000);
  }
  throw new Error('no page target found');
}

async function main() {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const target = await getPageTarget();
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

  let id = 0;
  const pending = new Map();
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
    }
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const mid = ++id;
    pending.set(mid, (msg) => (msg.error ? reject(new Error(JSON.stringify(msg.error))) : resolve(msg.result)));
    ws.send(JSON.stringify({ id: mid, method, params }));
    setTimeout(() => { if (pending.has(mid)) { pending.delete(mid); reject(new Error('timeout ' + method)); } }, 30000);
  });
  const evalJs = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error('eval failed: ' + JSON.stringify(r.exceptionDetails));
    return r.result && r.result.value;
  };

  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: APP_URL });
  await sleep(2500);

  // ---- frame capture loop (4 fps) ----
  let frame = 0;
  let capturing = true;
  let lastShot = Promise.resolve();
  const shotLoop = (async () => {
    while (capturing) {
      const n = ++frame;
      try {
        const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 70 });
        fs.writeFileSync(path.join(OUT_DIR, `frame-${String(n).padStart(5, '0')}.jpg`), Buffer.from(shot.data, 'base64'));
      } catch (e) { console.error('shot failed', e.message); }
      await sleep(250);
    }
  })();

  // ---- drive the UI ----
  console.log('typing scenario...');
  await evalJs(`(async () => {
    const el = document.querySelector('#scenario');
    el.focus();
    const text = ${JSON.stringify(SCENARIO)};
    for (const ch of text) { el.value += ch; el.dispatchEvent(new Event('input', {bubbles: true})); await new Promise(r => setTimeout(r, 110)); }
    return el.value;
  })()`);
  await sleep(1200);
  console.log('submitting...');
  await evalJs(`document.querySelector('#new-job button[type=submit]').click(); 'ok'`);
  // Scroll the Jobs section into view so the pipeline is visible on camera.
  await sleep(800);
  await evalJs(`document.querySelector('#jobs').scrollIntoView({block: 'start'}); 'scrolled'`);
  const t0 = Date.now();

  // ---- poll job status until qa_pass ----
  let jobId = null;
  let lastStatus = '';
  while (true) {
    await sleep(2000);
    const jobs = await (await fetch(API)).json();
    const job = jobs.find((j) => j.scenario === SCENARIO && j.id !== '7fcdd4c2') || jobs[0];
    if (!job) continue;
    if (!jobId) { jobId = job.id; console.log('job id:', jobId); }
    const stages = ['script', 'visuals', 'animation', 'voice', 'edit', 'qa']
      .map((s) => `${s}:${job.stages && job.stages[s] ? job.stages[s].status : '-'}`).join(' ');
    const status = `${job.status} [${stages}]`;
    if (status !== lastStatus) { console.log(`t+${Math.round((Date.now() - t0) / 1000)}s ${status}`); lastStatus = status; }
    if (job.status === 'qa_pass' || job.status === 'qa_fail' || job.status === 'blocked' || job.status === 'error') {
      console.log('final status:', job.status);
      break;
    }
    if (Date.now() - t0 > 20 * 60 * 1000) { console.log('TIMEOUT waiting for job'); break; }
  }

  // ---- approve in the UI (button appears on the next 5s UI refresh) ----
  // Make sure the job card is in view first.
  await evalJs(`(() => { const el = document.querySelector('#jobs .job'); if (el) el.scrollIntoView({block: 'center'}); return 'ok'; })()`);
  await sleep(2000);
  if (jobId) {
    let clicked = 'no-button';
    for (let i = 0; i < 12; i++) {
      clicked = await evalJs(`(() => { const b = document.querySelector('[data-approve="${jobId}"]'); if (!b) return 'no-button'; b.click(); return 'clicked'; })()`);
      if (clicked === 'clicked') break;
      await sleep(1000);
    }
    console.log('approve:', clicked);
    await sleep(3000);
    const st = await evalJs(`(async () => { const r = await fetch('/api/jobs/${jobId}'); const j = await r.json(); return j.status + ' approved=' + j.approved; })()`);
    console.log('job after approve:', st);
  }
  await sleep(2000);
  capturing = false;
  await shotLoop;
  ws.close();
  console.log('frames captured:', frame, '->', OUT_DIR);
}

main().catch((e) => { console.error('FATAL', e); process.exit(1); });
