/**
 * Worker "sinsesgo": sirve el sitio estático (binding ASSETS) y atiende POST /api/contact.
 *
 * Flujo de /api/contact:
 *   método -> origen -> tipo de contenido -> límite de frecuencia -> cuerpo (tamaño máximo)
 *   -> JSON -> honeypot -> validación/sanitización -> Turnstile (Siteverify) -> envío con env.EMAIL
 *
 * Secretos (solo en Cloudflare, nunca en el repositorio): TURNSTILE_SECRET_KEY.
 * Binding: EMAIL (send_email, restringido en wrangler.jsonc).
 *
 * /api/reacciones (contadores de «me gusta» y compartir de cada publicación):
 *   GET ?slug=…  -> { ok, likes, shares }
 *   POST { slug, accion: 'like' | 'unlike' | 'share' } (mismo origen, JSON, ≤ 256 bytes, límite por IP)
 *   El slug debe corresponder a una publicación existente. Los contadores viven en el Durable Object
 *   «Reacciones» (binding REACCIONES); no se guarda la IP ni ningún dato de la persona.
 */

const FROM = { email: 'notificaciones@notify.sinsesgo.com', name: 'Sin Sesgo (sitio web)' };
const TO = 'contacto@sinsesgo.com';
const TURNSTILE_ACTION = 'contact';
const SITEVERIFY = 'https://challenges.cloudflare.com/turnstile/v0/siteverify';

const MAX_BODY_BYTES = 8 * 1024;
const MAX_TOKEN = 2048; // máximo documentado de un token de Turnstile
const LIMITS = { name: 100, email: 254, phone: 30, message: 2000 };
const INTERESTS = ['Encuestas preelectorales', 'Encuestas de entrada', 'Encuestas de salida', 'Conteos rápidos', 'Investigación de mercados', 'Aún no lo sé'];
// Ámbito electoral (Federal, Estatal, Municipal o local) o cobertura de una investigación de mercados (Nacional, Varias entidades o regional, Ciudad o municipio)
const SCOPES = ['Federal', 'Estatal', 'Municipal o local', 'Nacional', 'Varias entidades o regional', 'Ciudad o municipio', 'Aún no lo sé'];
// Entidad opcional (preseleccionada desde el mapa por entidad de /encuestas-electorales)
const STATES = ['Aguascalientes', 'Baja California', 'Baja California Sur', 'Campeche', 'Chiapas', 'Chihuahua', 'Ciudad de México', 'Coahuila', 'Colima', 'Durango', 'Estado de México', 'Guanajuato', 'Guerrero', 'Hidalgo', 'Jalisco', 'Michoacán', 'Morelos', 'Nayarit', 'Nuevo León', 'Oaxaca', 'Puebla', 'Querétaro', 'Quintana Roo', 'San Luis Potosí', 'Sinaloa', 'Sonora', 'Tabasco', 'Tamaulipas', 'Tlaxcala', 'Veracruz', 'Yucatán', 'Zacatecas', 'Varias entidades o nacional'];

// Límite de frecuencia "mejor esfuerzo" por IP y por instancia del Worker.
// La protección fuerte es Turnstile (token de un solo uso) y, opcionalmente, una regla de
// Rate Limiting en el WAF de Cloudflare sobre /api/contact (ver docs/formulario-contacto.md).
const RATE = { max: 5, windowMs: 10 * 60 * 1000, maxKeys: 2000 };
const hits = new Map();

const MSG = {
  method: 'Método no permitido.',
  origin: 'Origen no permitido.',
  media: 'Formato de solicitud no válido.',
  large: 'El mensaje es demasiado largo.',
  bad: 'Solicitud no válida.',
  validation: 'Revisa los campos marcados.',
  turnstile: 'No pudimos verificar que eres una persona. Inténtalo de nuevo.',
  rate: 'Demasiados intentos. Espera unos minutos e inténtalo de nuevo.',
  unavailable: 'No pudimos enviar tu mensaje en este momento. Inténtalo de nuevo en unos minutos o escríbenos a contacto@sinsesgo.com.',
  config: 'El formulario no está disponible por ahora. Escríbenos a contacto@sinsesgo.com.',
  notfound: 'No encontrado.',
};

function json(body, status = 200, extra = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
      ...extra,
    },
  });
}
const fail = (status, error, extra = {}, headers = {}) =>
  json({ ok: false, error, message: MSG[extra.msg || error] || MSG.bad, ...(extra.fields ? { fields: extra.fields } : {}) }, status, headers);

function allowedHostnames(env) {
  return String(env.ALLOWED_HOSTNAMES || 'sinsesgo.com,www.sinsesgo.com')
    .split(',').map((h) => h.trim().toLowerCase()).filter(Boolean);
}

