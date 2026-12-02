/* My recipes: try a recipe on your own shot, save your versions, star your go-tos.
   Saving works when the editor opens the menu ("open the recipes"), which runs
   Setup/scripts/my-recipes.py serve on this computer. Opened as a plain file, the menu stays browse-only.
   Everything is saved as small files in Recipes/My recipes/ and Recipes/My scenes/. */
(function () {
'use strict';
const LIVE = location.protocol.startsWith('http');
const W = 1080, H = 1920;
// Instagram Reels interface; the helper sends the kit's numbers (Setup/references/planning.md).
const SAFE = () => S.safe || {top: 220, bottom: 450, left: 35, right: 35, buttons_w: 135, buttons_top: 1160};
const SKETCH = {id: 'sketch', name: 'Sketch', head: {x: 410, y: 630, w: 260, h: 300}, sketch: true};
const FRAMINGS = [{n: 'Wide', z: 1}, {n: 'Medium', z: 1.2}, {n: 'Tight', z: 1.45}];
const GNAME = Object.fromEntries(GROUPS.map(g => [g[0], g[1]]));
const RNAME = (id) => (by[id] ? by[id][2] : id);
const RGROUP = (id) => (by[id] ? by[id][0] : null);
const ROLE_LABEL = {display: 'Title font', caption: 'Caption font', body: 'Body font', hand: 'Handwritten'};
const COLOR_LABEL = {text: 'Text on video', ink: 'Ink', accent: 'Accent', background: 'Background'};
let S = {profile: {colors: {text: '#FFFFFF', ink: '#202124', accent: '#59636E', background: '#F4F4F2'}, fonts: {}}, scenes: [], recipes: [], gotos: [], one_per_group: ['openings', 'captions', 'color']};
let LAYOUTS = {}, seeOn = null;
let minePicks = [];
try { minePicks = JSON.parse(localStorage.getItem('mt-mine-picks') || '[]'); } catch (e) {}
const keepPicks = () => { try { localStorage.setItem('mt-mine-picks', JSON.stringify(minePicks)); } catch (e) {} };

/* ---------- small utils ---------- */
const $ = (s, root = document) => root.querySelector(s);
const clone = (o) => JSON.parse(JSON.stringify(o));
const esc = (s) => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const rich = (t) => esc(t).replace(/\*([^*\n]+)\*/g, '<em>$1</em>');
const RD = Math.round;
const say = (m) => (typeof toast === 'function' ? toast(m) : alert(m));
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
async function api(path, data) {
  const r = await fetch(path, data === undefined ? {} : {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)});
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || 'Could not save. Is the recipe helper still running?');
  if (j.state) S = j.state;
  return j;
}

/* ---------- style from Signature Style/profile.json ---------- */
const hex = (c) => S.profile.colors[c] || S.profile.colors.ink;
function fontStack(role) {
  if (role === 'hand') return "'Bradley Hand','Segoe Print','Comic Sans MS',cursive";
  const f = (S.profile.fonts || {})[role] || {};
  return `'mr-${role}', '${(f.family || 'system-ui').replace(/'/g, '')}', system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif`;
}
const weightOf = (role) => (role === 'hand' ? 400 : (((S.profile.fonts || {})[role] || {}).weight || (role === 'body' ? 400 : 700)));
const lineHeight = {display: .94, caption: 1.05, body: 1.15, hand: 1.1};
function loadFonts() {
  if (!LIVE) return;
  const css = ['display', 'caption', 'body'].map(k => {
    const f = (S.profile.fonts || {})[k] || {};
    return f.file ? `@font-face{font-family:'mr-${k}';src:url('/kit-fonts/${encodeURIComponent(f.file)}');font-weight:${f.weight || 400};font-display:block}` : '';
  }).join('');
  let st = $('#mr-fonts'); if (!st) { st = el('style'); st.id = 'mr-fonts'; document.head.appendChild(st); }
  st.textContent = css;
}

/* ---------- scenes + geometry ---------- */
const sceneUrl = (s, file) => encodeURI(`My scenes/${s.id}/${file}`) + `?v=${encodeURIComponent(s.added || '')}${s.cutout_status || ''}`;
function sceneOf(id) {
  if (!id || id === 'sketch') return SKETCH;
  const s = S.scenes.find(x => x.id === id);
  return s ? s : SKETCH;
}
const headOf = (sc) => sc.head || SKETCH.head;
const centerOf = (sc) => { const h = headOf(sc); return {x: h.x + h.w / 2, y: h.y + h.h / 2}; };
function headBox(sc, z) { const o = centerOf(sc), b = headOf(sc); return {x: o.x + (b.x - o.x) * z, y: o.y + (b.y - o.y) * z, w: b.w * z, h: b.h * z}; }
// a frame designed on one scene, shown on another: pieces that follow the head move with the head
function layersOn(f, sceneId) {
  if (!sceneId || sceneId === f.scene) return f.layers;
  const a = headBox(sceneOf(f.scene), f.zoom), b = headBox(sceneOf(sceneId), f.zoom);
  const dx = (b.x + b.w / 2) - (a.x + a.w / 2), dy = b.y - a.y;
  return f.layers.map(l => l.anchor === 'head' ? Object.assign({}, l, {x: RD(l.x + dx), y: RD(l.y + dy)}) : l);
}
const canBehind = (sc) => sc.sketch || sc.cutout_status === 'ready';

/* ---------- drawing a frame (native 1080x1920) ---------- */
const FIGURE = `<svg viewBox="0 0 1080 1920" width="1080" height="1920" xmlns="http://www.w3.org/2000/svg"><path fill="#A9A59E" d="M230 1920L230 1250Q240 1060 540 1040Q840 1060 850 1250L850 1920Z"/><rect x="488" y="880" width="104" height="190" rx="40" fill="#A9A59E"/><ellipse cx="540" cy="780" rx="128" ry="150" fill="#A9A59E"/></svg>`;
/* Piece types the builder can place. To add a new kind (an arrow, an image spot), add an entry here with its
   starting values, how it draws and which controls it shows, then accept the same fields in clean_layer() in
   Setup/scripts/my-recipes.py. Stacking: behind-me cards 2, behind-me text 3, you 4, cards 5, text 6. */
