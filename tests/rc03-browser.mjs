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
  '.png': 'image/png', '.webp': 'image/webp', '.woff2': 'font/woff2', '.woff': 'font/woff',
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
  for (let attempt = 0; attempt < 150; attempt++) {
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
  await go('/', 'How is AI changing research?');
  const home = await browser.evaluate(() => ({
    primary: [...document.querySelectorAll('#nav nav a')].map(a => a.textContent.trim()),
    footer: document.querySelector('.ft-b p')?.textContent.trim(),
    featured: FEATURED_TOOLS,
    preview: !!document.querySelector('.x-ver, .x-bar'),
    bulk: [...document.querySelectorAll('a,button')].some(a => /download (?:all|full|the complete) (?:skills|library)/i.test(a.textContent.trim())),
  }));
  assert.deepEqual(home.primary, ['Speed', 'Scale', 'Reach', 'Data ready', 'Skills', 'Tools', 'Perspectives']);
  assert.match(home.footer, /Updated Q4 2026/);
  assert.equal(new Set(home.featured).size, 67);
  assert(await browser.evaluate(() => [...document.querySelectorAll('#nav .logo i')].every(el =>
    getComputedStyle(el).backgroundColor !== 'rgba(0, 0, 0, 0)')));
  assert(!home.preview && !home.bulk, 'Unexpected exploration control or bulk-download button');
  await key('Tab', 'Tab', 9);
  assert(await browser.evaluate(() => document.activeElement.matches('.site-skip')), 'Skip link is not the first keyboard target');
  await key('Enter', 'Enter', 13);
  assert(await browser.evaluate(() => document.activeElement.matches('#app')), 'Skip link did not focus main');
  await click('.nav-levels a[href="/speed/"]');
  await waitFor(() => location.pathname === '/speed/' && document.querySelector('main [href="/speed/delegate/"]'), null, 'Speed');
  await click('main [href="/speed/delegate/"]');
  await waitFor(() => document.querySelector('[data-wf="ai-interviews"]'), null, 'delegation');
  await browser.evaluate(() => history.back());
  await waitFor(() => location.pathname === '/speed/', null, 'browser back');
  await browser.evaluate(() => history.forward());
  await waitFor(() => location.pathname === '/speed/delegate/' && document.querySelector('[data-wf="ai-interviews"]'), null, 'browser forward');
  await click('[data-wf="ai-interviews"]');
  await click('#drawer [data-skill="R008"]');
  assert(await browser.evaluate(() => document.querySelector('.pn-skill')?.innerText.includes('R008')));
  await click('.dr-back');
  await waitFor(() => document.querySelector('.pn-wf'),null,'return to workflow');
  await click('#drawer [data-panel="task:ai_moderation"]');
  assert.match(await browser.evaluate(() => document.querySelector('#dr-h').textContent), /AI moderation/);
  await click('#drawer .tchips [data-panel^="tool:"]');
  assert(await browser.evaluate(() => document.querySelector('#drawer a[href^="/tools/compare/?a="]') !== null));

  await click('#drawer [data-cmp]');
  const chosen = await browser.evaluate(() => document.querySelector('#drawer [data-cmp]').dataset.cmp);
  await click('#drawer .dr-x');
  await waitFor(()=>document.querySelector('#drawer').hidden && !document.querySelector('#tray').hidden,null,'workflow shortlist');
  await click('#nav a[href="/tools/"]');
  await waitFor(id=>location.pathname==='/tools/' && document.querySelector('#tray:not([hidden]) a')?.hash==='#compare/'+id,chosen,'shortlist persisted');
  await click('#tray a');
  await waitFor(id=>document.querySelector('.ct-head [data-panel]')?.dataset.panel==='tool:'+id,chosen,'workflow comparison');
  await click('.ct-head [data-uncmp]');
  await waitFor(()=>location.hash==='#compare/' && !CMP.ids.length,null,'clear workflow comparison');

  await go('/#perspectives', 'Perspectives');
  const articles = await browser.evaluate(() => [...document.querySelectorAll('.essay-index a[href*="#article/"]')].map(a => a.hash));
  assert.equal(articles.length, 11);
  assert(await browser.evaluate(() => [...document.querySelectorAll('.essay-index .meta')]
    .every(meta => !/\b(?:draft|original|final|approved|published)\b/i.test(meta.textContent))));
  assert.equal(new Set(articles).size, articles.length, 'Perspective cards share a single article');
  const titles = [];
  for (const hash of articles) {
    await browser.evaluate(value => { location.hash = value; }, hash);
    titles.push(await waitFor(hash => {
      const h = document.querySelector('#app article h1');
      return h?.textContent.trim() === PIECES.find(p=>p.id===hash.split('/')[1]).t && h.textContent.trim();
    }, hash, hash));
    assert(await browser.evaluate(() => !document.querySelector('.article-status') &&
      !!document.querySelector('#app article .prose p')?.textContent.trim()), hash);
  }
  assert.equal(new Set(titles).size, articles.length);
  const last = articles.at(-1);
  await go('/' + last, titles.at(-1));
  await browser.command('Page.reload');
  await waitFor(expected => document.querySelector('#app article h1')?.textContent.trim() === expected, titles.at(-1), 'article refresh');

  await go('/', 'How is AI');
  await click('[data-collection="workflows"]');
  assert.equal(await browser.evaluate(() => document.querySelectorAll('#drawer [data-wf]').length), 7);
  const checks = await browser.evaluate(() => {
    const parse = html => new DOMParser().parseFromString(html,'text/html');
    return WF.flatMap(w => {
      const panel = parse(PANEL.wf(w.id));
      const ids = [...panel.querySelectorAll('[data-skill]')].map(t=>t.dataset.skill);
      return w.s.map((s,i) => panel.querySelectorAll('.pw li')[i].innerText.includes(s.hand)
        && panel.querySelectorAll('[data-panel]')[i].dataset.panel === 'task:'+s.taskId
        && PANELS.task(s.taskId).includes('wf:'+w.id)
        && ids.join() === WF_SKILLS[w.id].join()
        && ids.every(id=>parse(PANELS.skill(id)).querySelector(`[data-wf="${w.id}"]`)));
    });
  });
  assert.equal(checks.length,23); assert(checks.every(Boolean));
  await click('#drawer .dr-x');
  await waitFor(()=>document.querySelector('#drawer').hidden,null,'dismiss panel');
  await click('[data-collection="perspectives"]');
  assert(await browser.evaluate(() => {
    const links=[...document.querySelectorAll('#drawer .list-item')];
    return links.length===11 && links.every((a,i)=>a.origin===location.origin && !a.target && a.pathname===READING[READING_ORDER[i]].url)
      && READING_ORDER.includes('connected-evidence') && PIECES.some(p=>p.id==='intervention-lab');
  }));
  console.log('Guide, history, 11 articles, 11 featured destinations, 7 workflows and 23 task handoffs passed.');
}