function originAllowed(request, hosts) {
  const origin = request.headers.get('Origin');
  if (!origin) return false;
  try {
    const u = new URL(origin);
    return hosts.includes(u.hostname.toLowerCase()) && (u.protocol === 'https:' || u.hostname === 'localhost');
  } catch { return false; }
}

function rateLimited(ip, now = Date.now()) {
  if (hits.size > RATE.maxKeys) {
    for (const [k, v] of hits) if (v.reset <= now) hits.delete(k);
    if (hits.size > RATE.maxKeys) hits.clear();
  }
  const h = hits.get(ip);
  if (!h || h.reset <= now) { hits.set(ip, { n: 1, reset: now + RATE.windowMs }); return 0; }
  h.n += 1;
  return h.n > RATE.max ? Math.ceil((h.reset - now) / 1000) : 0;
}

/** Lee el cuerpo con un tope de bytes, sin cargar cuerpos enormes en memoria. */
async function readLimited(request, max) {
  const declared = Number(request.headers.get('Content-Length'));
  if (Number.isFinite(declared) && declared > max) return null;
  if (!request.body) return '';
  const reader = request.body.getReader();
  const chunks = [];
  let total = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    total += value.byteLength;
    if (total > max) { try { await reader.cancel(); } catch {} return null; }
    chunks.push(value);
  }
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) { all.set(c, off); off += c.byteLength; }
  return new TextDecoder('utf-8', { fatal: false }).decode(all);
}

// ---------- sanitización ----------
// Una sola línea: sin saltos ni caracteres de control; espacios colapsados.
const oneLine = (s) => s.normalize('NFC').replace(/[\u0000-\u001F\u007F-\u009F\u2028\u2029\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]/g, ' ').replace(/\s+/g, ' ').trim();
// Varias líneas: conserva saltos de línea, elimina el resto de caracteres de control.
const multiLine = (s) => s.normalize('NFC').replace(/\r\n?/g, '\n')
  .replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F-\u009F\u2028\u2029\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]/g, '')
  .replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n').trim();