const TEXT_CONTROLS = ['text', 'role', 'size', 'rot', 'color', 'accent', 'align', 'z', 'anchor', 'kind', 'shadow'];
const PIECES = {
  title: {label: 'Title', text: true, controls: TEXT_CONTROLS},
  caption: {label: 'Caption', text: true, controls: TEXT_CONTROLS},
  card: {label: 'Card', text: false, controls: ['color', 'corners', 'opacity', 'rot', 'z', 'anchor', 'shadow'],
    make: () => ({kind: 'card', text: '', color: 'background', x: 180, y: 330, w: 720, h: 520, radius: 36, opacity: 1, shadow: true, z: 'behind', anchor: 'head'}),
    draw(d, l) {
      Object.assign(d.style, {left: l.x + 'px', top: l.y + 'px', width: l.w + 'px', height: l.h + 'px', zIndex: l.z === 'behind' ? 2 : 5,
        background: hex(l.color), borderRadius: (l.radius || 0) + 'px', opacity: l.opacity == null ? 1 : l.opacity, transform: `rotate(${l.rot || 0}deg)`,
        boxShadow: l.shadow ? '0 18px 50px rgba(0,0,0,.28)' : 'none'});
    }}
};
const pieceOf = (l) => PIECES[l.kind] || PIECES.title;
function styleLayer(d, l) {
  if (!pieceOf(l).text) return pieceOf(l).draw(d, l);
  const dark = l.color === 'ink' || l.color === 'accent';
  Object.assign(d.style, {left: l.x + 'px', top: l.y + 'px', width: l.w + 'px', zIndex: l.z === 'behind' ? 3 : 6,
    fontFamily: fontStack(l.role), fontWeight: weightOf(l.role), fontSize: l.size + 'px', lineHeight: lineHeight[l.role] || 1.05,
    letterSpacing: l.role === 'display' ? '-0.02em' : '0', color: hex(l.color), textAlign: l.align, transform: `rotate(${l.rot || 0}deg)`,
    textShadow: l.shadow ? (dark ? '0 3px 22px rgba(255,255,255,.8)' : '0 5px 26px rgba(0,0,0,.6)') : 'none'});
  d.style.setProperty('--callout', l.accent && l.accent !== 'same' ? hex(l.accent) : 'inherit');
}
// where the letters actually sit, in frame pixels (the text box can be wider than the words)
function inkOf(d, fr, scale) {
  const r = document.createRange(); r.selectNodeContents(d);
  const a = d.classList.contains('mr-cardp') ? d.getBoundingClientRect() : r.getBoundingClientRect(), b = fr.getBoundingClientRect();
  if (!a.width || !a.height) return null;
  return {x: RD((a.left - b.left) / scale), y: RD((a.top - b.top) / scale), w: RD(a.width / scale), h: RD(a.height / scale)};
}
function zoneWarn(ink) {
  if (!ink) return [];
  const Z = SAFE(), out = [], x1 = ink.x + ink.w, y1 = ink.y + ink.h;
  if (ink.y < Z.top) out.push('runs into the top bar');
  if (y1 > H - Z.bottom) out.push('runs under the caption and music at the bottom');
  if (x1 > W - Z.buttons_w && y1 > Z.buttons_top && ink.y < H - Z.bottom) out.push('runs under the like, comment and share buttons');
  else if (x1 > W - Z.right) out.push('runs past the right edge');
  if (ink.x < Z.left) out.push('runs past the left edge');
  return out;
}
function buildFrame(f, sceneId) {
  const sc = sceneOf(sceneId || f.scene), o = centerOf(sc), fr = el('div', 'mr-frame');
  const media = (node, zi) => { node.style.zIndex = zi; node.style.transformOrigin = `${o.x}px ${o.y}px`; node.style.transform = `scale(${f.zoom})`; fr.appendChild(node); };
  if (sc.sketch) {
    media(el('div', 'mr-plate mr-sketchbg'), 1);
    media(el('div', 'mr-plate', FIGURE), 4);
  } else {
    const plate = new Image(); plate.src = sceneUrl(sc, 'still.jpg'); plate.className = 'mr-plate'; plate.draggable = false; media(plate, 1);
    if (sc.cutout_status === 'ready') { const cut = new Image(); cut.src = sceneUrl(sc, 'cutout.png'); cut.className = 'mr-plate'; cut.draggable = false; media(cut, 4); }
  }
  for (const l of layersOn(f, sc.id)) {
    const d = el('div', pieceOf(l).text ? 'mr-ly' : 'mr-ly mr-cardp', pieceOf(l).text ? rich(l.text) : ''); d.dataset.id = l.id || ''; styleLayer(d, Object.assign({}, l, {z: l.z === 'behind' && canBehind(sc) ? 'behind' : 'front'})); fr.appendChild(d);
  }
  return fr;
}
function thumb(f, width, sceneId) {
  const s = width / W, box = el('div', 'mr-thumb'); box.style.width = width + 'px'; box.style.height = RD(H * s) + 'px';
  const fr = buildFrame(f, sceneId); fr.style.transform = `scale(${s})`; box.appendChild(fr); return box;
}
function measure(f) {
  const host = el('div'); host.style.cssText = 'position:absolute;left:-20000px;top:0;width:1080px;height:1920px;visibility:hidden';
  const fr = buildFrame(f); host.appendChild(fr); document.body.appendChild(host);
  const out = {}; fr.querySelectorAll('.mr-ly').forEach(d => out[d.dataset.id] = {w: d.offsetWidth, h: d.offsetHeight, ink: inkOf(d, fr, 1)});
  host.remove(); return out;
}
let uidN = 0; const uid = () => 'l' + (++uidN) + Math.random().toString(36).slice(2, 6);
const withIds = (layers) => layers.map(l => Object.assign({id: uid(), kind: 'title', role: 'display', size: 96, color: 'ink', accent: 'same', align: 'center', x: 60, y: 300, w: 960, rot: 0, z: 'front', anchor: 'screen', shadow: false}, clone(l)));
function startFrame(recipeId, sceneId) {
  const lay = LAYOUTS[recipeId] || {zoom: 1, layers: [{text: 'Your title', size: 110, y: 300}]};
  const f = {scene: 'sketch', zoom: lay.zoom || 1, layers: withIds(lay.layers)};
  const target = sceneId || 'sketch';
  return {scene: target, zoom: f.zoom, layers: layersOn(f, target).map(l => Object.assign({}, l))};
}
const defaultScene = () => (seeOn && sceneOf(seeOn).id === seeOn ? seeOn : (S.scenes[0] ? S.scenes[0].id : 'sketch'));

/* ---------- go-tos ---------- */
const isGoto = (key) => S.gotos.includes(key);
const groupOfKey = (key) => key.startsWith('recipe:') ? RGROUP(key.slice(7)) : (S.recipes.find(r => r.id === key.slice(5)) || {}).group;
const gotoInGroup = (g) => S.gotos.find(k => groupOfKey(k) === g);
const keyName = (key) => key.startsWith('recipe:') ? RNAME(key.slice(7)) : ((S.recipes.find(r => r.id === key.slice(5)) || {}).name || key);
async function toggleGoto(key) {
  if (!LIVE) return say('Ask the editor to “open the recipes” to save go-tos.');
  const on = !isGoto(key), g = groupOfKey(key), prev = on && S.one_per_group.includes(g) ? gotoInGroup(g) : null;
  try { await api('/api/goto', {key, on}); } catch (e) { return say(e.message); }
  refreshAll();
  say(on ? (prev ? `Go-to ${GNAME[g].toLowerCase()} is now “${keyName(key)}” (was “${keyName(prev)}”)` : `“${keyName(key)}” is a go-to`) : `“${keyName(key)}” is no longer a go-to`);
}

