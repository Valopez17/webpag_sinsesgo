// Pruebas del Worker con mocks (sin red, sin claves reales).  Ejecutar:  node --test tests/
import test from 'node:test';
import assert from 'node:assert/strict';
import worker, { __test } from '../src/worker.js';

const SECRET = 'TEST-SECRET-DO-NOT-LEAK';
const ORIGIN = 'https://sinsesgo.com';
const good = () => ({ name: 'Ana López', email: 'ana@correo.mx', interest: 'Encuestas preelectorales', scope: 'Federal', phone: '55 1234 5678', message: 'Hola\nQuiero entender una elección.', website: '', turnstileToken: 'tok-123' });

function mkEnv(over = {}) {
  const sent = [];
  return {
    env: {
      TURNSTILE_SECRET_KEY: SECRET,
      ALLOWED_HOSTNAMES: 'sinsesgo.com,www.sinsesgo.com',
      EMAIL: { send: async (m) => { sent.push(m); return { messageId: 'msg-1' }; } },
      ASSETS: { fetch: async () => new Response('asset', { status: 200 }) },
      ...over,
    },
    sent,
  };
}
let verifyCalls = [];
function mockSiteverify(result, { throws = false } = {}) {
  verifyCalls = [];
  globalThis.fetch = async (url, init) => {
    const fd = {}; for (const [k, v] of init.body.entries()) fd[k] = v;
    verifyCalls.push({ url: String(url), fd });
    if (throws) throw new Error('network');
    return new Response(JSON.stringify(result), { status: 200 });
  };
}
const OKV = { success: true, hostname: 'sinsesgo.com', action: 'contact', 'error-codes': [] };
let ipn = 0;
function req(body, { method = 'POST', headers = {}, raw, ip } = {}) {
  const h = { Origin: ORIGIN, 'Content-Type': 'application/json', 'CF-Connecting-IP': ip || `203.0.113.${(++ipn % 250) + 1}`, ...headers };
  return new Request('https://sinsesgo.com/api/contact', { method, headers: h, body: method === 'GET' ? undefined : (raw ?? JSON.stringify(body)) });
}
const call = async (r, env) => { const res = await worker.fetch(r, env); return { res, data: await res.json().catch(() => null) }; };
test.beforeEach(() => { __test.hits.clear(); mockSiteverify(OKV); });

test('éxito: envía correo estructurado, Reply-To validado y confirma solo tras aceptar Cloudflare', async () => {
  const { env, sent } = mkEnv();
  const { res, data } = await call(req(good()), env);
  assert.equal(res.status, 200); assert.deepEqual(data, { ok: true });
  assert.equal(sent.length, 1);
  const m = sent[0];
  assert.equal(m.to, 'contacto@sinsesgo.com');
  assert.deepEqual(m.from, { email: 'notificaciones@notify.sinsesgo.com', name: 'Sin Sesgo (sitio web)' });
  assert.equal(m.replyTo, 'ana@correo.mx');
  assert.equal(m.subject, 'Nuevo mensaje desde sinsesgo.com');
  for (const t of ['Ana López', 'ana@correo.mx', 'Encuestas preelectorales', 'Federal', '55 1234 5678', 'Quiero entender una elección.']) {
    assert.ok(m.text.includes(t), 'text: ' + t); assert.ok(m.html.includes(t), 'html: ' + t);
  }
  assert.equal(res.headers.get('Cache-Control'), 'no-store');
});

test('Turnstile: se valida en servidor con secreto, token e IP; sin filtrar el secreto', async () => {
  const { env } = mkEnv();
  const { res } = await call(req(good(), { ip: '198.51.100.7' }), env);
  assert.equal(res.status, 200);
  assert.equal(verifyCalls.length, 1);
  assert.equal(verifyCalls[0].url, 'https://challenges.cloudflare.com/turnstile/v0/siteverify');
  assert.equal(verifyCalls[0].fd.secret, SECRET); assert.equal(verifyCalls[0].fd.response, 'tok-123'); assert.equal(verifyCalls[0].fd.remoteip, '198.51.100.7');
});

