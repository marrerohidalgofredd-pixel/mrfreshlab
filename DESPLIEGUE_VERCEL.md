# Despliegues con Vercel

Preferencia del usuario registrada el 2026-10-03: usar Vercel como plataforma preferida de despliegue para todos sus proyectos cuando lo solicite. Esta preparación no es un despliegue ni una migración terminada.

## Estado comprobado

- [x] Plugin Vercel instalado y habilitado según catálogo de plugins.
- [x] Guías de despliegue y API de Vercel consultadas.
- [x] Procedimiento y alcance registrados en las instrucciones del proyecto.
- [ ] Verificar autenticación y cuenta/equipo de destino: aún no comprobados; no hay herramientas Vercel invocables en esta sesión.
- [ ] Vincular cada proyecto al destino correcto cuando se solicite desplegarlo. No hay vínculo `.vercel` en desarrollo-codex ni CLI Vercel disponible en PATH al comprobarlo.

## Procedimiento al recibir una petición de despliegue

1. Leer instrucciones y estado del proyecto concreto. Usar las guías y el conector Vercel disponibles; si hace falta CLI, instalarla y autenticar mediante el flujo oficial, sin pedir contraseñas en el chat.
2. Consultar cuenta/equipo y proyectos existentes; reutilizar el correcto sin inventar identificadores ni crear duplicados. Resolver con el usuario solo una selección realmente ambigua o una autenticación que requiera su intervención.
3. Comprobar arquitectura, directorio de aplicación, compilación, rutas, variables y servicios externos. Preparar una raíz de despliegue mínima: nunca publicar la carpeta completa de trabajo, vídeos, históricos privados, bases locales, registros, archivos de continuidad o credenciales.
4. Configurar secretos en el entorno correspondiente. No incluirlos en código, variables públicas del navegador, Git ni mensajes. Mantener `.vercel/` fuera de Git.
5. Preparar almacenamiento duradero, autenticación y acceso entre servicios. Una URL `127.0.0.1` de este PC no conecta desde Vercel a este backend. No abrir un túnel público como sustituto de estos controles.
6. Crear una previsualización cuando el despliegue esté solicitado; verificar acceso/protección efectiva, carga, rutas, errores, lectura de datos, fallos y separación demo/PAPER/real. No asumir que una URL de preview es privada.
7. Publicar en producción conforme al alcance solicitado, con revisión aplicable y una versión anterior identificada para volver atrás. Registrar URL, proyecto, revisión desplegada, pruebas y configuración pendiente. No activar publicaciones por cada push durante esta preparación.

No contratar planes o servicios de pago por esta preferencia general. Evaluar compatibilidad y coste antes de elegir recursos. Para otros proyectos, aplicar este procedimiento a su arquitectura, sin copiar la configuración de MRFRESHlab automáticamente.

## Adaptación pendiente de MRFRESHlab

| Componente actual | Preparación para Vercel |
|---|---|
| Interfaz web de Claude | Candidata a desplegar en Vercel; requiere resolver revisión pendiente, acordar integración y configurar API accesible y autenticada. |
| Servidor Python local persistente | Separar los endpoints compatibles en funciones o mantener un servicio persistente complementario. El servidor local no se traslada sin cambios. |
| SQLite, capturas y archivos de estado | Elegir persistencia duradera y migración verificada; no usar el disco temporal de una función como base de datos permanente. |
| Supervisores de captura y trabajadores | Diseñar ejecución acotada o servicio de trabajadores; no arrancar bucles indefinidos dentro de una petición. |
| n8n local y conexiones OAuth | Siguen locales hasta diseñar conectividad y credenciales del entorno remoto. No copiar la base de credenciales. |

No se ha creado `vercel.json`: la raíz de aplicación y los servicios aún no están decididos. Añadirlo ahora daría una impresión incorrecta de compatibilidad. La preferencia es Vercel; si un componente necesita infraestructura complementaria, documentar esa necesidad antes de desplegar.

El desarrollo continúa en `codex/datos-v040`, con UI de Claude en su rama y revisión cruzada antes de integrar. Ningún despliegue habilita órdenes reales. No hay una nueva versión ni ZIP por esta preparación.

Fuentes oficiales consultadas: [Funciones](https://vercel.com/docs/functions), [Límites de funciones](https://vercel.com/docs/functions/limitations), [Configuración del proyecto](https://vercel.com/docs/project-configuration/vercel-json).