/* ---------- styles ---------- */
const css = `
#mr-root{max-width:1180px;margin:0 auto;padding:6px 16px 0}
#mr-root h2{font:800 28px var(--sans);margin:22px 0 0}
#mr-root .mr-lede{margin:2px 0 14px;color:var(--muted);max-width:720px}
.mr-bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:0 0 14px}
.mr-bar .sp{flex:1}
.mr-btn{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:7px 13px;font:600 13.5px var(--sans);cursor:pointer;white-space:nowrap}
.mr-btn:hover{border-color:var(--ink)}
.mr-btn.dark{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.mr-btn.hot{background:var(--accent);color:#fff;border-color:var(--accent)}
.mr-btn:disabled{opacity:.4;cursor:not-allowed}
.mr-seg{display:inline-flex;background:var(--chip);border-radius:999px;padding:3px;gap:2px}
.mr-seg button{border:0;background:transparent;color:var(--ink);border-radius:999px;padding:5px 11px;font:600 12.5px var(--sans);cursor:pointer}
.mr-seg button.on{background:var(--card);box-shadow:0 1px 3px rgba(0,0,0,.14)}
.mr-seg button:disabled{opacity:.35;cursor:not-allowed}
.mr-note{border-radius:14px;background:var(--chip);padding:12px 14px;font-size:14.5px;color:var(--muted);margin:0 0 14px}
.mr-note b{color:var(--ink)}
.mr-h3{font:800 19px var(--sans);margin:18px 0 8px}
.mr-sub{font-size:13.5px;color:var(--muted);margin:-4px 0 10px}
.mr-gotos{display:flex;flex-wrap:wrap;gap:10px}
.mr-goto{display:flex;gap:10px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:8px 12px 8px 8px;cursor:pointer;max-width:330px}
.mr-goto:hover{border-color:var(--ink)}
.mr-goto .k{font:700 11px var(--sans);text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.mr-goto .v{font:800 15.5px/1.2 var(--sans)}
.mr-goto .mini{width:48px;height:85px;border-radius:7px;overflow:hidden;background:var(--chip);flex:0 0 auto;display:grid;place-items:center}
.mr-goto .mini .skv{height:85px}
.mr-row{display:flex;gap:12px;overflow-x:auto;padding:2px 2px 10px;scroll-snap-type:x proximity}
.mr-card{flex:0 0 240px;scroll-snap-align:start;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px;display:flex;flex-direction:column;gap:7px}
.mr-card.sel{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent) inset}
.mr-card.flash{box-shadow:0 0 0 3px var(--accent)}
.mr-card h4{margin:2px 0 0;font:800 17px/1.2 var(--sans)}
.mr-card .meta{font-size:12.5px;color:var(--muted);margin-top:-4px}
.mr-card .acts{display:flex;gap:6px;margin-top:auto}
.mr-card .acts .mr-btn{flex:1;padding:7px 8px}
.mr-card .acts .x{flex:0 0 auto}
.mr-pic{position:relative;background:var(--chip);border-radius:12px;display:grid;place-items:center;padding:10px 0;min-height:226px}
.mr-scene .mr-pic img{width:118px;height:210px;object-fit:cover;border-radius:9px}
.mr-scene .stat{font-size:12.5px;color:var(--muted);line-height:1.45}
.mr-scene .stat b{color:var(--ink)}
.mr-add{flex:0 0 200px;border:1.5px dashed var(--line);border-radius:16px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:4px;text-align:center;color:var(--muted);font:600 14px var(--sans);cursor:pointer;background:transparent;padding:16px;min-height:300px}
.mr-add:hover{border-color:var(--ink);color:var(--ink)}
.mr-fam{display:flex;align-items:baseline;gap:10px;margin:10px 0 8px}
.mr-fam b{font:700 15px var(--sans)}
.mr-fam span{font-size:13px;color:var(--muted)}
.mr-fam button{margin-left:auto;border:0;background:none;color:var(--accent-ink);font:600 13px var(--sans);cursor:pointer;padding:0}
.mr-star{position:absolute;top:6px;right:6px;z-index:2;border:1px solid var(--line);background:var(--card);color:var(--muted);border-radius:999px;padding:3px 9px;font:700 11.5px var(--sans);cursor:pointer}
.mr-star.on{background:#FFD23B;border-color:#FFD23B;color:#070B0F}
.card .sk{position:relative}
.mr-has{font-size:12.5px;color:var(--accent-ink);margin-top:-4px}
.mr-try{margin-top:4px;border:1px solid var(--ink);background:var(--ink);color:var(--bg);border-radius:999px;padding:8px 12px;font:600 14px var(--sans);cursor:pointer}
.mr-thumb{position:relative;overflow:hidden;border-radius:9px;background:#ccc;box-shadow:0 2px 10px rgba(0,0,0,.12)}
.mr-frame{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;overflow:hidden;user-select:none;-webkit-user-select:none}
.mr-plate{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;pointer-events:none}
.mr-sketchbg{background:#DAD8D3}
.mr-ly{position:absolute;white-space:pre-wrap;overflow-wrap:break-word;transform-origin:50% 50%}
.mr-ly em{font-style:italic;color:var(--callout,inherit)}
.mr-ov{position:absolute;pointer-events:none}
.mr-safe{left:0;width:1080px;background:repeating-linear-gradient(135deg,rgba(0,0,0,.16) 0 14px,rgba(0,0,0,.05) 14px 28px);z-index:6}
.mr-safe span{position:absolute;left:24px;font:600 26px var(--sans);color:#fff;text-shadow:0 1px 6px rgba(0,0,0,.5)}
.mr-safe.side{width:auto}
.mr-safe.side span{left:auto;right:auto;top:50%;writing-mode:vertical-rl;transform:translateY(-50%);white-space:nowrap}
.mr-headbox{border:3px dashed rgba(255,255,255,.9);border-radius:46%;z-index:6}
.mr-guide{background:var(--accent);z-index:7}
.mr-sel{z-index:8;border-style:solid;border-color:var(--accent);transform-origin:50% 50%}
.mr-hdl{position:absolute;background:#fff;border-style:solid;border-color:var(--accent);border-radius:50%;pointer-events:auto}
.mr-hdl.se{cursor:nwse-resize}.mr-hdl.e{cursor:ew-resize;border-radius:6px}
.mr-sheet{position:fixed;inset:0;z-index:40;background:var(--bg);color:var(--ink);display:none;grid-template-rows:auto 1fr}
.mr-sheet.open{display:grid}
body.mr-building{overflow:hidden}
.mr-top{display:flex;align-items:center;gap:10px;padding:10px 16px;border-bottom:1px solid var(--line);flex-wrap:wrap}
.mr-back{border:0;background:transparent;color:var(--ink);font:600 15px var(--sans);cursor:pointer;padding:6px 8px;border-radius:8px}
.mr-back:hover{background:var(--chip)}
.mr-ttl{display:flex;flex-direction:column;line-height:1.2;margin-right:auto;min-width:0}
.mr-ttl b{font:800 18px var(--sans);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mr-ttl span{font-size:12.5px;color:var(--muted)}
.mr-lab{font-size:12px;color:var(--muted);margin-right:-4px}
.mr-body{display:grid;grid-template-columns:minmax(0,1fr) 300px;min-height:0}
.mr-stagewrap{min-height:0;display:flex;align-items:center;justify-content:center;padding:16px}
.mr-stage{position:relative;border-radius:14px;overflow:hidden;background:#ccc;box-shadow:0 14px 44px rgba(0,0,0,.16);touch-action:none}
.mr-stage .mr-ly{cursor:grab}
.mr-stage .mr-ly:hover{outline:var(--hov,3px) dashed rgba(127,127,127,.7);outline-offset:6px}
.mr-stage .mr-ly.editing{cursor:text;user-select:text;-webkit-user-select:text;outline:none}
.mr-panel{border-left:1px solid var(--line);overflow:auto;padding:16px}
.mr-panel h4{margin:0 0 8px;font:800 15px var(--sans)}
.mr-hint{font-size:13px;color:var(--muted);line-height:1.45;margin:0 0 10px}
.mr-empty{border:1px dashed var(--line);border-radius:12px;padding:14px;font-size:13.5px;color:var(--muted);line-height:1.5}
.mr-empty b{color:var(--ink)}
.mr-txt{width:100%;min-height:64px;resize:vertical;border:1px solid var(--line);border-radius:10px;padding:8px 10px;background:var(--card);color:var(--ink);font:400 14px var(--sans)}
.mr-roles{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:8px}
.mr-roles button{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:10px;padding:7px 9px;cursor:pointer;text-align:left;font-size:14px}
.mr-roles button.on{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.mr-r{display:flex;gap:8px;align-items:center;margin:9px 0}
.mr-r .l{font-size:12.5px;color:var(--muted);min-width:56px}
.mr-r input[type=range]{flex:1;accent-color:var(--accent)}
.mr-r .v{font-size:12px;color:var(--muted);min-width:42px;text-align:right}
.mr-r .mr-seg{flex:1}.mr-r .mr-seg button{flex:1}
.mr-sw{display:flex;gap:7px}
.mr-sw button{width:26px;height:26px;border-radius:50%;border:1px solid #9A9790;cursor:pointer;padding:0;position:relative}
.mr-sw button.on::after{content:"";position:absolute;inset:-5px;border:2px solid var(--ink);border-radius:50%}
.mr-sw button.same{background:conic-gradient(#fff 0 50%,#bbb 0)}
.mr-read{font-size:12.5px;color:var(--muted);background:var(--chip);border-radius:10px;padding:8px 10px;line-height:1.45;margin-top:10px}
.mr-read b{color:var(--ink)}
.mr-warn{color:var(--accent-ink)}
.mr-modal{position:fixed;inset:0;background:rgba(0,0,0,.45);display:none;align-items:center;justify-content:center;z-index:60;padding:16px}
.mr-modal.open{display:flex}
.mr-modal .box{background:var(--bg);color:var(--ink);border-radius:16px;width:min(460px,100%);max-height:92vh;overflow:auto;padding:18px;box-shadow:0 30px 80px rgba(0,0,0,.3)}
.mr-modal h3{margin:0 0 4px;font:800 20px var(--sans)}
.mr-modal label.f{display:block;font-size:12.5px;color:var(--muted);margin:12px 0 4px}
.mr-modal input[type=text],.mr-modal select{width:100%;border:1px solid var(--line);border-radius:10px;padding:9px 11px;background:var(--card);color:var(--ink);font:400 15px var(--sans)}
.mr-modal .check{display:flex;gap:8px;align-items:center;margin-top:12px;font-size:14px}
.mr-modal .btns{display:flex;gap:8px;justify-content:flex-end;margin-top:16px}
.mr-drop{display:block;border:1.5px dashed var(--line);border-radius:12px;padding:16px;text-align:center;color:var(--muted);cursor:pointer;margin-top:12px}
.mr-drop:hover{border-color:var(--ink);color:var(--ink)}
.mr-drop input{display:none}
.mr-prev{margin-top:12px;display:grid;place-items:center}
.mr-prev img,.mr-prev video{max-width:100%;max-height:46vh;border-radius:10px;background:#000}
.mr-headstage{position:relative;margin:12px auto 0;touch-action:none;border-radius:10px;overflow:hidden}
.mr-headstage img{width:100%;height:100%;object-fit:cover;display:block;pointer-events:none;user-select:none}
.mr-headbox2{position:absolute;border:2px dashed #fff;border-radius:46%;box-shadow:0 0 0 2000px rgba(0,0,0,.35);cursor:move}
.mr-headbox2 i{position:absolute;right:-8px;bottom:-8px;width:16px;height:16px;border-radius:50%;background:#fff;cursor:nwse-resize}
@media (max-width:860px){.mr-body{grid-template-columns:1fr;grid-template-rows:minmax(420px,62vh) auto;overflow:auto}.mr-panel{border-left:0;border-top:1px solid var(--line)}}
`;
const st = el('style'); st.textContent = css; document.head.appendChild(st);

/* ---------- my recipes section (above the menu) ---------- */
const root = el('div'); root.id = 'mr-root';
$('#menu').parentNode.insertBefore(root, $('#menu'));