test('Turnstile: sin token, token inválido, hostname y acción incorrectos -> 403 y no se envía correo', async () => {
  const cases = [
    [{ ...good(), turnstileToken: undefined }, OKV, 'sin token'],
    [{ ...good(), turnstileToken: 'x'.repeat(2049) }, OKV, 'token demasiado largo'],
    [good(), { success: false, 'error-codes': ['invalid-input-response'] }, 'token rechazado'],
    [good(), { success: false, 'error-codes': ['timeout-or-duplicate'] }, 'token repetido o expirado'],
    [good(), { ...OKV, hostname: 'evil.example' }, 'hostname distinto'],
    [good(), { ...OKV, action: 'login' }, 'acción distinta'],
    [good(), { ...OKV, action: undefined }, 'sin acción'],
  ];
  for (const [body, v, name] of cases) {
    mockSiteverify(v); const { env, sent } = mkEnv();
    const { res, data } = await call(req(body), env);
    assert.equal(res.status, 403, name); assert.equal(data.error, 'turnstile', name); assert.equal(sent.length, 0, name);
  }
});

test('Turnstile inaccesible -> 503, sin correo', async () => {
  mockSiteverify(null, { throws: true }); const { env, sent } = mkEnv();
  const { res, data } = await call(req(good()), env);
  assert.equal(res.status, 503); assert.equal(data.ok, false); assert.equal(sent.length, 0);
});

test('Falta el secreto o el binding -> 500 genérico, sin detalles internos', async () => {
  for (const over of [{ TURNSTILE_SECRET_KEY: undefined }, { EMAIL: undefined }]) {
    const { env } = mkEnv(over);
    const { res, data } = await call(req(good()), env);
    assert.equal(res.status, 500); assert.ok(!JSON.stringify(data).includes('SECRET'));
  }
});

test('Validación: campos obligatorios, formatos y límites -> 422 con detalle por campo', async () => {
  const bad = [
    [{ ...good(), name: '' }, 'name'], [{ ...good(), name: 'A' }, 'name'], [{ ...good(), name: 'x'.repeat(101) }, 'name'],
    [{ ...good(), email: '' }, 'email'], [{ ...good(), email: 'no-es-correo' }, 'email'], [{ ...good(), email: 'a@b' }, 'email'],
    [{ ...good(), email: 'a b@c.mx' }, 'email'], [{ ...good(), email: 'a..b@c.mx' }, 'email'], [{ ...good(), email: 'a@b.mx,c@d.mx' }, 'email'],
    [{ ...good(), email: 'a@b.mx\r\nBcc: x@y.com' }, 'email'], [{ ...good(), email: 'x'.repeat(250) + '@a.mx' }, 'email'],
    [{ ...good(), interest: 'Hackear' }, 'interest'], [{ ...good(), interest: '' }, 'interest'],
    [{ ...good(), scope: 'Marte' }, 'scope'], [{ ...good(), state: 'Atlántida' }, 'state'], [{ ...good(), state: 'ZAC' }, 'state'], [{ ...good(), phone: 'abc' }, 'phone'], [{ ...good(), phone: '1'.repeat(31) }, 'phone'],
    [{ ...good(), message: 'm'.repeat(2001) }, 'message'],
  ];
  for (const [body, field] of bad) {
    const { env, sent } = mkEnv(); const { res, data } = await call(req(body), env);
    assert.equal(res.status, 422, JSON.stringify(body).slice(0, 60)); assert.ok(data.fields[field], field); assert.equal(sent.length, 0);
  }
  assert.equal(verifyCalls.length, 0, 'la validación ocurre antes de consumir el token');
});

test('Validación: campos opcionales vacíos son válidos; tipos no string -> 400', async () => {
  const { env, sent } = mkEnv();
  const { res } = await call(req({ name: 'Ana', email: 'ana@correo.mx', interest: 'Conteos rápidos', turnstileToken: 't' }), env);
  assert.equal(res.status, 200); assert.ok(sent[0].text.includes('(sin mensaje)'));
  for (const body of [{ ...good(), name: { a: 1 } }, { ...good(), email: ['a@b.mx'] }, { ...good(), message: 5 }, { ...good(), state: ['Zacatecas'] }, [], 'texto', null]) {
    const { res: r } = await call(req(body), mkEnv().env); assert.equal(r.status, 400);
  }
});

