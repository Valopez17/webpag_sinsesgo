# Formulario de contacto: implementación y configuración

Estado: **implementado** en el código; falta la configuración manual en Cloudflare (sección 4). Sustituye a `propuesta-formulario.md`.

## 1. Cómo funciona

```
Navegador (sinsesgo.com)                         Worker "sinsesgo"                        Cloudflare
  Turnstile (Site Key, acción "contact")
  POST /api/contact  { name, email, interest,
        scope?, phone?, message?, website,
        turnstileToken }  ───────────────────►  1 método, origen, Content-Type
                                                 2 límite de frecuencia por IP
                                                 3 cuerpo ≤ 8 KB, JSON, honeypot
                                                 4 validación y sanitización  (422 si falla)
                                                 5 Siteverify (secreto en servidor)  ───►  challenges.cloudflare.com
                                                   success + hostname + action
                                                 6 env.EMAIL.send(...)  ───────────────►  Email Sending
  ◄── { ok:true }  solo si el envío fue aceptado
```

- `src/worker.js`: Worker. Sirve los assets (`env.ASSETS`) y atiende solo `POST /api/contact`. Con `run_worker_first: ["/api/*"]`, el resto del sitio se sirve directamente desde los assets.
- `assets/js/main.js`: bloque «3b) Envío de formularios» (contacto y modal «Hablemos»). Turnstile se carga al acercarse al formulario (contacto) o al llegar al paso 3 (modal), con `appearance: "interaction-only"`: normalmente es invisible y solo aparece si la verificación necesita interacción.
- El correo llega a `contacto@sinsesgo.com` desde `notificaciones@notify.sinsesgo.com`, con **Reply-To = correo validado del visitante**, asunto fijo `Nuevo mensaje desde sinsesgo.com` y versión de texto y HTML (todo el contenido del visitante va escapado).
- **No** se envía respuesta automática al visitante (el plan gratuito solo permite destinatarios verificados).

## 2. Seguridad

| Capa | Detalle |
|---|---|
| Turnstile obligatorio | Se valida en servidor con Siteverify; se exige `success`, `hostname` ∈ `ALLOWED_HOSTNAMES` y `action = "contact"`. Token de un solo uso: tras cada intento el front pide uno nuevo (`turnstile.reset`). |
| Secretos | `TURNSTILE_SECRET_KEY` solo existe en Cloudflare. La Site Key es pública y está en `main.js`. Nada sensible en el repositorio. |
| Destinatario fijo | El binding `EMAIL` está restringido en `wrangler.jsonc` a `destination_address = contacto@sinsesgo.com` y `allowed_sender_addresses = notificaciones@notify.sinsesgo.com`; además el código ignora cualquier `to/from/cc/bcc/replyTo/subject` del cliente. |
| Validación | Nombre 2–100; correo ≤ 254 con formato estricto (sin comas, espacios ni saltos de línea); interés y ámbito de una lista cerrada; celular opcional 7–30 caracteres numéricos; mensaje ≤ 2000. Campos que no son texto → 400. |
| Sanitización | Se eliminan caracteres de control y de dirección de texto; el nombre es de una sola línea; el asunto es constante (sin entrada del usuario) → sin inyección de encabezados. |
| Abuso | Origen (`Origin`) debe ser `https://sinsesgo.com` o `https://www.sinsesgo.com`; `Content-Type: application/json`; cuerpo máx. 8 KB (se corta la lectura); honeypot (`website`); límite de 5 solicitudes por IP cada 10 min por instancia del Worker («mejor esfuerzo»). |
| Errores | Respuestas genéricas; los códigos internos (`E_*`) solo van a los logs, sin datos del visitante ni secretos. |

## 3. Respuestas de `POST /api/contact`

| Código | Cuándo | Qué hace el front |
|---|---|---|
| 200 `{ok:true}` | Cloudflare aceptó el envío (devolvió `messageId`) | Muestra confirmación y limpia el formulario |
| 400 | JSON inválido, tipos incorrectos, honeypot | Error; conserva datos |
| 403 | Origen no permitido, o Turnstile fallido (token inválido/expirado/repetido, hostname o acción incorrectos) | Error; conserva datos; nuevo token |
| 413 / 415 | Cuerpo demasiado grande / tipo no JSON | Error |
| 422 | Validación; incluye `fields` con el motivo por campo | Muestra el primer motivo; conserva datos |
| 429 | Demasiadas solicitudes (`Retry-After`) | Error |
| 502 / 503 | Fallo de Email Sending o de Turnstile | Error; conserva datos; nuevo token |
| 500 | Falta el secreto o el binding | Error genérico |