function renderMine() {
  const scenesBtns = [...S.scenes.map(s => ({id: s.id, name: s.name})), {id: 'sketch', name: 'Sketch'}];
  seeOn = seeOn && scenesBtns.some(s => s.id === seeOn) ? seeOn : (S.scenes[0] ? S.scenes[0].id : 'sketch');
  root.innerHTML = `<h2>My recipes</h2><p class="mr-lede">Try a recipe on your own shot, save your version, and star the few you want on every video. Everything else stays open, beat by beat.</p>`;
  if (!LIVE) {
    root.appendChild(el('div', 'mr-note', '<b>Browse-only.</b> To try recipes on your own shot and save your versions, ask the editor to “open the recipes”. It runs a small helper on this computer that saves to <code>Recipes/My recipes</code>.'));
    return;
  }
  const bar = el('div', 'mr-bar', `<button class="mr-btn" data-mr="addscene">+ Add a scene</button><button class="mr-btn" data-mr="blank">+ Start from blank</button><span class="sp"></span>
    <span style="font-size:13px;color:var(--muted)">See them on</span><div class="mr-seg" data-mr="seeon">${scenesBtns.map(s => `<button data-scene="${esc(s.id)}" class="${seeOn === s.id ? 'on' : ''}">${esc(s.name)}</button>`).join('')}</div>`);
  root.appendChild(bar);

  // go-tos
  root.appendChild(el('div', 'mr-h3', 'My go-tos'));
  if (!S.gotos.length) root.appendChild(el('div', 'mr-note', 'No go-tos yet. Star <b>☆</b> any recipe, like your captions, your opening title or a camera move, and the editor uses it on every video. Keep it to a few.'));
  else {
    const g = el('div', 'mr-gotos');
    for (const key of S.gotos) {
      const it = el('div', 'mr-goto'), mine = key.startsWith('mine:') ? S.recipes.find(r => r.id === key.slice(5)) : null;
      const mini = el('div', 'mini');
      if (mine) mini.appendChild(thumb(mine.frame, 48, seeOn)); else mini.innerHTML = sketch(key.slice(7));
      it.appendChild(mini);
      it.insertAdjacentHTML('beforeend', `<div><div class="k">★ ${esc(GNAME[groupOfKey(key)] || '')}</div><div class="v">${esc(keyName(key))}</div></div>`);
      it.onclick = () => mine ? openBuilder({mine}) : document.querySelector(`.card[data-k="${key.slice(7)}"]`)?.scrollIntoView({block: 'center', behavior: 'smooth'});
      g.appendChild(it);
    }
    root.appendChild(g);
    if (S.gotos.length > 6) root.appendChild(el('div', 'mr-sub', 'Go-tos work best when there are only a few.'));
  }

  // scenes
  root.appendChild(el('div', 'mr-h3', 'My scenes'));
  root.appendChild(el('div', 'mr-sub', 'The places you film. A photo from where you set up, or a frame from one of your videos.'));
  const sr = el('div', 'mr-row');
  for (const s of S.scenes) {
    const c = el('div', 'mr-card mr-scene'), pic = el('div', 'mr-pic');
    const img = new Image(); img.src = sceneUrl(s, 'still.jpg'); pic.appendChild(img); c.appendChild(pic);
    const cut = {ready: 'ready, “behind me” works', working: 'cutting you out…', failed: 'couldn’t make one (everything else works)', none: 'not made'}[s.cutout_status] || 'not made';
    c.insertAdjacentHTML('beforeend', `<h4>${esc(s.name)}</h4><div class="stat">Head: <b>${s.head ? 'found' : 'not set'}</b><br>Cutout: ${cut}</div>
      <div class="acts"><button class="mr-btn" data-mr="head" data-scene="${esc(s.id)}">${s.head ? 'Adjust head' : 'Mark my head'}</button><button class="mr-btn x" data-mr="delscene" data-scene="${esc(s.id)}" title="Delete scene">✕</button></div>`);
    sr.appendChild(c);
  }
  sr.appendChild(el('button', 'mr-add', '+ Add a scene<br><small style="font-weight:400">photo or video frame</small>')).dataset.mr = 'addscene';
  root.appendChild(sr);

  // saved versions, same categories as the menu; variations run across one row
  if (S.recipes.length) {
    root.appendChild(el('div', 'mr-h3', 'Saved versions'));
    for (const [gid, gname] of GROUPS) {
      const list = S.recipes.filter(r => r.group === gid);
      if (!list.length) continue;
      root.appendChild(el('div', 'mr-sub', `<b style="color:var(--ink);font-size:15px">${esc(gname)}</b>`));
      const fams = [...new Set(list.map(r => r.from || ''))];
      for (const fam of fams) {
        const items = list.filter(r => (r.from || '') === fam).sort((a, b) => isGoto('mine:' + b.id) - isGoto('mine:' + a.id));
        const head = el('div', 'mr-fam', `<b>${esc(fam ? RNAME(fam) : 'From blank')}</b><span>${items.length} version${items.length === 1 ? '' : 's'}</span>${fam && LAYOUTS[fam] ? `<button data-mr="newver" data-recipe="${esc(fam)}">+ New version</button>` : ''}`);
        root.appendChild(head);
        const row = el('div', 'mr-row');
        items.forEach(r => row.appendChild(savedCard(r)));
        root.appendChild(row);
      }
    }
  }
  root.appendChild(el('div', 'mr-note', '<b>Everything else is open.</b> Graphics, proof, B-roll and one-off moments get picked or invented beat by beat. Use “Add to my edit” on any recipe when you want something specific.'));
}
function savedCard(r) {
  const key = 'mine:' + r.id, c = el('div', 'mr-card'); c.dataset.mine = r.id;
  if (minePicks.includes(r.id)) c.classList.add('sel');
  const pic = el('div', 'mr-pic'); pic.appendChild(thumb(r.frame, 118, seeOn));
  const star = el('button', 'mr-star' + (isGoto(key) ? ' on' : ''), isGoto(key) ? '★ Go-to' : '☆ Go-to'); star.dataset.mrStar = key; pic.appendChild(star);
  c.appendChild(pic);
  c.insertAdjacentHTML('beforeend', `<h4>${esc(r.name)}</h4><div class="meta">${isGoto(key) ? 'Your go-to' : 'Saved version'} · made on ${esc(sceneOf(r.frame.scene).name)}</div>
    <div class="acts"><button class="mr-btn dark" data-mr="adjust" data-id="${esc(r.id)}">Adjust</button><button class="mr-btn" data-mr="pick" data-id="${esc(r.id)}">${minePicks.includes(r.id) ? 'Added' : 'Add to my edit'}</button><button class="mr-btn x" data-mr="delrecipe" data-id="${esc(r.id)}" title="Delete">✕</button></div>`);
  return c;
}

/* ---------- the menu's own cards: star any recipe, try placeable ones ---------- */
function decorateCards() {
  document.querySelectorAll('.card[data-k]').forEach(card => {
    const k = card.dataset.k, key = 'recipe:' + k, sk = card.querySelector('.sk');
    let star = sk.querySelector('.mr-star');
    if (!star) { star = el('button', 'mr-star'); star.dataset.mrStar = key; star.type = 'button'; sk.appendChild(star); }
    star.classList.toggle('on', isGoto(key)); star.textContent = isGoto(key) ? '★ Go-to' : '☆ Go-to';
    star.title = isGoto(key) ? 'Used on every video. Click to unstar.' : 'Use this on every video';
    const n = S.recipes.filter(r => r.from === k).length;
    let has = card.querySelector('.mr-has');
    if (n && !has) { has = el('div', 'mr-has'); card.querySelector('h3').after(has); }
    if (has) { has.textContent = n ? `You have ${n} version${n === 1 ? '' : 's'} in My recipes` : ''; has.style.display = n ? '' : 'none'; }
    if (LAYOUTS[k] && !card.querySelector('.mr-try')) {
      const t = el('button', 'mr-try', 'Try on my shot'); t.type = 'button'; t.dataset.mr = 'try'; t.dataset.recipe = k;
      card.querySelector('.add').before(t);
    }
  });
}

/* ---------- clicks (scoped to our own data-mr buttons) ---------- */
document.addEventListener('click', async e => {
  const star = e.target.closest('[data-mr-star]');
  if (star) { e.stopPropagation(); return toggleGoto(star.dataset.mrStar); }
  const b = e.target.closest('[data-mr]'); if (!b) return;
  const act = b.dataset.mr;
  if (act === 'seeon') { const s = e.target.closest('button[data-scene]'); if (s) { seeOn = s.dataset.scene; renderMine(); } return; }
  if (!LIVE && act !== 'seeon') return say('Ask the editor to “open the recipes” to try recipes on your shot.');
  if (act === 'try' || act === 'newver') return openBuilder({recipeId: b.dataset.recipe});
  if (act === 'blank') return openBuilder({blank: true});
  if (act === 'adjust') { const r = S.recipes.find(x => x.id === b.dataset.id); if (r) openBuilder({mine: r}); return; }
  if (act === 'pick') { const id = b.dataset.id; minePicks = minePicks.includes(id) ? minePicks.filter(x => x !== id) : [...minePicks, id]; keepPicks(); renderMine(); render(); return; }
  if (act === 'delrecipe') { const r = S.recipes.find(x => x.id === b.dataset.id); if (r && confirm(`Delete “${r.name}”? This removes its file from My recipes.`)) { try { await api('/api/recipe/delete', {id: r.id}); minePicks = minePicks.filter(x => x !== r.id); keepPicks(); refreshAll(); } catch (er) { say(er.message); } } return; }
  if (act === 'addscene') return openAddScene();
  if (act === 'head') return openHead(b.dataset.scene);
  if (act === 'delscene') { const s = S.scenes.find(x => x.id === b.dataset.scene); if (s && confirm(`Delete the “${s.name}” scene? Recipes made on it will open on the sketch.`)) { try { await api('/api/scene/delete', {id: s.id}); refreshAll(); } catch (er) { say(er.message); } } return; }
});

