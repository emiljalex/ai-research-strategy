import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createReadStream } from 'node:fs';
import { mkdir, mkdtemp, readFile, rm, stat, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { dirname, extname, join, resolve, sep } from 'node:path';
import { setTimeout as pause } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const { values } = parseArgs({
  options: {
    chrome: { type: 'string', default: process.env.CHROME_BIN ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' },
    dist: { type: 'string', default: join(root, 'dist') },
    url: { type: 'string' },
    screenshots: { type: 'string' },
  },
});
const manifest = JSON.parse(await readFile(join(root, 'research-skills/catalog/website-integration.json'), 'utf8'));
const types = {
  '.html': 'text/html; charset=utf-8', '.js': 'application/javascript',
  '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.webp': 'image/webp', '.woff2': 'font/woff2',
  '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
};

async function localSite(dist) {
  const folder = resolve(dist);
  assert((await stat(join(folder, 'index.html'))).isFile(), 'Build RC03 into dist before running browser checks');
  const server = createServer(async (request, response) => {
    try {
      const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
      let file = resolve(folder, '.' + pathname);
      if (file !== folder && !file.startsWith(folder + sep)) {
        response.writeHead(403).end();
        return;
      }
      if ((await stat(file)).isDirectory()) file = join(file, 'index.html');
      response.writeHead(200, { 'Content-Type': types[extname(file)] ?? 'application/octet-stream' });
      createReadStream(file).pipe(response);
    } catch {
      response.writeHead(404).end();
    }
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  return server;
}

function connectChrome(chrome, profile) {
  const child = spawn(chrome, [
    '--headless=new', '--no-first-run', '--no-default-browser-check',
    '--disable-background-networking', '--disable-component-update', '--disable-extensions',
    '--disable-sync', '--remote-debugging-pipe', `--user-data-dir=${profile}`,
    'about:blank',
  ], { stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'] });
  let buffer = '';
  let stderr = '';
  let requestId = 0;
  let sessionId;
  const pending = new Map();
  const events = [];

  function rejectPending(error) {
    for (const callback of pending.values()) callback.reject(error);
    pending.clear();
  }

  child.stderr.setEncoding('utf8').on('data', part => { stderr = (stderr + part).slice(-2000); });
  const closed = new Promise(done => child.once('close', done));
  child.on('error', rejectPending);
  child.on('exit', (code, signal) => rejectPending(new Error(`Chrome exited (${code ?? signal}): ${stderr}`)));
  child.stdio[3].on('error', rejectPending);
  child.stdio[4].setEncoding('utf8').on('data', part => {
    buffer += part;
    let index;
    while ((index = buffer.indexOf('\0')) >= 0) {
      const value = JSON.parse(buffer.slice(0, index));
      buffer = buffer.slice(index + 1);
      if (!value.id) {
        events.push(value);
        continue;
      }
      const callback = pending.get(value.id);
      pending.delete(value.id);
      if (value.error) callback?.reject(new Error(value.error.message));
      else callback?.resolve(value.result);
    }
  });

  function command(method, params = {}, scoped = true) {
    const id = ++requestId;
    return new Promise((resolveCommand, rejectCommand) => {
      const timer = setTimeout(() => {
        pending.delete(id);
        rejectCommand(new Error(`Chrome command timed out: ${method}\n${stderr}`));
      }, 12000);
      const finish = fn => value => { clearTimeout(timer); fn(value); };
      pending.set(id, { resolve: finish(resolveCommand), reject: finish(rejectCommand) });
      child.stdio[3].write(JSON.stringify({
        id, method, params, ...(scoped && sessionId ? { sessionId } : {}),
      }) + '\0');
    });
  }

  async function setup() {
    const { targetId } = await command('Target.createTarget', { url: 'about:blank' }, false);
    ({ sessionId } = await command('Target.attachToTarget', { targetId, flatten: true }, false));
    await Promise.all(['Page.enable', 'Runtime.enable', 'Network.enable'].map(domain => command(domain)));
    await command('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  }

  async function evaluate(probe, argument) {
    const result = await command('Runtime.evaluate', {
      expression: `(${probe})(${JSON.stringify(argument)})`,
      returnByValue: true,
      awaitPromise: true,
    });
    if (result.exceptionDetails) {
      throw new Error(result.exceptionDetails.exception?.description ?? result.exceptionDetails.text);
    }
    return result.result?.value;
  }

  async function close() {
    if (child.exitCode === null && child.signalCode === null) {
      child.kill('SIGTERM');
      await Promise.race([closed, pause(2000)]);
      if (child.exitCode === null && child.signalCode === null) {
        child.kill('SIGKILL');
        await closed;
      }
    }
  }
  return { command, evaluate, setup, events, close };
}

const server = values.url ? null : await localSite(values.dist);
const origin = values.url ? new URL(values.url).origin : `http://127.0.0.1:${server.address().port}`;
const scratch = await mkdtemp(join(tmpdir(), 'airestra-rc03-browser-'));
const browser = connectChrome(values.chrome, join(scratch, 'profile'));

async function waitFor(probe, argument, label) {
  for (let attempt = 0; attempt < 50; attempt++) {
    try {
      const result = await browser.evaluate(probe, argument);
      if (result) return result;
    } catch (error) {
      if (!/context|navigat/i.test(error.message)) throw error;
    }
    await pause(60);
  }
  throw new Error(`Timed out waiting for ${label}`);
}

async function go(route, heading) {
  const args = { url: new URL(route, origin).href };
  assert.equal((await browser.command('Page.navigate', args)).errorText, undefined, route);
  return waitFor(expected => {
    const h = document.querySelector('#app h1');
    return h && h.textContent.trim().toLowerCase().includes(expected.toLowerCase()) && h.textContent.trim();
  }, heading, route);
}

async function click(selector) {
  await browser.evaluate(sel => {
    const element = document.querySelector(sel);
    if (!element) throw new Error(`Missing interaction target: ${sel}`);
    element.click();
  }, selector);
}

async function fill(selector, value) {
  await browser.evaluate(({ selector, value }) => {
    const element = document.querySelector(selector);
    if (!element) throw new Error(`Missing field: ${selector}`);
    element.value = value;
    element.dispatchEvent(new Event('input', { bubbles: true }));
  }, { selector, value });
}

async function setViewport(width) {
  const mobile = width < 720;
  await browser.command('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile });
  await browser.command('Emulation.setTouchEmulationEnabled', { enabled: mobile });
}

async function key(key, code, windowsVirtualKeyCode) {
  await browser.command('Input.dispatchKeyEvent', { type: 'keyDown', key, code, windowsVirtualKeyCode });
  await browser.command('Input.dispatchKeyEvent', { type: 'keyUp', key, code, windowsVirtualKeyCode });
}

async function touch(selector) {
  const location = await browser.evaluate(sel => {
    const target = document.querySelector(sel);
    if (!target) throw new Error(`Missing touch target: ${sel}`);
    target.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' });
    const box = target.getBoundingClientRect();
    return { x: box.left + box.width / 2, y: box.top + box.height / 2 };
  }, selector);
  await browser.command('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [location] });
  await browser.command('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
}

async function screenshot(name) {
  if (!values.screenshots) return;
  await mkdir(values.screenshots, { recursive: true });
  const { data } = await browser.command('Page.captureScreenshot', { format: 'png' });
  await writeFile(join(values.screenshots, name + '.png'), Buffer.from(data, 'base64'));
}

async function verifyDownload(selector, filename, check) {
  const folder = join(scratch, 'downloads');
  await mkdir(folder, { recursive: true });
  await browser.command('Browser.setDownloadBehavior', { behavior: 'allow', downloadPath: folder }, false);
  await click(selector);
  for (let attempt = 0; attempt < 50; attempt++) {
    try {
      assert(check(await readFile(join(folder, filename))), filename);
      return;
    } catch (error) {
      if (error.code !== 'ENOENT') throw error;
    }
    await pause(60);
  }
  assert.fail(`Download did not complete: ${filename}`);
}

async function navigation() {
  await go('/', 'How research is changing');
  const home = await browser.evaluate(() => ({
    primary: [...document.querySelectorAll('.s-head .s-nav a')].map(a => a.textContent.trim()),
    footer: document.querySelector('.f-note')?.textContent.trim(),
    featured: HOME_TOOLS,
    preview: !!document.querySelector('.x-ver, .x-bar'),
    bulk: [...document.querySelectorAll('a,button')].some(a => /download (?:all|full|the complete) (?:skills|library)/i.test(a.textContent.trim())),
  }));
  assert.deepEqual(home.primary, ['Craft', 'Systems', 'Influence', 'Skills', 'Tools', 'Perspectives']);
  assert.equal(home.footer, 'Updated Q4, 2026');
  assert(home.featured.includes('dscout') && home.featured.includes('marvin'));
  assert(!home.featured.some(id => ['chatgpt', 'claude'].includes(id)));
  assert(!home.preview && !home.bulk, 'Unexpected exploration control or bulk-download button');
  await key('Tab', 'Tab', 9);
  assert(await browser.evaluate(() => document.activeElement.matches('.site-skip')), 'Skip link is not the first keyboard target');
  await key('Enter', 'Enter', 13);
  assert(await browser.evaluate(() => document.activeElement.matches('#app')), 'Skip link did not focus main');
  await click('.s-nav a[href="#craft"]');
  await waitFor(() => location.hash === '#craft' && document.querySelector('#app h1')?.textContent.includes('Craft'), null, 'Craft navigation');
  await click('.s-nav a[href="#systems"]');
  await waitFor(() => location.hash === '#systems' && document.querySelector('#app h1')?.textContent.includes('Systems'), null, 'Systems navigation');
  await browser.evaluate(() => history.back());
  await waitFor(() => location.hash === '#craft' && document.querySelector('#app h1')?.textContent.includes('Craft'), null, 'browser back');
  await browser.evaluate(() => history.forward());
  await waitFor(() => location.hash === '#systems' && document.querySelector('#app h1')?.textContent.includes('Systems'), null, 'browser forward');

  await go('/#perspectives', 'Perspectives');
  const articles = await browser.evaluate(() => [...document.querySelectorAll('.essay-index a[href^="#article/"]')].map(a => a.hash));
  assert.equal(articles.length, 11);
  assert(await browser.evaluate(() => [...document.querySelectorAll('.essay-index .meta')]
    .every(meta => !/\b(?:draft|original|final|approved|published)\b/i.test(meta.textContent))));
  assert.equal(new Set(articles).size, articles.length, 'Perspective cards share a single article');
  const titles = [];
  for (const hash of articles) {
    await browser.evaluate(value => { location.hash = value; }, hash);
    titles.push(await waitFor(() => {
      const h = document.querySelector('#app article h1');
      return h?.textContent.trim();
    }, null, hash));
    assert(await browser.evaluate(() => !document.querySelector('.article-status') &&
      !!document.querySelector('#app article .prose p')?.textContent.trim()), hash);
  }
  assert.equal(new Set(titles).size, articles.length);
  const last = articles.at(-1);
  await go('/' + last, titles.at(-1));
  await browser.command('Page.reload');
  await waitFor(expected => document.querySelector('#app article h1')?.textContent.trim() === expected, titles.at(-1), 'article refresh');

  await go('/', 'How research is changing');
  await click('[data-panel="wflist"]');
  assert.match(await browser.evaluate(() => document.querySelector('#dr-h')?.textContent), /workflow/i);
  await click('#drawer [data-panel^="wf:"]');
  assert(await browser.evaluate(() => document.querySelectorAll('#drawer .dr-steps li').length > 1));
  assert.equal(await browser.evaluate(() => {
    const parser = new DOMParser();
    return WORKFLOWS.filter(w => {
      const panel = parser.parseFromString(PANELS.wf(w.id), 'text/html');
      return panel.querySelector('#dr-h')?.textContent.trim() === w.t &&
        panel.querySelectorAll('.dr-steps li').length === w.s.length &&
        [...panel.querySelectorAll('.dr-steps li .wf-hu')].every(check => check.textContent.trim());
    }).length;
  }), 7);
  console.log(`Navigation, history, refresh, workflows and ${articles.length} separate perspectives passed.`);
}

async function skills() {
  await go('/skills/', 'Research Skills Library');
  const report = await browser.evaluate(expected => {
    const parser = new DOMParser();
    const actual = new Map(ATLAS_SKILLS.map(row => [row[0], row]));
    const failures = [];
    for (const record of expected) {
      const row = actual.get(record.id);
      const availableAs = record.download ? 'Downloadable prototype' : 'Specification';
      if (!row || row[1] !== record.name || row[3] !== availableAs) failures.push(`${record.id} identity or availability`);
      const panel = parser.parseFromString(PANELS.skill(record.id), 'text/html');
      const links = Array.from(panel.querySelectorAll('a[href]'), element => element.getAttribute('href'));
      const specification = `/assets/rc03/skills/${record.id}.md`;
      const specLink = [...panel.querySelectorAll('a[download]')].find(link => link.getAttribute('href') === specification);
      if (!specLink) {
        failures.push(`${record.id} specification download`);
      }
      if (record.download) {
        if (![record.download.url, record.example_url, record.source_url].every(link => links.includes(link))) {
          failures.push(`${record.id} download, example or source`);
        }
        if (links.some(link => link.startsWith('data:application/zip'))) failures.push(`${record.id} stale embedded skill archive`);
      } else if (links.some(link => link.includes('/releases/download/'))) failures.push(`${record.id} supplied an implementation`);
    }
    return { count: actual.size, packaged: N_BUILT, filters: document.querySelectorAll('.sa-list .skc').length,
      bulk: [...document.querySelectorAll('a,button')].some(a => /download (?:all|full|the complete) (?:skills|library)/i.test(a.textContent.trim())),
      failures };
  }, manifest.skills.map(({ id, name, source_url, download, example_url }) =>
    ({ id, name, source_url, download, example_url })));
  assert.deepEqual(report, { count: 76, packaged: 36, filters: 76, bulk: false, failures: [] });
  await click('[data-avail="1"]');
  assert.equal(await browser.evaluate(() => document.querySelectorAll('.sa-list .skc').length), 36);
  await fill('[data-skq]', 'R070');
  assert.equal(await browser.evaluate(() => document.querySelectorAll('.sa-list .skc').length), 1);
  await click('.sa-list [data-panel="skill:R070"]');
  assert.equal(await browser.evaluate(() => document.querySelector('#dr-h')?.textContent.trim()),
    manifest.skills.find(skill => skill.id === 'R070').name);
  const panelLinks = await browser.evaluate(() => [...document.querySelectorAll('#drawer [data-panel^="skill:"]')].length);
  assert(panelLinks > 0, 'Related skills are missing');
  await click('#drawer .dr-x');
  await fill('[data-skq]', '');
  await click('[data-avail="2"]');
  assert.equal(await browser.evaluate(() => document.querySelectorAll('.sa-list .skc').length), 40);
  await click('.s-search');
  assert(await browser.evaluate(() => document.activeElement.matches('#search input')), 'Search did not receive focus');
  await fill('#search input', 'Dovetail');
  const result = await browser.evaluate(() => document.querySelector('#search [data-panel="tool:dovetail"]')?.textContent);
  assert.match(result ?? '', /Dovetail/);
  await fill('#search input', 'zzyyxx-no-match');
  assert.match(await browser.evaluate(() => document.querySelector('#search .sr-none')?.textContent), /Nothing matches/);
  await key('Escape', 'Escape', 27);
  assert(await browser.evaluate(() => document.querySelector('#search').hidden), 'Escape did not close search');
  console.log('All 76 skill specifications, 36 individual assets, 40 specification-only entries, filters, related skills and global search passed.');
}

async function tools() {
  await go('/tools/', 'research tools atlas');
  const inventory = await browser.evaluate(() => {
    const parser = new DOMParser();
    const checked = TT.P.map(tool => {
      const doc = parser.parseFromString(PANELS.tool(tool.id), 'text/html');
      return {
        id: tool.id, valid: doc.querySelector('#dr-h')?.textContent.trim() === tool.n,
        hasMark: !!doc.querySelector('.tp-h img, .tp-h svg'),
      };
    });
    return { records: new Set(checked.map(tool => tool.id)).size,
      invalid: checked.filter(tool => !tool.valid).map(tool => tool.id),
      marks: checked.filter(tool => ['chatgpt', 'dscout', 'marvin'].includes(tool.id) && tool.hasMark).map(tool => tool.id).sort() };
  });
  assert.deepEqual(inventory, { records: 245, invalid: [], marks: ['chatgpt', 'dscout', 'marvin'] });
  await fill('[data-wq]', 'ChatGPT');
  await click('[data-wfocus="chatgpt"]');
  assert(await browser.evaluate(() => !!document.querySelector('[data-panel="tool:chatgpt"]')));
  await click('[data-panel="tool:chatgpt"]');
  assert.match(await browser.evaluate(() => document.querySelector('#dr-h')?.textContent), /ChatGPT/);
  const logo = await browser.evaluate(async () => {
    const image = document.querySelector('#drawer .tp-h img');
    if (!image) return !!document.querySelector('#drawer .tp-h svg');
    await image.decode();
    return image.naturalWidth > 0;
  });
  assert(logo, 'ChatGPT logo did not decode');
  await click('#drawer [data-cmp="chatgpt"]');
  await click('#drawer .dr-x');
  await fill('[data-wq]', 'dscout');
  await click('[data-wfocus="dscout"]');
  await click('[data-panel="tool:dscout"]');
  await click('#drawer [data-cmp="dscout"]');
  await click('#drawer .dr-x');
  await click('#tray a[href^="#compare/"]');
  await waitFor(() => document.querySelector('.ct-head')?.textContent.includes('ChatGPT'), null, 'comparison tray route');
  assert.match(await browser.evaluate(() => document.querySelector('.ct-head')?.textContent), /dscout/i);
  await click('[data-ctasks]');
  assert.match(await browser.evaluate(() => document.querySelector('.cp-ev .cvl')?.textContent), /Unsupported.*Not assessed/is);
  console.log('All 245 tool panels, ChatGPT artwork, dscout, interactive comparison and distinct evidence states passed.');
}

async function searchIndex() {
  const report = await browser.evaluate(() => {
    const index = buildIndex();
    const parser = new DOMParser();
    const failures = [];
    for (const entry of index) {
      if (!entry.label?.trim() || !entry.sub?.trim()) failures.push(`Empty result: ${entry.type}`);
      if (entry.panel) {
        const [kind, id] = entry.panel.split(':');
        const panel = parser.parseFromString(PANELS[kind](id), 'text/html');
        if (!panel.querySelector('#dr-h')?.textContent.trim()) failures.push(entry.panel);
      } else {
        const route = entry.go?.slice(1).split('/')[0];
        if (!Object.hasOwn(VIEWS, route)) failures.push(entry.go);
      }
    }
    return { count: index.length, failures, tasks: index.filter(entry => entry.type === 'Tool task').length, claims: TT.nA };
  });
  assert.deepEqual(report.failures, []);
  assert.equal(report.tasks, 91);
  assert.equal(report.claims, 1423);
  console.log(`${report.count} search entries and panel targets passed, including 91 Atlas tasks and 1,423 recorded capability assessments.`);
}

async function researchData() {
  await go('/rdm/', 'Research data management');
  assert.equal(await browser.evaluate(() => RDM_DOMS.length), 5);
  await go('/rdm/example/', 'From records to decisions');
  const observed = await browser.evaluate(async () => {
    const board = document.querySelector('[data-demo]');
    const select = board.querySelector('[data-rating]');
    const row = () => board.querySelector('tr:has(button[aria-pressed="true"])');
    const initial = row().cells[3].textContent.trim();
    select.value = select.value === '1' ? '3' : '1';
    select.dispatchEvent(new Event('change', { bubbles: true }));
    const changed = row().cells[3].textContent.trim();
    const tally = row().cells[4].textContent.trim();
    const include = board.querySelector('[data-exclude]:checked:not(:disabled)');
    if (!include) throw new Error('Missing reviewed evidence to exclude');
    include.click();
    const excluded = row().cells[4].textContent.trim();
    const workbooks = [...document.querySelectorAll('a[download]')].filter(element => element.download.endsWith('.xlsx'));
    const workbook = workbooks.find(element => /Worked_Example/i.test(element.download));
    const href = workbook?.getAttribute('href') ?? '';
    const bytes = href.startsWith('data:') ? Uint8Array.from(atob(href.split(',')[1]), character => character.charCodeAt(0)) :
      href ? new Uint8Array(await (await fetch(workbook.href)).arrayBuffer()) : new Uint8Array();
    const strings = new TextDecoder().decode(bytes);
    return { initial, changed, tally, excluded, workbook: workbook?.download,
      zip: bytes[0] === 80 && bytes[1] === 75 && strings.includes('xl/workbook.xml'),
      explanation: !!board.querySelector('.demo-callout')?.textContent.includes('Condition:') };
  });
  assert.notEqual(observed.initial, observed.changed, 'RDM priority calculation did not react');
  assert.notEqual(observed.tally, observed.excluded, 'RDM reviewed-evidence tally did not react');
  assert(observed.workbook && observed.zip && observed.explanation, JSON.stringify(observed));

  for (const path of ['/#rdm/kit', '/rdm/kit/']) {
    await go(path, 'starter kit');
    const downloads = await browser.evaluate(async () => {
      const links = [...document.querySelectorAll('.rdm-dls a[download]')];
      const workbook = links.find(link => link.download.endsWith('.xlsx'));
      const framework = links.find(link => link.download.endsWith('.md'));
      const response = await fetch(workbook.href);
      const zip = new Uint8Array(await response.arrayBuffer());
      return {
        asset: new URL(workbook.href).pathname,
        workbook: response.ok && zip[0] === 80 && zip[1] === 75,
        framework: decodeURIComponent(framework.href.split(/,(.*)/s)[1]).includes('# Research data management'),
        templates: document.querySelectorAll('[data-panel^="rdmds:"]').length,
        emptyCards: [...document.querySelectorAll('.rdm-dl1')].filter(card => !card.textContent.trim()).length,
      };
    });
    assert.deepEqual(downloads, { asset: '/assets/rc03/research-data-starter-kit.xlsx', workbook: true,
      framework: true, templates: 9, emptyCards: 0 }, path);
  }
  await verifyDownload('.rdm-dls a[download$=".xlsx"]', 'Research_Data_Management_Workbook.xlsx',
    bytes => bytes.subarray(0, 2).toString() === 'PK');
  await verifyDownload('.rdm-dls a[download$=".md"]', 'Research_Data_Management_Framework.md',
    bytes => bytes.toString().startsWith('# Research data management'));
  await click('[data-panel="rdmds:context"]');
  await verifyDownload('#drawer a[download="context.csv"]', 'context.csv',
    bytes => bytes.toString().includes('Context ID'));

  await go('/rdm/methods/', 'Methods and skills');
  const panels = await browser.evaluate(() => {
    const parser = new DOMParser();
    const parse = (kind, record) => parser.parseFromString(PANELS[kind](record), 'text/html');
    const validDownload = (kind, id, suffix, type) => {
      const panel = parse(kind, id);
      const link = panel.querySelector('a[download]');
      const href = link?.getAttribute('href') ?? '';
      const prefix = `data:text/${type};charset=utf-8,`;
      return link?.download.endsWith(suffix) && href.startsWith(prefix) &&
        decodeURIComponent(href.slice(prefix.length)).trim().length > 10;
    };
    return {
      methods: RDM_METHODS.filter((method, index) => parse('rdmm', index).querySelector('#dr-h')?.textContent === method.n).length,
      instructions: RDM_KIT.skills.filter(skill => validDownload('rdmsk', skill.id, '.md', 'markdown')).length,
      templates: RDM_DS.filter(dataset => validDownload('rdmds', dataset.t, '.csv', 'csv')).length,
    };
  });
  assert.deepEqual(panels, { methods: 8, instructions: 5, templates: 9 });
  await click('.s-search');
  await fill('#search input', 'research data starter kit');
  const kitLink = '#search [href="#rdm/kit"]';
  assert(await browser.evaluate(selector => document.querySelector(selector)?.textContent.includes('Workbook'), kitLink));
  await click(kitLink);
  await waitFor(() => location.hash === '#rdm/kit' && !!document.querySelector('.rdm-dls'), null, 'starter kit search result');
  console.log('RDM worked example, both starter kit routes, eight methods, five instructions, nine templates and search passed.');
}

try {
  await browser.setup();
  await setViewport(1440);
  await navigation();
  await skills();
  await tools();
  await searchIndex();
  await researchData();
  const screens = [
    ['home', '/', 'How research is changing'],
    ['craft', '/craft/', 'Craft'], ['systems', '/systems/', 'Systems'], ['influence', '/influence/', 'Influence'],
    ['skills', '/skills/', 'Research Skills Library'], ['tools', '/tools/', 'research tools atlas'],
    ['examples', '/rdm/example/', 'From records to decisions'], ['perspectives', '/perspectives/', 'Perspectives'],
    ['rdm', '/rdm/', 'Research data management'], ['methods', '/rdm/methods/', 'Methods and skills'],
    ['kit', '/rdm/kit/', 'Starter kit'], ['system-path', '/rdm/build/', 'From workbook to research system'],
  ];
  for (const width of [390, 768, 1280, 1440]) {
    await setViewport(width);
    for (const [name, url, heading] of screens) {
      await go(url, heading);
      const layout = await browser.evaluate(async () => {
        await document.fonts.ready;
        return { viewport: innerWidth, document: document.documentElement.scrollWidth,
          overflow: [...document.querySelectorAll('#app *')].flatMap(element => {
            const box = element.getBoundingClientRect();
            if ((box.right <= innerWidth + 1 && box.left >= -1) || box.width === 0) return [];
            return [{ element: element.tagName, class: element.getAttribute('class'),
              left: Math.round(box.left), right: Math.round(box.right) }];
          }).sort((a, b) => b.right - a.right).slice(0, 8),
          landmarks: document.querySelectorAll('main').length,
          reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches };
      });
      assert.equal(layout.viewport, width, `${name}: viewport did not change`);
      assert(layout.document <= width + 1, `${name}: document width ${layout.document}px exceeds ${width}px (${JSON.stringify(layout.overflow)})`);
      assert.equal(layout.landmarks, 1, `${name}: main landmark`);
      assert(layout.reducedMotion, `${name}: reduced-motion preference`);
      if ([390, 1440].includes(width) && ['home', 'skills', 'tools', 'examples', 'kit'].includes(name)) {
        await screenshot(`${name}-${width}`);
      }
    }
    if (width === 390) {
      await go('/', 'How research is changing');
      await touch('.s-nav a[href="#perspectives"]');
      await waitFor(() => location.hash === '#perspectives' && document.querySelector('.essay-index'), null, 'mobile navigation touch');
      await touch('.s-search');
      assert(await browser.evaluate(() => document.activeElement.matches('#search input')), 'Touch did not open and focus search');
      await key('Escape', 'Escape', 27);
      const drawers = [
        ['/skills/', 'Research Skills Library', '.sa-list .skc'],
        ['/rdm/kit/', 'Starter kit', '[data-panel="rdmds:context"]'],
        ['/', 'How research is changing', '[data-panel="wflist"]'],
      ];
      for (const [route, heading, target] of drawers) {
        await go(route, heading);
        await touch(target);
        assert(await waitFor(() => {
          const drawer = document.querySelector('#drawer.open .drawer');
          return !!drawer?.querySelector('#dr-h')?.textContent.trim() && drawer.scrollWidth <= innerWidth + 1;
        }, null, `mobile drawer on ${route}`));
      }
    }
    console.log(`Responsive layouts passed on ${screens.length} routes at ${width}px.`);
  }
  const failures = browser.events.flatMap(({ method, params }) => {
    if (method === 'Runtime.exceptionThrown') return [params.exceptionDetails.exception?.description ?? params.exceptionDetails.text];
    if (method === 'Network.responseReceived' && params.response.status >= 400 && params.response.url.startsWith(origin + '/')) {
      return [`${params.response.status} ${params.response.url}`];
    }
    if (method === 'Network.loadingFailed' && !params.canceled && !['Image', 'Font'].includes(params.type)) {
      return [`${params.type} ${params.errorText}`];
    }
    return [];
  });
  assert.deepEqual([...new Set(failures)], [], 'Browser exceptions or failed production assets');
} finally {
  if (server) {
    server.close();
    server.closeAllConnections();
  }
  await browser.close();
  await rm(scratch, { recursive: true, force: true });
}
