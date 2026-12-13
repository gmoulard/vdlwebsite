// Synchronise le calendrier du site avec Airbnb (lancé par GitHub Actions toutes les 30 min).
// Entrées : secret AIRBNB_ICAL_URL (lien d'export iCal Airbnb ; plusieurs liens possibles, séparés par des virgules)
//           + calendrier/blocages-manuels.json (facultatif, dates à bloquer à la main)
// Sortie  : calendrier/disponibilites.json, lu par le site.
// En cas d'erreur, le fichier n'est PAS modifié (on ne libère jamais des dates par erreur).
import { readFile, writeFile } from 'node:fs/promises';

const OUT = new URL('../calendrier/disponibilites.json', import.meta.url);
const MANUAL = new URL('../calendrier/blocages-manuels.json', import.meta.url);

const icsDate = v => { const m = /^(\d{4})(\d{2})(\d{2})/.exec(v || ''); return m ? `${m[1]}-${m[2]}-${m[3]}` : null; };
const addDay = s => { const d = new Date(s + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + 1); return d.toISOString().slice(0, 10); };
const isDate = s => /^\d{4}-\d{2}-\d{2}$/.test(s || '');

function parseIcs(text) {
  const lines = text.replace(/\r\n/g, '\n').replace(/\n[ \t]/g, '').split('\n');
  const out = []; let cur = null;
  for (const raw of lines) {
    const line = raw.trim();
    if (line === 'BEGIN:VEVENT') { cur = {}; continue; }
    if (line === 'END:VEVENT') {
      if (cur?.start && cur.status !== 'CANCELLED') out.push({ start: cur.start, end: cur.end && cur.end > cur.start ? cur.end : addDay(cur.start) });
      cur = null; continue;
    }
    if (!cur) continue;
    const i = line.indexOf(':'); if (i < 0) continue;
    const key = line.slice(0, i).split(';')[0].toUpperCase(), val = line.slice(i + 1);
    if (key === 'DTSTART') cur.start = icsDate(val);
    else if (key === 'DTEND') cur.end = icsDate(val);
    else if (key === 'STATUS') cur.status = val.toUpperCase();
  }
  return out;
}

// Fusionne les périodes qui se chevauchent ou se touchent
function merge(ranges) {
  const s = ranges.filter(r => isDate(r.start) && isDate(r.end) && r.end > r.start).sort((a, b) => a.start.localeCompare(b.start));
  const out = [];
  for (const r of s) {
    const last = out[out.length - 1];
    if (last && r.start <= last.end) { if (r.end > last.end) last.end = r.end; }
    else out.push({ start: r.start, end: r.end });
  }
  return out;
}

const urls = (process.env.AIRBNB_ICAL_URL || '').split(',').map(s => s.trim()).filter(Boolean);
if (!urls.length) console.warn('⚠ Secret AIRBNB_ICAL_URL absent : seules les dates manuelles seront prises en compte.');

const blocks = [];
for (const url of urls) {
  const res = await fetch(url, { headers: { 'User-Agent': 'VillaDesLuquettes-Calendrier/1.0' }, signal: AbortSignal.timeout(20000) });
  if (!res.ok) throw new Error(`Calendrier inaccessible (HTTP ${res.status}) — fichier non modifié.`);
  const text = await res.text();
  if (!text.includes('BEGIN:VCALENDAR')) throw new Error('La réponse n\'est pas un calendrier iCal — fichier non modifié.');
  blocks.push(...parseIcs(text));
}

try {
  const manual = JSON.parse(await readFile(MANUAL, 'utf8'));
  for (const b of manual.dates || []) blocks.push({ start: b.arrivee, end: b.depart });
} catch (e) {
  if (e.code !== 'ENOENT') throw new Error('blocages-manuels.json est mal écrit : ' + e.message);
}

const today = new Date().toISOString().slice(0, 10);
const blocked = merge(blocks).filter(b => b.end > today);
// verifieLe change une fois par jour : le dépôt reste actif (GitHub coupe les tâches planifiées après 60 j sans activité)
const data = { verifieLe: today, sources: urls.length, blocked };
await writeFile(OUT, JSON.stringify(data, null, 1) + '\n');
console.log(`✓ ${blocked.length} période(s) réservée(s) écrite(s).`);