/* ---------- builder (same page, slides over the menu) ---------- */
const sheet = el('div', 'mr-sheet', `
  <div class="mr-top">
    <button class="mr-back" data-b="back">← Recipes</button>
    <div class="mr-ttl"><b data-b="title"></b><span data-b="sub"></span></div>
    <span class="mr-lab">Scene</span><div class="mr-seg" data-b="scenes"></div>
    <span class="mr-lab">Framing</span><div class="mr-seg" data-b="framing"></div>
    <button class="mr-btn" data-b="addtext">+ Text</button>
    <button class="mr-btn" data-b="addcard">+ Card</button>
    <button class="mr-btn dark" data-b="guides">Guides</button>
    <button class="mr-btn" data-b="undo">Undo</button>
    <button class="mr-btn" data-b="savevar">Save as variation</button>
    <button class="mr-btn hot" data-b="save">Save as my recipe</button>
  </div>
  <div class="mr-body"><div class="mr-stagewrap"><div class="mr-stage"></div></div><div class="mr-panel"></div></div>`);
document.body.appendChild(sheet);
const stage = $('.mr-stage', sheet), panel = $('.mr-panel', sheet), q = (n) => $(`[data-b="${n}"]`, sheet);
const B = {frame: null, from: null, mineId: null, name: '', group: null, selected: null, editing: null, guides: true, scale: .3, hist: []};