## 4. Configuración manual pendiente en Cloudflare

1. **Secreto `TURNSTILE_SECRET_KEY`** (obligatorio). En *Workers & Pages → sinsesgo → Settings → Variables and Secrets → Add*: tipo **Secret**, nombre `TURNSTILE_SECRET_KEY`, valor = Secret Key del widget. Por CLI: `npx wrangler secret put TURNSTILE_SECRET_KEY`. Debe ir en las variables del **Worker (runtime)**, no en «Build variables and secrets» (esas solo existen durante la compilación). Como tipo *Secret* no se sobrescribe en cada deploy. Mientras no exista, `/api/contact` responde 500 y el formulario avisa que no está disponible.
2. **Widget de Turnstile**: en *Turnstile → widget de la Site Key → Hostname Management* deben figurar `sinsesgo.com` y `www.sinsesgo.com` (los que use el sitio).
3. **Email Sending**: confirmar que `notify.sinsesgo.com` está *Active* y que `contacto@sinsesgo.com` aparece como dirección de destino **verificada** (requisito del plan gratuito). No se activa Email Routing ni se tocan los DNS.
4. **Despliegue**: la integración con GitHub despliega al hacer push a `main`. Revisar que el build no falle con el nuevo `main` y el binding `send_email` (se valida en el deploy).
5. **Recomendado**: regla de *Rate Limiting* en el WAF para `POST /api/contact` (por ejemplo, 5 solicitudes por 10 minutos por IP). Es la protección «real» entre instancias; la del Worker es de respaldo. Verificar los límites de tu plan.
6. **Prueba real** tras el despliegue: enviar un mensaje desde sinsesgo.com, comprobar que llega a `contacto@sinsesgo.com` (revisar spam) con el Reply-To correcto, y revisar *Observability → Logs* ante cualquier error (`email_send_failed`, `turnstile_rejected`, `config_missing`).

Si se quiere probar también en `*.workers.dev`, añadir ese hostname a `ALLOWED_HOSTNAMES` (en `wrangler.jsonc`) y al widget de Turnstile.

## 5. Desarrollo y pruebas locales

- Pruebas del Worker (sin red ni claves reales): `node --test tests/worker.test.mjs` (Node ≥ 22.7; el aviso sobre `MODULE_TYPELESS_PACKAGE_JSON` es inofensivo).
- En local, `npx wrangler dev` usa el binding de correo en remoto (`"remote": true`) y **envía correos reales** al destinatario verificado. Para el secreto local, crear `.dev.vars` (está en `.gitignore`):
  ```
  TURNSTILE_SECRET_KEY=1x0000000000000000000000000000000AA   # clave de pruebas de Cloudflare (siempre pasa)
  ALLOWED_HOSTNAMES=localhost
  ```
  Con la clave de pruebas de Turnstile el `hostname` devuelto es `example.com`; para probar de punta a punta en local, añadirlo temporalmente a `ALLOWED_HOSTNAMES`. El front usa la Site Key real, que no valida en `localhost` salvo que se agregue ese hostname al widget.

## 6. Archivos

| Archivo | Papel |
|---|---|
| `src/worker.js` | Worker (`/api/contact` + assets) |
| `wrangler.jsonc` | Worker `sinsesgo`, assets, binding `EMAIL`, variable `ALLOWED_HOSTNAMES` |
| `.assetsignore` | Excluye `src/`, `tests/`, `docs/`, configuración y secretos locales de lo publicado |
| `tests/worker.test.mjs` | Pruebas del Worker |
| `assets/js/main.js` | Front: Turnstile, envío y estados |

## Investigación de mercados

- **Interés:** nueva opción «Investigación de mercados».
- **Cobertura (paso 2 del modal, cuando se elige ese interés):** Nacional, Varias entidades o regional, Estatal, Ciudad o municipio, Aún no lo sé.
- El Worker valida ambas listas (`INTERESTS` y `SCOPES` en `src/worker.js`). El correo las muestra como cualquier otro interés o ámbito.
