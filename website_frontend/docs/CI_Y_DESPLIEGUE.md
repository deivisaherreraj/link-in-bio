# GitHub valida; Railway despliega

El workflow **CI · Link in Bio** reemplaza **Deploy to Railway**. Antes, GitHub tenía un paso de despliegue con Railway CLI y el servicio ya estaba conectado al mismo repositorio y a la rama produccion. Mantener ambos mecanismos podía disparar dos despliegues; por eso se retira el paso de GitHub, no el servicio de Railway.

| Archivo | Cambio y motivo |
| --- | --- |
| .github/workflows/ci-link-in-bio.yml | Ejecuta Ruff, mypy y pytest en PR y pushes a `desarrollo` y `produccion`, y en ejecuciones manuales. Usa Python 3.12 y la misma versión de uv del Dockerfile, instala con uv.lock y solo tiene permisos de lectura. No instala Railway CLI ni utiliza tokens de Railway. |
| .github/workflows/deploy-railway.yml | Retirado para que no quede una segunda ruta de despliegue. |
| website_frontend/tests/test_deployment_contract.py | Comprueba los disparadores y la separación entre CI y despliegue; mantiene la protección del Dockerfile y del modo de un puerto. |
| website_frontend/docs/CI_Y_DESPLIEGUE.md | Describe la separación y el orden de activación. |

Railway despliega desde GitHub; `/ping` sigue siendo el chequeo de salud del contenedor. Consulta [Ambientes y promoción de cambios](AMBIENTES_Y_RAMAS.md) para el flujo de ambas ramas. La verificación de Supabase se ejecuta aparte; no depende de este workflow.

## Activación de Wait for CI

**Estado (20 de diciembre de 2026):** `Wait for CI` no está activo en producción. Railway no conservó el cambio al publicarlo; el [caso está reportado](https://station.railway.com/questions/wait-for-ci-turns-off-after-applying-the-9d8d1ce7). Hasta que se resuelva, verifica el CI del PR antes de fusionarlo.

1. Comprobar que el workflow nuevo completa las pruebas en el PR.
2. Fusionar y verificar una ejecución de tipo push en produccion. Confirmar que Railway no recibe ningún despliegue por CLI.
3. Después de esa prueba, habilitar [Wait for CI en Railway](https://docs.railway.com/deployments/github-autodeploys#wait-for-ci). No habilitarlo mientras el workflow esté inactivo. Con esa opción habilitada, Railway espera los checks de GitHub antes de desplegar.
4. No eliminar los secretos antiguos de GitHub hasta comprobar si otro workflow o entorno los utiliza. Este CI no los necesita.