// Drive real controls, including hit testing around the sticky library toolbar.
// The package URL is an independent manifest expectation, never read from a trigger.
async function downloadOptions(record, input) {
  const selector = `.skill-download[data-skill="${record.id}"]`;
  const before = await browser.evaluate(sel => {
    const button = document.querySelector(sel);
    button.scrollIntoView({ block: 'center', behavior:'instant' });
    const box=button.getBoundingClientRect();
    const x=box.left+box.width/2, y=box.top+box.height/2;
    if (!button.contains(document.elementFromPoint(x,y))) throw Error('Obscured '+sel);
    return {x,y,scrollY,url:location.href};
  },selector);
  const start=browser.events.length;
  if (input==='touch') await touch(selector);
  else if (input==='keyboard') {
    await browser.evaluate(sel=>document.querySelector(sel).focus({preventScroll:true}),selector);
    await key(' ','Space',32);
  } else {
    for (const type of ['mousePressed','mouseReleased']) {
      await browser.command('Input.dispatchMouseEvent',{type,x:before.x,y:before.y,button:'left',clickCount:1});
    }
  }
  await waitFor(id=>document.activeElement.matches('#drawer .package') &&
    document.querySelector('.package-id')?.textContent.startsWith(id),record.id,'options for '+record.id);
  const panel=await browser.evaluate(()=>{
    const section=document.querySelector('.package');
    const close=document.querySelector('#drawer .dr-x').getBoundingClientRect();
    const heading=section.querySelector('h3').getBoundingClientRect();
    return {
      visible:close.top>=0 && close.bottom<heading.top && section.querySelector('.platform-card').getBoundingClientRect().top<innerHeight,
      actions:[...section.querySelectorAll('.platform-card a.file-action')].map(a=>[a.href,a.download]),
      depth:history.state.depth, y:scrollY,
    };
  });
  assert.deepEqual(panel,{visible:true,actions:Array(3).fill([record.download.url,record.download.filename]),depth:1,y:before.scrollY});
  await key('Escape','Escape',27);
  await waitFor(sel=>document.querySelector('#drawer').hidden && document.activeElement.matches(sel),selector,'return focus '+record.id);
  assert.deepEqual(await browser.evaluate(()=>[location.href,scrollY]),[before.url,before.scrollY]);
  const requests=browser.events.slice(start).filter(({method,params})=>
    method.endsWith('downloadWillBegin') || (method==='Network.requestWillBeSent' &&
      (params.type==='Document'||/\.(zip|md)($|\?)/i.test(params.request.url))));
  assert.equal(requests.length,0,'unexpected file or navigation for '+record.id);
}