function openBuilder({recipeId, mine, blank}) {
  if (!LIVE) return;
  if (mine) { B.frame = clone(mine.frame); B.frame.layers = withIds(B.frame.layers); B.from = mine.from; B.mineId = mine.id; B.name = mine.name; B.group = mine.group; if (B.frame.scene !== 'sketch' && sceneOf(B.frame.scene).id !== B.frame.scene) B.frame.scene = 'sketch'; }
  else if (blank) { B.frame = {scene: defaultScene(), zoom: 1, layers: withIds([{text: 'Your title', size: 120, x: 60, y: 300, w: 960}])}; B.from = null; B.mineId = null; B.name = 'New recipe'; B.group = null; }
  else { B.frame = startFrame(recipeId, defaultScene()); B.from = recipeId; B.mineId = null; B.name = RNAME(recipeId); B.group = RGROUP(recipeId); }
  B.selected = null; B.editing = null; B.hist = [JSON.stringify(B.frame)];
  sheet.classList.add('open'); document.body.classList.add('mr-building');
  renderTop(); fit(); renderPanel();
}
function closeBuilder() { if (B.editing) layerDom(B.editing)?.blur(); sheet.classList.remove('open'); document.body.classList.remove('mr-building'); }
function renderTop() {
  q('title').textContent = B.mineId ? B.name : (B.from ? RNAME(B.from) : 'New recipe');
  q('sub').textContent = B.mineId ? `My recipe${B.from ? ' · from ' + RNAME(B.from) : ''}` : (B.from ? 'Recipe on your shot · drag anything' : 'Start from blank · add text and place it');
  const opts = [...S.scenes, SKETCH];
  q('scenes').innerHTML = opts.map(s => `<button data-scene="${esc(s.id)}" class="${B.frame.scene === s.id ? 'on' : ''}">${esc(s.name)}</button>`).join('');
  q('framing').innerHTML = FRAMINGS.map(f => `<button data-z="${f.z}" class="${Math.abs(f.z - B.frame.zoom) < .01 ? 'on' : ''}">${f.n}</button>`).join('');
  q('save').textContent = B.mineId ? 'Save' : 'Save as my recipe';
  q('savevar').style.display = B.mineId ? '' : 'none';
  q('guides').classList.toggle('dark', B.guides);
}
sheet.addEventListener('click', e => {
  const b = e.target.closest('[data-b]'); if (!b) return;
  const a = b.dataset.b;
  if (a === 'back') return closeBuilder();
  if (a === 'scenes') {
    const s = e.target.closest('button[data-scene]'); if (!s || s.dataset.scene === B.frame.scene) return;
    B.frame.layers = layersOn(B.frame, s.dataset.scene).map(l => Object.assign({}, l)); B.frame.scene = s.dataset.scene; seeOn = s.dataset.scene;
    changed(); renderTop(); renderStage(); renderReadout(); renderPanel(); return;
  }
  if (a === 'framing') {
    const f = e.target.closest('button[data-z]'); if (!f) return;
    const sc = sceneOf(B.frame.scene), was = headBox(sc, B.frame.zoom), z = +f.dataset.z, now = headBox(sc, z);
    B.frame.layers.forEach(l => { if (l.anchor === 'head') l.y = RD(l.y + (now.y - was.y)); });
    B.frame.zoom = z; changed(); renderTop(); renderStage(); renderReadout(); return;
  }
  if (a === 'addcard') {
    const l = withIds([PIECES.card.make()])[0]; if (!canBehind(sceneOf(B.frame.scene))) l.z = 'front';
    B.frame.layers.unshift(l); B.selected = l.id; changed(); renderStage(); renderPanel(); return;
  }
  if (a === 'addtext') { const l = withIds([{text: 'New text', size: 90, x: 90, y: 300, w: 900}])[0]; B.frame.layers.push(l); B.selected = l.id; changed(); renderStage(); renderPanel(); setTimeout(() => startEdit(l.id), 30); return; }
  if (a === 'guides') { B.guides = !B.guides; renderTop(); renderStage(); return; }
  if (a === 'undo') return undo();
  if (a === 'save') return askSave(B.mineId ? 'update' : 'new');
  if (a === 'savevar') return askSave('variation');
});
function fit() {
  const wrap = $('.mr-stagewrap', sheet), aw = wrap.clientWidth - 32, ah = wrap.clientHeight - 32;
  B.scale = Math.max(.12, Math.min(aw / W, ah / H));
  stage.style.width = RD(W * B.scale) + 'px'; stage.style.height = RD(H * B.scale) + 'px'; renderStage();
}
new ResizeObserver(() => { if (sheet.classList.contains('open')) fit(); }).observe($('.mr-stagewrap', sheet));
const layerDom = (id) => stage.querySelector(`.mr-ly[data-id="${id}"]`);
const sel = () => B.frame.layers.find(l => l.id === B.selected) || null;
function renderStage() {
  if (B.editing) return;
  const s = B.scale; stage.innerHTML = '';
  const fr = buildFrame(B.frame); fr.style.transform = `scale(${s})`; fr.style.setProperty('--hov', (2 / s) + 'px'); stage.appendChild(fr);
  if (B.guides) {
    const sc = sceneOf(B.frame.scene), hb = headBox(sc, B.frame.zoom);
    const Z = SAFE();
    const mid = H - Z.top - Z.bottom;
    fr.insertAdjacentHTML('beforeend', `<div class="mr-ov mr-safe" style="top:0;height:${Z.top}px"><span style="bottom:14px">top bar · keep words out</span></div>
      <div class="mr-ov mr-safe" style="top:${H - Z.bottom}px;height:${Z.bottom}px"><span style="top:16px">your caption and music cover this</span></div>
      <div class="mr-ov mr-safe side" style="top:${Z.top}px;height:${Z.buttons_top - Z.top}px;left:${W - Z.right}px;width:${Z.right}px"></div>
      <div class="mr-ov mr-safe side" style="top:${Z.buttons_top}px;height:${H - Z.bottom - Z.buttons_top}px;left:${W - Z.buttons_w}px;width:${Z.buttons_w}px"><span style="right:46px">like · comment · share</span></div>
      <div class="mr-ov mr-safe side" style="top:${Z.top}px;height:${mid}px;left:0;width:${Z.left}px"></div>
      ${sc.sketch || sc.head ? `<div class="mr-ov mr-headbox" style="left:${hb.x}px;top:${hb.y}px;width:${hb.w}px;height:${hb.h}px"></div>` : ''}`);
  }
  fr.insertAdjacentHTML('beforeend', `<div class="mr-ov mr-guide" data-gv style="display:none;top:0;width:${2 / s}px;height:${H}px"></div><div class="mr-ov mr-guide" data-gh style="display:none;left:0;height:${2 / s}px;width:${W}px"></div>`);
  drawSel();
}
function drawSel() {
  const fr = stage.querySelector('.mr-frame'); if (!fr) return;
  fr.querySelector('.mr-sel')?.remove();
  const l = sel(); if (!l) return; const d = layerDom(l.id); if (!d) return;
  const s = B.scale, b = 2 / s, hs = 18 / s, box = el('div', 'mr-ov mr-sel');
  Object.assign(box.style, {left: (l.x - 6 / s) + 'px', top: (l.y - 6 / s) + 'px', width: (d.offsetWidth + 12 / s) + 'px', height: (d.offsetHeight + 12 / s) + 'px', borderWidth: b + 'px', transform: `rotate(${l.rot || 0}deg)`});
  box.innerHTML = `<div class="mr-hdl se" data-h="scale" style="width:${hs}px;height:${hs}px;right:${-hs / 2}px;bottom:${-hs / 2}px;border-width:${b}px"></div><div class="mr-hdl e" data-h="width" style="width:${hs * .6}px;height:${hs * 1.6}px;right:${-hs * .3}px;top:calc(50% - ${hs * .8}px);border-width:${b}px"></div>`;
  fr.appendChild(box);
}
function updateLayer(l) {
  const d = layerDom(l.id); if (!d) return renderStage();
  styleLayer(d, Object.assign({}, l, {z: l.z === 'behind' && canBehind(sceneOf(B.frame.scene)) ? 'behind' : 'front'}));
  if (B.editing !== l.id && pieceOf(l).text) d.innerHTML = rich(l.text);
  drawSel(); renderReadout();
}
let drag = null, lastDown = {id: null, t: 0};
const toFrame = (e) => { const r = stage.getBoundingClientRect(); return {x: (e.clientX - r.left) / B.scale, y: (e.clientY - r.top) / B.scale}; };
stage.addEventListener('pointerdown', e => {
  if (B.editing) { if (e.target.closest('.mr-ly.editing')) return; layerDom(B.editing)?.blur(); }
  const p = toFrame(e), h = e.target.closest('.mr-hdl'), ly = e.target.closest('.mr-ly');
  if (h && sel()) { const l = sel(); drag = {mode: h.dataset.h, id: l.id, p0: p, o: {w: l.w, h: l.h, size: l.size, ow: layerDom(l.id).offsetWidth}}; }
  else if (ly) {
    const id = ly.dataset.id, t = performance.now();
    if (lastDown.id === id && t - lastDown.t < 380 && pieceOf(B.frame.layers.find(x => x.id === id) || {}).text) { lastDown = {id: null, t: 0}; startEdit(id); e.preventDefault(); return; }
    lastDown = {id, t};
    if (B.selected !== id) { B.selected = id; drawSel(); renderPanel(); }
    const l = sel(); drag = {mode: 'move', id, p0: p, o: {x: l.x, y: l.y}};
  } else { if (B.selected) { B.selected = null; drawSel(); renderPanel(); } return; }
  drag.moved = false; stage.setPointerCapture(e.pointerId); e.preventDefault();
});
stage.addEventListener('pointermove', e => {
  if (!drag) return;
  const p = toFrame(e), dx = p.x - drag.p0.x, dy = p.y - drag.p0.y;
  if (!drag.moved && Math.hypot(dx, dy) < 3 / B.scale) return; drag.moved = true;
  const l = B.frame.layers.find(x => x.id === drag.id), d = layerDom(l.id), gv = stage.querySelector('[data-gv]'), gh = stage.querySelector('[data-gh]');
  gv.style.display = gh.style.display = 'none';
  if (drag.mode === 'move') {
    l.x = RD(drag.o.x + dx); l.y = RD(drag.o.y + dy);
    if (!e.altKey) {
      const bw = d.offsetWidth, bh = d.offsetHeight, hb = headBox(sceneOf(B.frame.scene), B.frame.zoom);
      for (const t of [540, hb.x + hb.w / 2]) if (Math.abs(l.x + bw / 2 - t) < 14) { l.x = RD(t - bw / 2); gv.style.display = 'block'; gv.style.left = t + 'px'; break; }
      for (const t of [{v: SAFE().top, top: true}, {v: H - SAFE().bottom}, {v: hb.y}]) {
        const edge = t.top ? l.y : l.y + bh;
        if (Math.abs(edge - t.v) < 14) { l.y = RD(t.top ? t.v : t.v - bh); gh.style.display = 'block'; gh.style.top = t.v + 'px'; break; }
      }
    }
  } else if (drag.mode === 'scale' && !pieceOf(l).text) { l.w = Math.max(40, RD(drag.o.w + dx)); l.h = Math.max(40, RD(drag.o.h + dy)); }
  else if (drag.mode === 'scale') { const k = Math.max(.15, (drag.o.ow + dx) / drag.o.ow); l.size = Math.max(16, RD(drag.o.size * k)); l.w = Math.max(60, RD(drag.o.w * k)); }
  else { l.w = Math.max(60, RD(drag.o.w + dx)); }
  updateLayer(l);
});
function endDrag() { if (!drag) return; const m = drag.moved; drag = null; stage.querySelectorAll('.mr-guide').forEach(g => g.style.display = 'none'); if (m) { changed(); renderPanel(); } }
stage.addEventListener('pointerup', endDrag); stage.addEventListener('pointercancel', endDrag);
function startEdit(id) {
  B.selected = id; drawSel(); renderPanel();
  const d = layerDom(id), l = sel(); B.editing = id; d.classList.add('editing');
  try { d.contentEditable = 'plaintext-only'; } catch (e) {}
  if (d.contentEditable !== 'plaintext-only') d.contentEditable = 'true';
  d.textContent = l.text; d.focus();
  const r = document.createRange(); r.selectNodeContents(d); getSelection().removeAllRanges(); getSelection().addRange(r);
  d.addEventListener('input', () => { l.text = d.innerText.replace(/\n$/, ''); drawSel(); const ta = $('[data-p="text"]', panel); if (ta) ta.value = l.text; });
  d.addEventListener('keydown', ev => { if (ev.key === 'Escape') { ev.preventDefault(); d.blur(); } ev.stopPropagation(); });
  d.addEventListener('blur', () => { l.text = d.innerText.replace(/\n$/, '') || ' '; B.editing = null; changed(); renderStage(); renderPanel(); }, {once: true});
}
let histT = null;
function changed() { clearTimeout(histT); histT = setTimeout(checkpoint, 300); }
function checkpoint() { clearTimeout(histT); histT = null; const j = JSON.stringify(B.frame); if (B.hist[B.hist.length - 1] !== j) B.hist.push(j); }
function undo() { if (histT) checkpoint(); if (B.hist.length < 2) return say('Nothing to undo'); B.hist.pop(); B.frame = JSON.parse(B.hist[B.hist.length - 1]); if (!sel()) B.selected = null; renderTop(); renderStage(); renderPanel(); }
document.addEventListener('keydown', e => {
  if (!sheet.classList.contains('open') || document.querySelector('.mr-modal.open')) return;
  const t = e.target; if (t.matches?.('input,textarea,select') || t.isContentEditable) return;
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); return undo(); }
  const l = sel(); if (!l) return;
  const step = e.shiftKey ? 20 : 2, mv = {ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step]}[e.key];
  if (mv) { e.preventDefault(); l.x += mv[0]; l.y += mv[1]; updateLayer(l); changed(); }
  else if (e.key === 'Backspace' || e.key === 'Delete') { e.preventDefault(); B.frame.layers = B.frame.layers.filter(x => x !== l); B.selected = null; changed(); renderStage(); renderPanel(); }
  else if (e.key === 'Enter' && pieceOf(l).text) { e.preventDefault(); startEdit(l.id); }
  else if (e.key === 'Escape') { B.selected = null; drawSel(); renderPanel(); }
});
function renderPanel() {
  const l = sel(), sc = sceneOf(B.frame.scene);
  if (!l) {
    panel.innerHTML = `<h4>Make it yours</h4><div class="mr-empty"><b>Drag</b> anything to move it.<br><b>Corner dot</b> resizes, <b>side tab</b> rewraps.<br><b>Double-click</b> to change the words.<br>Put *stars* around a word to make it slanted.<br><br>Switch <b>Scene</b> up top to check it in your other spots. Fonts and colors come from your style.${sc.sketch ? '<br><br>This is the sketch. <b>+ Add a scene</b> on the menu to work on a real shot of you.' : ''}</div>`;
    return;
  }
  const sw = (field, same) => (same ? `<button class="same ${l[field] === 'same' ? 'on' : ''}" data-v="same" title="Same as the text"></button>` : '') +
    Object.keys(COLOR_LABEL).map(k => `<button data-v="${k}" class="${l[field] === k ? 'on' : ''}" style="background:${hex(k)}" title="${COLOR_LABEL[k]}"></button>`).join('');
  const seg = (field, opts) => opts.map(([v, label, dis]) => `<button data-v="${v}" class="${String(l[field]) === v ? 'on' : ''}" ${dis ? 'disabled title="' + dis + '"' : ''}>${label}</button>`).join('');
  const piece = pieceOf(l), card = !piece.text;
  // one row per control the piece type lists in PIECES
  const ROWS = {
    text: () => `<textarea class="mr-txt" data-p="text">${esc(l.text)}</textarea><p class="mr-hint" style="margin:4px 0 0">*word* = slanted callout</p>`,
    role: () => `<div class="mr-roles" data-p="role">${Object.entries(ROLE_LABEL).map(([k, n]) => `<button data-v="${k}" class="${l.role === k ? 'on' : ''}" style="font-family:${fontStack(k).replace(/"/g, "'")};font-weight:${weightOf(k)}">${n}</button>`).join('')}</div>`,
    size: () => `<div class="mr-r"><span class="l">Size</span><input type="range" data-p="size" min="20" max="420" value="${l.size}"><span class="v">${l.size}px</span></div>`,
    rot: () => `<div class="mr-r"><span class="l">Tilt</span><input type="range" data-p="rot" min="-15" max="15" step=".5" value="${l.rot || 0}"><span class="v">${l.rot || 0}°</span></div>`,
    corners: () => `<div class="mr-r"><span class="l">Corners</span><input type="range" data-p="radius" min="0" max="200" value="${l.radius || 0}"><span class="v">${l.radius || 0}px</span></div>`,
    opacity: () => `<div class="mr-r"><span class="l">See-through</span><input type="range" data-p="opacity" min="30" max="100" value="${RD((l.opacity == null ? 1 : l.opacity) * 100)}"><span class="v">${RD((l.opacity == null ? 1 : l.opacity) * 100)}%</span></div>`,
    color: () => `<div class="mr-r"><span class="l">${card ? 'Fill' : 'Color'}</span><div class="mr-sw" data-p="color">${sw('color')}</div></div>`,
    accent: () => `<div class="mr-r"><span class="l">Callout</span><div class="mr-sw" data-p="accent">${sw('accent', true)}</div></div>`,
    align: () => `<div class="mr-r"><span class="l">Align</span><div class="mr-seg" data-p="align">${seg('align', [['left', 'Left'], ['center', 'Center'], ['right', 'Right']])}</div></div>`,
    z: () => `<div class="mr-r"><span class="l">Layer</span><div class="mr-seg" data-p="z">${seg('z', [['front', 'In front of me'], ['behind', 'Behind me', canBehind(sc) ? '' : 'Needs a cutout of you on this scene']])}</div></div>`,
    anchor: () => `<div class="mr-r"><span class="l">Follows</span><div class="mr-seg" data-p="anchor">${seg('anchor', [['head', 'My head'], ['screen', 'The screen']])}</div></div>`,
    kind: () => `<div class="mr-r"><span class="l">Kind</span><div class="mr-seg" data-p="kind">${seg('kind', [['title', 'Title'], ['caption', 'Caption']])}</div></div>`,
    shadow: () => `<div class="mr-r"><span class="l">${card ? 'Shadow' : 'Glow'}</span><div class="mr-seg" data-p="shadow">${seg('shadow', [['false', 'Off'], ['true', 'On']])}</div></div>`
  };
  panel.innerHTML = `<h4>${piece.label}</h4>${card ? '<p class="mr-hint">Corner dot resizes. Put text on it with + Text; set both to the same layer.</p>' : ''}` + piece.controls.map(c => ROWS[c]()).join('') +
    `<div class="mr-read" data-p="read"></div><div class="mr-r" style="gap:6px"><button class="mr-btn" data-p="center">Center</button><button class="mr-btn" data-p="dup">Duplicate</button><button class="mr-btn" data-p="del">Delete</button></div>`;
  const set = (patch) => { Object.assign(l, patch); updateLayer(l); changed(); };
  const slider = (name, apply, unit) => { const i = $(`[data-p="${name}"]`, panel); if (i) i.oninput = e => { apply(+e.target.value); e.target.nextElementSibling.textContent = e.target.value + unit; }; };
  const t = $('[data-p="text"]', panel); if (t) t.oninput = e => set({text: e.target.value});
  slider('size', v => set({w: Math.max(60, RD(l.w * v / l.size)), size: v}), 'px');
  slider('rot', v => set({rot: v}), '°');
  slider('radius', v => set({radius: v}), 'px');
  slider('opacity', v => set({opacity: v / 100}), '%');
  for (const f of ['role', 'color', 'accent', 'align', 'z', 'anchor', 'kind', 'shadow']) {
    const box = $(`[data-p="${f}"]`, panel); if (!box) continue;
    box.onclick = e => { const b = e.target.closest('button[data-v]'); if (!b || b.disabled) return; set({[f]: f === 'shadow' ? b.dataset.v === 'true' : b.dataset.v}); renderPanel(); };
  }
  $('[data-p="center"]', panel).onclick = () => set({x: RD(540 - layerDom(l.id).offsetWidth / 2)});
  $('[data-p="dup"]', panel).onclick = () => { const c = Object.assign(clone(l), {id: uid(), x: l.x + 30, y: l.y + 30}); B.frame.layers.push(c); B.selected = c.id; changed(); renderStage(); renderPanel(); };
  $('[data-p="del"]', panel).onclick = () => { B.frame.layers = B.frame.layers.filter(x => x !== l); B.selected = null; changed(); renderStage(); renderPanel(); };
  renderReadout();
}
function renderReadout() {
  const r = $('[data-p="read"]', panel), l = sel(); if (!r || !l) return; const d = layerDom(l.id); if (!d) return;
  const hb = headBox(sceneOf(B.frame.scene), B.frame.zoom), h = d.offsetHeight, w = zoneWarn(inkOf(d, stage.querySelector('.mr-frame'), B.scale));
  const rel = l.y + h <= hb.y ? `${RD(hb.y - (l.y + h))}px above your head` : (l.y >= hb.y + hb.h ? `${RD(l.y - (hb.y + hb.h))}px below your chin` : 'level with your head');
  r.innerHTML = `<b>x ${l.x} · y ${l.y}</b> · ${pieceOf(l).text ? l.size + 'px' : l.w + '×' + l.h}<br>${rel}` + (w.length ? `<br><span class="mr-warn">⚠ ${w.join(' · ')}</span>` : '');
}

