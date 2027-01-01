# Prueba aislada: Reflex 0.12.1 en un puerto

> **Documento histórico.** Registra el ensayo previo a la migración y no describe la operación actual. El comportamiento vigente está en la [guía del modo nativo](../REFLEX_PUERTO_UNICO.md).

Base: 4275f96 (producción). Esta rama no cambia el entorno de Railway ni las reglas de despliegue de GitHub Actions.

El contenedor usa el servidor de producción de Reflex para servir HTML, assets y eventos por el mismo puerto. Ya no necesita Caddy ni fuerza SIGKILL. Reflex genera el frontend al arrancar, así que conviene medir el tiempo del primer arranque en Railway antes de promover el cambio. La API personalizada de FastAPI sigue disponible en desarrollo local, pero no se monta en modo producción: el Caddy anterior tampoco publicaba esas rutas. No fijar API_URL para una app y su backend servidos desde el mismo origen.

## Ejecutar el contenedor localmente

Desde website_frontend:

    docker build -t link-in-bio-reflex-trial .
    docker run --rm -p 127.0.0.1:8080:8080 -e PORT=8080 link-in-bio-reflex-trial

Para verificar los datos reales, usar un proyecto Supabase de prueba o credenciales de solo lectura con las políticas RLS apropiadas. Pasar SUPABASE_URL y SUPABASE_KEY al contenedor en tiempo de ejecución, desde un archivo de entorno local fuera del repositorio; no introducir secretos como argumentos del build. Sin estas variables, la app usa el comportamiento de respaldo y eso no confirma la integración con Supabase. Para un entorno persistente, configurar REFLEX_SECRET_KEY como secreto; sin ella las sesiones se reinician cuando se reinicia el proceso.

## Qué verificar en una instancia de ensayo

1. Abrir / y confirmar que aparecen los proyectos esperados, no solo el contenido de respaldo.
2. Abrir /blog, activar un filtro y comprobar que la lista cambia. Los eventos del navegador deben ir al mismo origen que el HTML.
3. Abrir directamente /blog/estructurar-api-net-saas y recargar. Confirmar que se mantiene el artículo.
4. Confirmar que /ping responde y que ninguna de /featured, /schedule, /config-avatar-status, /live, /docs y /openapi.json expone la API privada.
5. Medir arranque y comprobar un cierre normal con SIGTERM. En Railway usar un servicio de ensayo, no conectar esta rama al servicio de producción.

Si Railway termina HTTPS delante del contenedor, fijar REFLEX_DEPLOY_URL al origen HTTPS exacto de la instancia de ensayo y verificar la conexión y la cookie de sesión desde su dominio público. No habilitar orígenes comodín para resolver una prueba fallida.

## Resultado de la prueba local

- Dependencias de ejecución instaladas con uv sync --locked --no-dev --no-install-project.
- Ruff (formato y lint), mypy y 168 pruebas de pytest correctas.
- Modo de producción verificado con Chromium en un puerto: inicio, registro cargado a través de un servidor local que simula el REST de Supabase, filtro reactivo del blog por WebSocket, artículo abierto directo y recargado, y API privada no publicada.
- El proceso local terminó con un solo SIGTERM. Esto no valida el apagado del contenedor en Railway.
- Pendientes de una prueba en Railway: construir la imagen Docker, verificar arranque y dominios HTTPS, y probar con un Supabase real. No se desplegó esta rama.

## Comparación con el despliegue que mantiene Caddy

La segunda prueba local confirmó la sesión de navegador con HTTP 200 y el filtro del blog por WebSocket, además de la portada con datos simulados de Supabase y la recarga del artículo. Hay una diferencia que conviene comprobar antes de migrar: sin Caddy, `/featured` devuelve HTTP 200 con el HTML de respaldo de la aplicación, no los datos de la API privada. Con Caddy esa URL devuelve HTTP 404. Conviene decidir si se exige conservar ese código para rutas inexistentes antes de promover el modo nativo. No se modificó el código ni se desplegó esta rama para esta segunda prueba.

## Implementación posterior

La diferencia de estado HTTP descrita arriba se corrigió en esta misma rama. Consulta la [guía actual del modo nativo](../REFLEX_PUERTO_UNICO.md) para ver el comportamiento final, los archivos y las pruebas.