test('Sanitización: saltos de línea en nombre no inyectan encabezados; caracteres de control se eliminan', async () => {
  const { env, sent } = mkEnv();
  const { res } = await call(req({ ...good(), name: 'Ana\r\nBcc: x@y.com\u0000', message: 'a\u0007b\r\n\r\n\r\n\r\nc‮d' }), env);
  assert.equal(res.status, 200);
  const m = sent[0];
  assert.equal(m.subject, 'Nuevo mensaje desde sinsesgo.com');
  assert.ok(m.text.includes('Nombre: Ana Bcc: x@y.com'));
  assert.ok(!/[\u0000\u0007‮]/.test(m.text));
  assert.equal(m.replyTo, 'ana@correo.mx'); assert.equal(m.to, 'contacto@sinsesgo.com');
  assert.ok(!('cc' in m) && !('bcc' in m) && !('headers' in m));
});

test('HTML del correo: todo el contenido del visitante va escapado', async () => {
  const { env, sent } = mkEnv();
  await call(req({ ...good(), name: '<script>alert(1)</script>', message: '<img src=x onerror=alert(1)> & "comillas"' }), env);
  const h = sent[0].html;
  assert.ok(!h.includes('<script>alert') && !h.includes('<img src=x'));
  assert.ok(h.includes('&lt;script&gt;alert(1)&lt;/script&gt;') && h.includes('&lt;img src=x onerror=alert(1)&gt; &amp; &quot;comillas&quot;'));
});

test('Destinatario y remitente son fijos: ignora to/from/cc/bcc/replyTo enviados por el cliente', async () => {
  const { env, sent } = mkEnv();
  await call(req({ ...good(), to: 'victima@x.com', from: 'ceo@sinsesgo.com', cc: 'a@b.com', bcc: 'c@d.com', replyTo: 'z@z.com', subject: 'Hola' }), env);
  assert.equal(sent[0].to, 'contacto@sinsesgo.com'); assert.equal(sent[0].from.email, 'notificaciones@notify.sinsesgo.com');
  assert.equal(sent[0].replyTo, 'ana@correo.mx'); assert.ok(!('cc' in sent[0]) && !('bcc' in sent[0]));
});

test('Honeypot lleno -> 400, no se verifica Turnstile ni se envía', async () => {
  const { env, sent } = mkEnv(); const { res } = await call(req({ ...good(), website: 'http://spam' }), env);
  assert.equal(res.status, 400); assert.equal(sent.length, 0); assert.equal(verifyCalls.length, 0);
});

test('Método, origen y tipo de contenido', async () => {
  const { env } = mkEnv();
  for (const m of ['GET', 'PUT', 'DELETE']) { const { res } = await call(req(null, { method: m }), env); assert.equal(res.status, 405); assert.equal(res.headers.get('Allow'), 'POST'); }
  for (const o of ['https://evil.example', 'http://sinsesgo.com', 'null', 'https://sinsesgo.com.evil.example']) {
    const { res } = await call(req(good(), { headers: { Origin: o } }), env); assert.equal(res.status, 403, o);
  }
  const noOrigin = new Request('https://sinsesgo.com/api/contact', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(good()) });
  assert.equal((await worker.fetch(noOrigin, env)).status, 403);
  assert.equal((await call(req(good(), { headers: { Origin: 'https://www.sinsesgo.com' } }), env)).res.status, 200);
  assert.equal((await call(req(null, { headers: { 'Content-Type': 'text/plain' }, raw: 'x' }), env)).res.status, 415);
  assert.equal((await call(req(null, { headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, raw: 'a=b' }), env)).res.status, 415);
});

test('Tamaño y JSON inválido', async () => {
  const { env } = mkEnv();
  assert.equal((await call(req(null, { raw: '{"a":"' + 'x'.repeat(9000) + '"}' }), env)).res.status, 413);
  assert.equal((await call(req(null, { raw: '{no es json' }), env)).res.status, 400);
  assert.equal((await call(req(null, { raw: '' }), env)).res.status, 400);
  // Content-Length declarado grande
  const big = new Request('https://sinsesgo.com/api/contact', { method: 'POST', headers: { Origin: ORIGIN, 'Content-Type': 'application/json', 'Content-Length': '999999', 'CF-Connecting-IP': '192.0.2.1' }, body: '{}' });
  assert.equal((await worker.fetch(big, env)).status, 413);
});