/* ---------- modals ---------- */
function modal(html) {
  const m = el('div', 'mr-modal open', `<div class="box">${html}</div>`); document.body.appendChild(m);
  m.addEventListener('click', e => { if (e.target === m || e.target.closest('[data-close]')) m.remove(); });
  m.addEventListener('keydown', e => { if (e.key === 'Escape') m.remove(); });
  return m;
}
function askSave(mode) {
  if (B.editing) layerDom(B.editing)?.blur();
  const cur = S.recipes.find(r => r.id === B.mineId);
  if (mode === 'update' && cur) return doSave({name: cur.name, replace: cur.id, group: cur.group, goto: false}, 'update');
  let name = B.from ? `My ${RNAME(B.from).toLowerCase()}` : 'My title';
  if (mode === 'variation') { const root = cur.name.replace(/ · [B-Z]$/, ''), taken = new Set(S.recipes.map(r => r.name)); name = [...'BCDEFGHIJKLMNOPQRSTUVWXYZ'].map(c => `${root} · ${c}`).find(x => !taken.has(x)) || root + ' · new'; }
  const group = B.group;
  const m = modal(`<h3>${mode === 'variation' ? 'Save as a variation' : 'Save as my recipe'}</h3>
    <p class="mr-hint">${mode === 'variation' ? 'Keeps the original and adds this one next to it.' : 'Saved as a small file in Recipes/My recipes.'}</p>
    <label class="f">Name</label><input type="text" data-m="name" value="${esc(name)}">
    ${group ? '' : `<label class="f">What is it?</label><select data-m="group">${GROUPS.map(g => `<option value="${g[0]}">${esc(g[1])}</option>`).join('')}</select>`}
    <label class="check"><input type="checkbox" data-m="goto"> <span data-m="gotolbl"></span></label>
    <div class="btns"><button class="mr-btn" data-close>Cancel</button><button class="mr-btn hot" data-m="go">Save</button></div>`);
  const groupNow = () => group || $('[data-m="group"]', m).value;
  const label = () => {
    const g = groupNow(), one = S.one_per_group.includes(g), ex = one ? gotoInGroup(g) : null;
    $('[data-m="gotolbl"]', m).textContent = `Make it my go-to for ${GNAME[g].toLowerCase()}` + (ex ? ` (replaces “${keyName(ex)}”)` : '');
    $('[data-m="goto"]', m).checked = one ? !ex : false;
  };
  label(); $('[data-m="group"]', m)?.addEventListener('change', label);
  const go = () => doSave({name: $('[data-m="name"]', m).value, group: groupNow(), goto: $('[data-m="goto"]', m).checked}, mode, m);
  $('[data-m="go"]', m).onclick = go;
  $('[data-m="name"]', m).addEventListener('keydown', e => { if (e.key === 'Enter') go(); });
  setTimeout(() => { const i = $('[data-m="name"]', m); i.focus(); i.select(); }, 20);
}
async function doSave({name, replace, group, goto}, mode, m) {
  const fr = stage.querySelector('.mr-frame');
  const layers = B.frame.layers.map(l => { const c = Object.assign({}, l), d = layerDom(l.id); delete c.id; const ink = d && fr ? inkOf(d, fr, B.scale) : null; if (ink) c.ink = ink; else delete c.ink; return c; });
  try {
    const j = await api('/api/recipe', {name, from: B.from, group, replace, goto, frame: {scene: B.frame.scene, zoom: B.frame.zoom, layers}});
    m?.remove(); closeBuilder(); refreshAll(j.saved);
    say(mode === 'update' ? `Updated “${name}”` : goto ? `Saved “${name}” as a go-to` : `Saved “${name}”`);
  } catch (e) { say(e.message); }
}
function openAddScene() {
  const m = modal(`<h3>Add a scene</h3>
    <p class="mr-hint">A photo of where you film, taken from your usual camera spot (phone upright), or a frame from one of your videos. The editor finds your head and cuts you out so text can sit behind you.</p>
    <label class="f">Name</label><input type="text" data-m="name" placeholder="Desk, Kitchen, Car…">
    <label class="mr-drop">Choose a photo or video<input type="file" data-m="file" accept="image/*,video/*"></label>
    <div class="mr-prev" data-m="prev"></div>
    <div class="btns"><button class="mr-btn" data-close>Cancel</button><button class="mr-btn hot" data-m="go" disabled>Add scene</button></div>`);
  let dataUrl = null, video = null;
  const prev = $('[data-m="prev"]', m), go = $('[data-m="go"]', m);
  const fromCanvas = (src, w, h) => { const k = Math.min(1, 2400 / Math.max(w, h)), c = document.createElement('canvas'); c.width = RD(w * k); c.height = RD(h * k); c.getContext('2d').drawImage(src, 0, 0, c.width, c.height); return c.toDataURL('image/jpeg', .9); };
  $('[data-m="file"]', m).addEventListener('change', e => {
    const file = e.target.files[0]; if (!file) return;
    if (!$('[data-m="name"]', m).value) $('[data-m="name"]', m).value = file.name.replace(/\.[^.]+$/, '').slice(0, 30);
    const url = URL.createObjectURL(file); dataUrl = null; go.disabled = true; prev.innerHTML = '';
    if (file.type.startsWith('video/')) {
      prev.innerHTML = `<video muted playsinline preload="auto" src="${url}"></video><div class="mr-r" style="width:100%"><input type="range" min="0" max="1" step=".04" value="0"><span class="v">0.0s</span></div><button class="mr-btn">Use this frame</button>`;
      video = $('video', prev); const rng = $('input', prev);
      video.onloadedmetadata = () => { rng.max = video.duration; video.currentTime = Math.min(1, video.duration / 2); };
      video.onseeked = () => { rng.value = video.currentTime; $('.v', prev).textContent = video.currentTime.toFixed(1) + 's'; };
      video.onerror = () => say('This browser can’t play that file. Take a photo instead, or ask the editor to add a frame from it.');
      rng.oninput = () => { video.currentTime = +rng.value; };
      $('button', prev).onclick = () => { if (!video.videoWidth) return say('That video hasn’t loaded yet'); dataUrl = fromCanvas(video, video.videoWidth, video.videoHeight); go.disabled = false; say('Frame picked'); };
    } else {
      const img = new Image();
      img.onload = () => { dataUrl = fromCanvas(img, img.naturalWidth, img.naturalHeight); prev.innerHTML = ''; prev.appendChild(img); go.disabled = false; };
      img.onerror = () => { const fr = new FileReader(); fr.onload = () => { dataUrl = fr.result; prev.textContent = 'Preview not available in this browser; the editor will still read it.'; go.disabled = false; }; fr.readAsDataURL(file); };
      img.src = url;
    }
  });
  go.onclick = async () => {
    const name = $('[data-m="name"]', m).value.trim(); if (!name) return say('Give the scene a name');
    go.disabled = true; go.textContent = 'Adding…';
    try { const j = await api('/api/scene', {name, image: dataUrl}); seeOn = j.saved; m.remove(); refreshAll(); say(`Added “${name}”. Cutting you out now.`); }
    catch (e) { say(e.message); go.disabled = false; go.textContent = 'Add scene'; }
  };
}
function openHead(id) {
  const s = S.scenes.find(x => x.id === id); if (!s) return;
  const m = modal(`<h3>Mark your head</h3><p class="mr-hint">Drag the outline over your head, hair included. The corner dot resizes it. Placements that follow your head use this.</p>
    <div class="mr-headstage" style="width:270px;height:480px"><img src="${sceneUrl(s, 'still.jpg')}"><div class="mr-headbox2"><i></i></div></div>
    <div class="btns"><button class="mr-btn" data-close>Cancel</button><button class="mr-btn hot" data-m="go">Save</button></div>`);
  const k = 270 / W, box = $('.mr-headbox2', m), hd = Object.assign({}, s.head || SKETCH.head);
  const draw = () => Object.assign(box.style, {left: hd.x * k + 'px', top: hd.y * k + 'px', width: hd.w * k + 'px', height: hd.h * k + 'px'});
  draw(); let dg = null;
  box.addEventListener('pointerdown', e => { dg = {resize: e.target.tagName === 'I', x: e.clientX, y: e.clientY, o: Object.assign({}, hd)}; box.setPointerCapture(e.pointerId); e.preventDefault(); });
  box.addEventListener('pointermove', e => { if (!dg) return; const dx = (e.clientX - dg.x) / k, dy = (e.clientY - dg.y) / k;
    if (dg.resize) { hd.w = Math.max(60, RD(dg.o.w + dx)); hd.h = Math.max(60, RD(dg.o.h + dy)); } else { hd.x = RD(dg.o.x + dx); hd.y = RD(dg.o.y + dy); } draw(); });
  box.addEventListener('pointerup', () => { dg = null; });
  $('[data-m="go"]', m).onclick = async () => { try { await api('/api/scene/head', {id, head: hd}); m.remove(); refreshAll(); say('Head saved'); } catch (e) { say(e.message); } };
}