async function skills() {
  await go('/skills/', 'Research Skills Library');
  const report = await browser.evaluate(expected => {
    const parser = new DOMParser();
    const actual = new Map(ATLAS_SKILLS.map(row => [row[0], row]));
    const failures = []; let tiles=0, readers=0, arrows=0;
    for (const record of expected) {
      const row = actual.get(record.id);
      const availableAs = record.download ? 'Downloadable skill' : 'Specification';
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
      const card=document.querySelector(`.directory-entry[data-id="${record.id}"]`);
      const arrow=card?.querySelector('.skill-download');
      const reader=parser.parseFromString(PANELS.reader(record.id),'text/html');
      const related=doc=>[...doc.querySelectorAll('.pk-rel button')].map(button=>{
        if(!button.querySelector('.skill-fig svg')) failures.push('missing art '+record.id);
        return button.dataset.skill;
      });
      const rel=related(panel), readerIds=related(reader);
      tiles+=rel.length; readers+=readerIds.length;
      const expectedIds=[...new Set([...record.dependencies,...record.related])];
      if(rel.join()!==expectedIds.join() || readerIds.join()!==record.related.join()) failures.push('relations '+record.id);
      if(!reader.querySelector(`a[href="${record.specification_url}"]`) || !reader.querySelector(`a[href="${specification}"]`))
        failures.push('specification '+record.id);
      if(!card?.querySelector('.skill-fig svg') || !panel.querySelector('.open-model .skill-fig svg')) failures.push('art '+record.id);
      if(arrow) arrows++;
      const actions=[...panel.querySelectorAll('.platform-card a.file-action')];
      if(record.download ? !arrow?.matches('button[type="button"][aria-haspopup="dialog"][aria-controls="drawer"]') ||
        arrow.matches('[download],[href],[data-file]') || arrow.dataset.skill!==record.id ||
        arrow.previousElementSibling!==card.querySelector('.details-link') ||
        arrow.getAttribute('aria-label')!=='Download options for '+record.name ||
        actions.length!==3 || !actions.every(a=>a.textContent.trim()==='Download skill' && a.href===record.download.url && a.download===record.download.filename)
        : arrow || actions.length) failures.push('download '+record.id);
    }
    return { count:actual.size, filters:document.querySelectorAll('.directory-entry').length, arrows, tiles, readers, failures };
  }, manifest.skills);
  assert.deepEqual(report,{count:76,filters:76,arrows:36,tiles:529,readers:518,failures:[]});
  await click('[data-format="zip"]');
  assert.equal(await browser.evaluate(() => document.querySelectorAll('.directory-entry:not([hidden])').length),36);
  await browser.command('Browser.setDownloadBehavior',{behavior:'deny',eventsEnabled:true},false);
  const packages=manifest.skills.filter(record=>record.download);
  for(const record of packages) await downloadOptions(record,'mouse');
  const excavator=packages.find(record=>record.id==='R003');
  await downloadOptions(excavator,'keyboard');
  await setViewport(390);
  await downloadOptions(excavator,'touch');
  await setViewport(1440);
  console.log('36 options panels, 108 platform links, keyboard, tap and zero unsolicited downloads passed.');
  await fill('.lib-search input','R004');
  await click('.details-link[data-skill="R004"]');
  await click('.open-model');
  await click('.play-model');
  await click('#drawer [data-skill="R019"]');
  assert.match(await browser.evaluate(()=>document.querySelector('#dr-h').textContent),/Cross-Study Meta-Synthesis/i);
  await click('.dr-back');
  await waitFor(()=>document.activeElement.matches('#drawer [data-skill="R019"]') && document.querySelector('.open-model[aria-expanded="true"]'),null,'restored tile');
  await browser.evaluate(()=>history.forward());
  await waitFor(()=>document.querySelector('#dr-h')?.textContent.includes('Cross-Study'),null,'skill forward');
  await click('#drawer .dr-x');
  await waitFor(()=>document.querySelector('#drawer').hidden,null,'dismiss panel');
  await waitFor(()=>document.querySelector('#drawer').hidden && document.activeElement.matches('[data-skill="R004"]'),null,'return to library');
  assert.equal(await browser.evaluate(()=>document.querySelectorAll('.directory-entry:not([hidden])').length),1);
  await fill('.lib-search input','');
  await click('[data-format="spec"]');
  assert.equal(await browser.evaluate(()=>document.querySelectorAll('.directory-entry:not([hidden])').length),40);
  await browser.evaluate(()=>document.querySelector('.s-search').focus());
  await key('/', 'Slash', 191);
  await waitFor(()=>document.activeElement.matches('#search input'),null,'search shortcut');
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
  await waitFor(()=>document.querySelector('#drawer').hidden,null,'dismiss panel');
  await fill('[data-wq]', 'dscout');
  await click('[data-wfocus="dscout"]');
  await click('[data-panel="tool:dscout"]');
  await click('#drawer [data-cmp="dscout"]');
  await click('#drawer .dr-x');
  await waitFor(()=>document.querySelector('#drawer').hidden,null,'dismiss panel');
  await click('#tray a[href^="/tools/#compare/"]');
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
        if (!panel.querySelector('h2')?.textContent.trim()) failures.push(entry.panel);
      } else {
        const target = new URL(entry.go, location.href);
        if (target.origin !== location.origin || !entry.go.startsWith('/') ||
            (target.hash && !routes.has(target.hash.slice(1).split('/')[0]))) failures.push(entry.go);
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
  const kitLink = '#search [href="/rdm/kit/"]';
  assert(await browser.evaluate(selector => document.querySelector(selector)?.textContent.includes('Workbook'), kitLink));
  await click(kitLink);
  await waitFor(() => location.pathname === '/rdm/kit/' && !!document.querySelector('.rdm-dls'), null, 'starter kit search result');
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
    ['home', '/', 'How is AI changing research?'],
    ['speed','/speed/','Research teams can explore more questions in the same amount of time.'], ['scale','/scale/','A single question can draw on a much larger body of evidence.'], ['reach','/reach/','Research can shape the direction of an organization.'],
    ['ready','/ready/','Is your research data'], ['delegate','/speed/delegate/','Which parts'],
    ['timing','/speed/timing/','Does your research'], ['evidence','/scale/evidence/','Is AI making'],
    ['findable','/scale/findable/','Can your organization'], ['provenance','/reach/provenance/','Can you trace'],
    ['strategy','/reach/strategy/','Which of your strategic'], ['impact','/reach/impact/','How would you know'],
    ['craft', '/craft/', 'Craft'], ['systems', '/systems/', 'Systems'], ['influence', '/influence/', 'Influence'],
    ['skills', '/skills/', 'Research Skills Library'], ['tools', '/tools/', 'research tools atlas'],
    ['examples', '/rdm/example/', 'From records to decisions'], ['perspectives', '/perspectives/', 'Perspectives'],
    ['rdm', '/rdm/', 'Research data management'], ['methods', '/rdm/methods/', 'Methods and skills'],
    ['kit', '/rdm/kit/', 'Starter kit'], ['system-path', '/rdm/build/', 'From workbook to research system'],
  ];
  for (const width of [320, 390, 768, 1080, 1280, 1440]) {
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
      if ([390, 768, 1440].includes(width) && ['home', 'skills', 'delegate', 'tools', 'examples', 'kit'].includes(name)) {
        // The previous viewport may have restored scroll after a drawer was closed.
        await browser.evaluate(async () => {
          scrollTo({ top: 0, behavior: 'instant' });
          await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        });
        await screenshot(`${name}-${width}`);
      }
    }
    if (width === 390) {
      await go('/', 'How is AI changing research?');
      await touch('[data-menu]');
      await waitFor(()=>document.querySelector('#index.open'),null,'mobile menu');
      await touch('#index a[href="/perspectives/"]');
      await waitFor(() => location.pathname === '/perspectives/' && document.querySelector('.essay-index'), null, 'mobile navigation touch');
      await touch('#nav .s-search');
      assert(await browser.evaluate(() => document.activeElement.matches('#search input')), 'Touch did not open and focus search');
      await key('Escape', 'Escape', 27);
      const drawers = [
        ['/skills/', 'Research Skills Library', '.details-link[data-skill="R004"]'],
        ['/rdm/kit/', 'Starter kit', '[data-panel="rdmds:context"]'],
        ['/', 'How is AI changing research?', '[data-collection="workflows"]'],
      ];
      for (const [route, heading, target] of drawers) {
        await go(route, heading);
        await touch(target);
        assert(await waitFor(() => {
          const drawer = document.querySelector('#drawer.open .drawer');
          return !!drawer?.querySelector('#dr-h')?.textContent.trim() && drawer.scrollWidth <= innerWidth + 1;
        }, null, `mobile drawer on ${route}`));
        await click('#drawer .dr-x');
        await waitFor(()=>document.querySelector('#drawer').hidden,null,'mobile drawer dismissed');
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