test('Límite de frecuencia: la 6.ª solicitud de la misma IP recibe 429 con Retry-After', async () => {
  const { env } = mkEnv(); const out = [];
  for (let i = 0; i < 7; i++) out.push((await call(req({ ...good(), name: '' }, { ip: '192.0.2.99' }), env)).res);
  assert.deepEqual(out.map((r) => r.status), [422, 422, 422, 422, 422, 429, 429]);
  assert.ok(Number(out[5].headers.get('Retry-After')) > 0);
  assert.equal((await call(req(good(), { ip: '192.0.2.100' }), env)).res.status, 200, 'otra IP no se ve afectada');
});

test('Errores de Cloudflare Email: nunca se confirma; se informa de forma genérica', async () => {
  const codes = { E_RATE_LIMIT_EXCEEDED: 503, E_DAILY_LIMIT_EXCEEDED: 503, E_INTERNAL_SERVER_ERROR: 503, E_RECIPIENT_PLAN_RESTRICTED: 502, E_RECIPIENT_NOT_ALLOWED: 502, E_SENDER_NOT_VERIFIED: 502, E_DELIVERY_FAILED: 502, E_VALIDATION_ERROR: 502 };
  for (const [code, status] of Object.entries(codes)) {
    const { env } = mkEnv({ EMAIL: { send: async () => { throw Object.assign(new Error('detalle interno ' + SECRET), { code }); } } });
    const { res, data } = await call(req(good()), env);
    assert.equal(res.status, status, code); assert.equal(data.ok, false);
    assert.ok(!JSON.stringify(data).includes('detalle interno') && !JSON.stringify(data).includes(SECRET));
  }
  const { env } = mkEnv({ EMAIL: { send: async () => { throw new TypeError('malformado'); } } });
  assert.equal((await call(req(good()), env)).res.status, 502);
  const { env: e2 } = mkEnv({ EMAIL: { send: async () => ({}) } });
  assert.equal((await call(req(good()), e2)).res.status, 502, 'sin messageId no hay confirmación');
});

test('Rutas: otras /api/* -> 404 JSON; el resto se delega a los assets', async () => {
  const { env } = mkEnv();
  const r1 = await worker.fetch(new Request('https://sinsesgo.com/api/otra'), env); assert.equal(r1.status, 404);
  const r2 = await worker.fetch(new Request('https://sinsesgo.com/'), env); assert.equal(await r2.text(), 'asset');
  const r3 = await worker.fetch(new Request('https://sinsesgo.com/assets/css/styles.css'), env); assert.equal(r3.status, 200);
});

test('Las respuestas nunca incluyen el secreto ni datos del visitante', async () => {
  const { env } = mkEnv({ EMAIL: { send: async () => { throw Object.assign(new Error('x'), { code: 'E_DELIVERY_FAILED' }); } } });
  const res = await worker.fetch(req(good()), env); const t = await res.text();
  assert.ok(!t.includes(SECRET) && !t.includes('ana@correo.mx'));
});

test('Entidad opcional: se acepta una de las 32 (o «Varias entidades o nacional») y llega en el correo', async () => {
  for (const state of ['Zacatecas', 'Estado de México', 'Ciudad de México', 'Varias entidades o nacional']) {
    const { env, sent } = mkEnv();
    const { res } = await call(req({ ...good(), state }), env);
    assert.equal(res.status, 200, state);
    assert.ok(sent[0].text.includes('Entidad: ' + state) || sent[0].text.includes(state), state);
  }
  const { env, sent } = mkEnv();
  await call(req(good()), env);
  assert.ok(!/Entidad/.test(sent[0].text), 'sin entidad no aparece la fila');
});

test('Investigación de mercados: interés y cobertura propios se aceptan y llegan en el correo; valores ajenos no', async () => {
  for (const scope of ['Nacional', 'Varias entidades o regional', 'Estatal', 'Ciudad o municipio', 'Aún no lo sé']) {
    __test.hits.clear();
    const { env, sent } = mkEnv();
    const { res } = await call(req({ ...good(), interest: 'Investigación de mercados', scope }), env);
    assert.equal(res.status, 200, scope);
    assert.ok(sent[0].text.includes('Investigación de mercados') && sent[0].text.includes(scope), scope);
  }
  const { env } = mkEnv();
  const { res } = await call(req({ ...good(), interest: 'Estudio de mercado' }), env);
  assert.equal(res.status, 422);
});