const EMAIL_RE = /^[^\s@<>()[\]\\,;:"]+@(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,}$/;
const PHONE_RE = /^[0-9+()\-.\s]{7,30}$/;

function validate(input) {
  const fields = {};
  const raw = (k) => (input[k] === undefined || input[k] === null ? '' : input[k]);
  for (const k of ['name', 'email', 'interest', 'scope', 'state', 'phone', 'message']) {
    if (typeof raw(k) !== 'string') return { bad: true };
  }
  const name = oneLine(raw('name'));
  const email = oneLine(raw('email'));
  const interest = oneLine(raw('interest'));
  const scope = oneLine(raw('scope'));
  const state = oneLine(raw('state'));
  const phone = oneLine(raw('phone'));
  const message = multiLine(raw('message'));

  if (name.length < 2) fields.name = 'Escribe tu nombre.';
  else if (name.length > LIMITS.name) fields.name = `Máximo ${LIMITS.name} caracteres.`;

  if (!email) fields.email = 'Escribe tu correo electrónico.';
  else if (email.length > LIMITS.email || !EMAIL_RE.test(email) || email.includes('..')) fields.email = 'Escribe un correo válido.';

  if (!INTERESTS.includes(interest)) fields.interest = 'Elige una opción.';
  if (scope && !SCOPES.includes(scope)) fields.scope = 'Elige una opción.';
  if (state && !STATES.includes(state)) fields.state = 'Elige una entidad de la lista.';
  if (phone && !PHONE_RE.test(phone)) fields.phone = 'Escribe un número válido.';
  if (message.length > LIMITS.message) fields.message = `Máximo ${LIMITS.message} caracteres.`;

  if (Object.keys(fields).length) return { fields };
  return { value: { name, email, interest, scope, state, phone, message } };
}

// ---------- Turnstile ----------
async function verifyTurnstile(token, ip, env, hosts) {
  if (typeof token !== 'string' || !token || token.length > MAX_TOKEN) return { ok: false };
  const body = new FormData();
  body.append('secret', env.TURNSTILE_SECRET_KEY);
  body.append('response', token);
  if (ip) body.append('remoteip', ip);
  let result;
  try {
    const res = await fetch(SITEVERIFY, { method: 'POST', body, signal: AbortSignal.timeout(8000) });
    result = await res.json();
  } catch (err) {
    console.error('turnstile_unreachable', err && err.name);
    return { ok: false, unavailable: true };
  }
  if (!result || result.success !== true) {
    console.warn('turnstile_rejected', JSON.stringify(result && result['error-codes']));
    return { ok: false };
  }
  if (!hosts.includes(String(result.hostname || '').toLowerCase())) {
    console.warn('turnstile_hostname_mismatch');
    return { ok: false };
  }
  if (result.action !== TURNSTILE_ACTION) {
    console.warn('turnstile_action_mismatch');
    return { ok: false };
  }
  return { ok: true };
}

// ---------- correo ----------
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');

function buildEmail(v, hostname) {
  const when = new Date().toLocaleString('es-MX', { timeZone: 'America/Mexico_City', dateStyle: 'long', timeStyle: 'short' });
  const rows = [
    ['Nombre', v.name],
    ['Correo electrónico', v.email],
    ...(v.phone ? [['Celular o WhatsApp', v.phone]] : []),
    ['Interés', v.interest],
    ...(v.scope ? [['Ámbito', v.scope]] : []),
    ...(v.state ? [['Entidad', v.state]] : []),
  ];
  const text = [
    'Nuevo mensaje desde el formulario de sinsesgo.com',
    '',
    ...rows.map(([k, val]) => `${k}: ${val}`),
    '',
    'Mensaje:',
    v.message || '(sin mensaje)',
    '',
    `Recibido: ${when} (hora de la Ciudad de México) · ${hostname}`,
    'Para responder, usa "Responder": el Reply-To es el correo de la persona.',
  ].join('\n');
  const html = `<!doctype html><html lang="es"><body style="margin:0;background:#F3F0E9;font-family:Arial,Helvetica,sans-serif;color:#17212B">
<div style="max-width:620px;margin:0 auto;padding:28px 20px">
<p style="margin:0 0 6px;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#5C6B78">Sin Sesgo · sitio web</p>
<h1 style="margin:0 0 20px;font-size:22px;font-weight:700">Nuevo mensaje de contacto</h1>
<table role="presentation" cellpadding="0" cellspacing="0" style="width:100%;border-collapse:collapse;background:#fff;border:1px solid #D9D4C7">
${rows.map(([k, val]) => `<tr><td style="padding:10px 14px;border-bottom:1px solid #EFEBE0;width:38%;font-size:13px;color:#5C6B78">${esc(k)}</td><td style="padding:10px 14px;border-bottom:1px solid #EFEBE0;font-size:15px">${esc(val)}</td></tr>`).join('\n')}
</table>
<p style="margin:22px 0 6px;font-size:13px;color:#5C6B78">Mensaje</p>
<div style="background:#fff;border:1px solid #D9D4C7;padding:14px;font-size:15px;line-height:1.5;white-space:pre-wrap">${v.message ? esc(v.message) : '<em>(sin mensaje)</em>'}</div>
<p style="margin:22px 0 0;font-size:12px;color:#5C6B78">Recibido: ${esc(when)} (hora de la Ciudad de México) · ${esc(hostname)}<br>Para responder, usa «Responder»: el Reply-To es el correo de la persona.</p>
</div></body></html>`;
  return { text, html };
}

// ---------- manejador ----------
async function handleContact(request, env) {
  if (request.method !== 'POST') return fail(405, 'method', {}, { Allow: 'POST' });

  const hosts = allowedHostnames(env);
  if (!originAllowed(request, hosts)) return fail(403, 'origin');

  const ct = (request.headers.get('Content-Type') || '').toLowerCase();
  if (!ct.startsWith('application/json')) return fail(415, 'media');

  const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
  const wait = rateLimited(ip);
  if (wait) return fail(429, 'rate', {}, { 'Retry-After': String(wait) });

  const text = await readLimited(request, MAX_BODY_BYTES);
  if (text === null) return fail(413, 'large');

  let input;
  try { input = JSON.parse(text); } catch { return fail(400, 'bad'); }
  if (!input || typeof input !== 'object' || Array.isArray(input)) return fail(400, 'bad');

  // Honeypot: campo invisible que una persona no rellena.
  if (input.website !== undefined && input.website !== '') return fail(400, 'bad');

  const checked = validate(input);
  if (checked.bad) return fail(400, 'bad');
  if (checked.fields) return fail(422, 'validation', { fields: checked.fields });

  if (!env.TURNSTILE_SECRET_KEY || !env.EMAIL || typeof env.EMAIL.send !== 'function') {
    console.error('config_missing', JSON.stringify({ secret: !!env.TURNSTILE_SECRET_KEY, email: !!env.EMAIL }));
    return fail(500, 'config');
  }

  const ts = await verifyTurnstile(input.turnstileToken, request.headers.get('CF-Connecting-IP'), env, hosts);
  if (!ts.ok) return ts.unavailable ? fail(503, 'unavailable') : fail(403, 'turnstile');

  const { text: bodyText, html } = buildEmail(checked.value, new URL(request.url).hostname);
  try {
    const res = await env.EMAIL.send({
      to: TO,
      from: FROM,
      replyTo: checked.value.email,
      subject: 'Nuevo mensaje desde sinsesgo.com',
      text: bodyText,
      html,
    });
    if (!res || !res.messageId) throw Object.assign(new Error('sin messageId'), { code: 'E_NO_MESSAGE_ID' });
  } catch (err) {
    const code = err && typeof err === 'object' && 'code' in err ? String(err.code) : (err instanceof TypeError ? 'TypeError' : 'unknown');
    console.error('email_send_failed', code);
    const transient = ['E_RATE_LIMIT_EXCEEDED', 'E_DAILY_LIMIT_EXCEEDED', 'E_INTERNAL_SERVER_ERROR', 'E_EMAIL_SENDING_NOT_READY'].includes(code);
    return fail(transient ? 503 : 502, 'unavailable', {}, transient ? { 'Retry-After': '60' } : {});
  }
  return json({ ok: true });
}

// ---------- /api/reacciones ----------
const SLUG_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const ACCIONES = ['like', 'unlike', 'share'];
const RATE_R = { max: 30, windowMs: 10 * 60 * 1000, maxKeys: 5000 };
const hitsR = new Map();
function rateLimitedR(ip, now = Date.now()) {
  if (hitsR.size > RATE_R.maxKeys) hitsR.clear();
  const h = hitsR.get(ip);
  if (!h || h.reset <= now) { hitsR.set(ip, { n: 1, reset: now + RATE_R.windowMs }); return false; }
  h.n += 1;
  return h.n > RATE_R.max;
}

async function handleReacciones(request, env) {
  const url = new URL(request.url);
  if (request.method !== 'GET' && request.method !== 'POST') return fail(405, 'method', {}, { Allow: 'GET, POST' });
  if (!env.REACCIONES) return fail(503, 'unavailable');
  let slug, accion = null;
  if (request.method === 'GET') {
    slug = url.searchParams.get('slug') || '';
  } else {
    if (!originAllowed(request, allowedHostnames(env))) return fail(403, 'origin');
    if (!(request.headers.get('Content-Type') || '').toLowerCase().startsWith('application/json')) return fail(415, 'media');
    const ip = request.headers.get('CF-Connecting-IP') || 'desconocida';
    if (rateLimitedR(ip)) return fail(429, 'rate', {}, { 'Retry-After': '600' });
    const raw = await readLimited(request, 256);
    if (raw === null) return fail(413, 'bad');
    let b; try { b = JSON.parse(raw); } catch { return fail(400, 'bad'); }
    if (!b || typeof b !== 'object') return fail(400, 'bad');
    slug = b.slug; accion = b.accion;
    if (!ACCIONES.includes(accion)) return fail(400, 'bad');
  }
  if (typeof slug !== 'string' || slug.length > 80 || !SLUG_RE.test(slug)) return fail(400, 'bad');
  // Solo publicaciones existentes: se comprueba contra los assets publicados
  const pag = await env.ASSETS.fetch(new Request(url.origin + '/publicaciones/' + slug, { method: 'GET' }));
  if (pag.status !== 200) return fail(404, 'notfound');
  const stub = env.REACCIONES.get(env.REACCIONES.idFromName('publicaciones'));
  const r = await stub.fetch('https://reacciones/', { method: 'POST', body: JSON.stringify({ slug, accion }) });
  if (!r.ok) return fail(503, 'unavailable');
  const d = await r.json();
  return json({ ok: true, likes: d.likes, shares: d.shares });
}

/** Durable Object con los contadores (almacenamiento SQLite; una sola instancia para todas las publicaciones). */
export class Reacciones {
  constructor(state) { this.storage = state.storage; }
  async fetch(request) {
    const { slug, accion } = await request.json();
    const kl = 'l:' + slug, ks = 's:' + slug;
    let likes = (await this.storage.get(kl)) || 0;
    let shares = (await this.storage.get(ks)) || 0;
    if (accion === 'like') likes += 1;
    else if (accion === 'unlike') likes = Math.max(0, likes - 1);
    else if (accion === 'share') shares += 1;
    if (accion) await this.storage.put({ [kl]: likes, [ks]: shares });
    return new Response(JSON.stringify({ likes, shares }), { headers: { 'Content-Type': 'application/json' } });
  }
}

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === '/api/contact') {
      try { return await handleContact(request, env); }
      catch (err) { console.error('unhandled', err && err.name); return fail(500, 'config'); }
    }
    if (pathname === '/api/reacciones') {
      try { return await handleReacciones(request, env); }
      catch (err) { console.error('reacciones', err && err.name); return fail(503, 'unavailable'); }
    }
    if (pathname.startsWith('/api/')) return fail(404, 'notfound');
    return env.ASSETS.fetch(request);
  },
};

// Exportado solo para las pruebas.
export const __test = { hits, RATE, hitsR, RATE_R };