/* ---------- the prompt the menu copies (go-tos first) ---------- */
function placement(r) {
  const f = r.frame, sc = sceneOf(f.scene), hb = headBox(sc, f.zoom), ls = withIds(f.layers), meas = measure(Object.assign({}, f, {layers: ls}));
  return ls.map((l, i) => {
    const b = meas[l.id] || {w: l.w, h: 0}, warn = zoneWarn(b.ink);
    const rel = l.y + b.h <= hb.y ? `${RD(hb.y - (l.y + b.h))}px above my head` : (l.y >= hb.y + hb.h ? `${RD(l.y - (hb.y + hb.h))}px below my chin` : 'level with my head');
    const what = pieceOf(l).text ? `${l.kind === 'caption' ? 'Caption' : 'Title'} “${l.text.replace(/\n/g, ' / ')}” · ${ROLE_LABEL[l.role].toLowerCase()}, ${l.size}px, ${COLOR_LABEL[l.color].toLowerCase()}${l.accent && l.accent !== 'same' ? `, *word* in ${COLOR_LABEL[l.accent].toLowerCase()}` : ''}, ${l.align}`
      : `Card · ${COLOR_LABEL[l.color].toLowerCase()} fill, corners ${l.radius || 0}px${l.opacity != null && l.opacity < 1 ? `, ${RD(l.opacity * 100)}% see-through` : ''}${l.shadow ? ', soft shadow' : ''}`;
    return `     ${i + 1}. ${what} · box x${RD(l.x)} y${RD(l.y)} ${b.w}×${b.h}${l.rot ? ` · tilted ${l.rot}°` : ''} · ${l.z === 'behind' ? 'behind me' : 'in front of me'} · ${l.anchor === 'head' ? 'follows my head' : 'fixed on screen'} · ${rel}${warn.length ? ` · ⚠ ${warn.join(', ')} (Instagram safe area)` : ''}`;
  }).join('\n');
}
const savedLine = (r) => `“${r.name}” (${r.from ? 'my version of ' + RNAME(r.from) : 'my own'}, made on my ${sceneOf(r.frame.scene).name.toLowerCase()} scene at ${r.frame.zoom}× framing):\n${placement(r)}`;
window.MyRecipes = {
  hasAny: () => S.gotos.length > 0 || minePicks.length > 0,
  count: () => S.gotos.length,
  promptBlock() {
    const out = [];
    if (S.gotos.length) {
      out.push('MY GO-TOS: use these on every video so it stays consistent. Everything else is open, beat by beat.');
      for (const k of S.gotos) {
        const g = GNAME[groupOfKey(k)] || '';
        if (k.startsWith('recipe:')) { const r = by[k.slice(7)]; out.push(`- ${g}: ${r[2]} (built-in): ${r[3]}`); }
        else { const r = S.recipes.find(x => x.id === k.slice(5)); if (r) out.push(`- ${g}: ${savedLine(r)}`); }
      }
    }
    const extra = minePicks.map(id => S.recipes.find(r => r.id === id)).filter(Boolean);
    if (extra.length) { out.push('', 'My saved versions to use where they fit:'); extra.forEach(r => out.push('- ' + savedLine(r))); }
    if (out.length) out.push('', 'Placements are 1080×1920 pixels; fonts and colors are my style roles. Swap in my real words and keep the placement. Full details: python3 scripts/my-recipes.py brief');
    return out.join('\n');
  }
};

/* ---------- start ---------- */
function refreshAll(flashId) {
  loadFonts(); renderMine(); decorateCards(); if (typeof render === 'function') render();
  if (flashId) { const c = root.querySelector(`[data-mine="${flashId}"]`); if (c) { c.scrollIntoView({block: 'center', behavior: 'smooth'}); c.classList.add('flash'); setTimeout(() => c.classList.remove('flash'), 1600); } }
  clearTimeout(refreshAll.t);
  if (LIVE && S.scenes.some(s => s.cutout_status === 'working')) refreshAll.t = setTimeout(async () => { try { S = await (await fetch('/api/state')).json(); } catch (e) {} refreshAll(); }, 3000);
}
(async function start() {
  if (LIVE) {
    try { S = await (await fetch('/api/state')).json(); } catch (e) {}
    try { LAYOUTS = (await (await fetch('starting-layouts.json')).json()).layouts || {}; } catch (e) {}
  }
  refreshAll();
})();
})();