// ---------- /api/reacciones ----------
import { Reacciones } from '../src/worker.js';
function mkReacciones({ existe = (p) => p === '/publicaciones/que-preocupa-a-mexico' } = {}) {
  const mem = new Map();
  const storage = { get: async (k) => mem.get(k), put: async (o) => { for (const [k, v] of Object.entries(o)) mem.set(k, v); } };
  const obj = new Reacciones({ storage });
  return {
    mem,
    env: {
      ALLOWED_HOSTNAMES: 'sinsesgo.com,www.sinsesgo.com',
      ASSETS: { fetch: async (req) => new Response('', { status: existe(new URL(req.url).pathname) ? 200 : 404 }) },
      REACCIONES: { idFromName: (n) => n, get: () => ({ fetch: (u, init) => obj.fetch(new Request(u, init)) }) },
    },
  };
}
const reac = (env, { method = 'POST', body, origin = ORIGIN, ip = '203.0.113.9', qs = '', ct = 'application/json' } = {}) =>
  worker.fetch(new Request('https://sinsesgo.com/api/reacciones' + qs, {
    method, headers: { ...(origin ? { Origin: origin } : {}), 'Content-Type': ct, 'CF-Connecting-IP': ip },
    ...(method === 'POST' ? { body: typeof body === 'string' ? body : JSON.stringify(body) } : {}),
  }), env);

test('reacciones: contar, quitar «me gusta» sin bajar de cero y compartir', async () => {
  __test.hitsR.clear();
  const { env, mem } = mkReacciones();
  const s = 'que-preocupa-a-mexico';
  let r = await (await reac(env, { method: 'GET', qs: '?slug=' + s })).json();
  assert.deepEqual(r, { ok: true, likes: 0, shares: 0 });
  await reac(env, { body: { slug: s, accion: 'like' } });
  await reac(env, { body: { slug: s, accion: 'like' } });
  await reac(env, { body: { slug: s, accion: 'share' } });
  r = await (await reac(env, { body: { slug: s, accion: 'unlike' } })).json();
  assert.deepEqual(r, { ok: true, likes: 1, shares: 1 });
  await reac(env, { body: { slug: s, accion: 'unlike' } });
  r = await (await reac(env, { body: { slug: s, accion: 'unlike' } })).json();
  assert.equal(r.likes, 0);
  // solo se guardan contadores por publicación: ni IP ni otros datos
  assert.deepEqual([...mem.keys()].sort(), ['l:' + s, 's:' + s]);
});

test('reacciones: validación de origen, formato, publicación y límite por IP', async () => {
  __test.hitsR.clear();
  const { env } = mkReacciones();
  const s = 'que-preocupa-a-mexico';
  assert.equal((await reac(env, { body: { slug: s, accion: 'like' }, origin: 'https://otro.com' })).status, 403);
  assert.equal((await reac(env, { body: { slug: s, accion: 'like' }, origin: null })).status, 403);
  assert.equal((await reac(env, { body: { slug: s, accion: 'like' }, ct: 'text/plain' })).status, 415);
  assert.equal((await reac(env, { body: { slug: s, accion: 'borrar' } })).status, 400);
  assert.equal((await reac(env, { body: '{malo' })).status, 400);
  assert.equal((await reac(env, { body: { slug: '../x', accion: 'like' } })).status, 400);
  assert.equal((await reac(env, { body: { slug: 'no-existe', accion: 'like' } })).status, 404);
  assert.equal((await reac(env, { method: 'GET', qs: '?slug=no-existe' })).status, 404);
  assert.equal((await reac(env, { body: { slug: s, accion: 'like', x: 'y'.repeat(400) } })).status, 413);
  assert.equal((await reac(env, { method: 'PUT' })).status, 405);
  assert.equal((await reac({ ...env, REACCIONES: undefined }, { method: 'GET', qs: '?slug=' + s })).status, 503);
  __test.hitsR.clear();
  let ultimo;
  for (let i = 0; i <= __test.RATE_R.max; i++) ultimo = await reac(env, { body: { slug: s, accion: 'share' }, ip: '198.51.100.7' });
  assert.equal(ultimo.status, 429);
  assert.equal((await reac(env, { body: { slug: s, accion: 'share' }, ip: '198.51.100.8' })).status, 200);
});
