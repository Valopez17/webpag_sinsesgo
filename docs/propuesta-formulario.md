# Propuesta: formulario de contacto funcional (SUPERADA)

> Esta propuesta ya fue implementada con Cloudflare Email Sending (binding `send_email`) y Turnstile. Ver `formulario-contacto.md`.

Estado actual: el sitio se sirve con Cloudflare Workers Static Assets (`wrangler.jsonc`, proyecto `sinsesgo`). Los formularios (sección de contacto y modal "Hablemos") **no envían nada**: validan y muestran un aviso honesto con el correo `contacto@sinsesgo.com`. No hay credenciales en el repositorio.

## Arquitectura propuesta

Agregar un script de Worker al mismo proyecto, que atienda solo `POST /api/contact` y deje el resto a los archivos estáticos:

```jsonc
{
  "name": "sinsesgo",
  "main": "src/worker.js",
  "assets": { "directory": "./", "binding": "ASSETS", "run_worker_first": ["/api/*"] }
}
```

(`src/` debe añadirse a `.assetsignore`.) Verificar en la documentación vigente de Cloudflare la sintaxis de `run_worker_first`.

Flujo:
1. El navegador envía `fetch('/api/contact', { method:'POST', body: JSON })` (mismo origen, sin CORS).
2. El Worker valida: método, tamaño máximo, nombre y correo obligatorios, longitud de campos, lista cerrada de "interés" y "ámbito", y un campo trampa (*honeypot*) vacío.
3. Verifica el token de **Cloudflare Turnstile** contra `siteverify`.
4. Envía el correo al equipo y responde `200` solo si el envío fue aceptado; ante cualquier fallo responde error y el front muestra "No se pudo enviar", nunca un éxito simulado.

## Opciones de envío del correo

| Opción | Ventajas | Consideraciones |
|---|---|---|
| **Cloudflare Email Routing + binding `send_email`** | Todo dentro de Cloudflare, sin tercero ni API key | Solo envía a destinatarios verificados en Email Routing (por ejemplo `contacto@sinsesgo.com`); el correo se arma con MIME en el Worker |
| **Resend / Postmark / similar (API HTTP)** | Entregabilidad y registros de envío; plantillas | Requiere cuenta, verificar el dominio (SPF/DKIM) y una API key |

Recomendación inicial: Email Routing + `send_email` si `contacto@sinsesgo.com` ya enruta a un buzón del equipo; si se necesita historial o responder desde el mismo remitente, usar un proveedor de correo transaccional.

## Secretos y configuración

- Secretos solo en Cloudflare: `wrangler secret put TURNSTILE_SECRET` (y `MAIL_API_KEY` si se usa proveedor). Nunca en el repositorio ni en el front.
- Públicos (pueden ir en el código): la *site key* de Turnstile y la ruta `/api/contact`.
- Destino y remitente como variables en `wrangler.jsonc` (`vars`), sin datos sensibles.

## Cambios en el front (cuando se apruebe)

- Enviar con `fetch`, deshabilitar el botón mientras se procesa y mostrar éxito **solo** con respuesta `2xx`.
- Añadir el widget de Turnstile y el campo honeypot oculto.
- Incluir `Celular o WhatsApp` (modal) en la carga útil si se completa.
- Mantener el aviso con el correo directo como respaldo cuando el servicio falle.

## Privacidad y operación

- Los mensajes contienen datos personales: definir aviso de privacidad y no registrar el contenido en logs.
- Límite de frecuencia (regla de Rate Limiting de Cloudflare sobre `/api/*`).
- Prueba con `wrangler dev` y un destino de prueba antes de publicar.

## Pendientes de decisión

1. Opción de envío (Email Routing o proveedor).
2. Buzón destino y remitente.
3. Si el celular/WhatsApp será obligatorio.
4. Texto del aviso de privacidad.
