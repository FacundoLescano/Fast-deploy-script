# Fast Deploy CLI

Una herramienta CLI para desplegar aplicaciones web estáticas en un servidor VPS con Nginx de forma automatizada.

## Características

- 🚀 Despliegue automático con un solo comando
- 📦 Clona repositorios git automáticamente
- ⚙️ Configura Nginx sin intervención manual
- 🔄 Actualiza aplicaciones existentes
- 🛡️ Manejo robusto de errores con mensajes claros

## Requisitos Previos

### En tu máquina local

- Python 3.7+
- pip (gestor de paquetes de Python)

### En el servidor VPS

- Acceso SSH disponible
- Usuario con permisos sudo (o acceso root)
- Ubuntu/Debian (usa `apt-get`)

## Instalación

### 1. Clonar o descargar el proyecto

```bash
git clone <tu-repositorio>
cd fast-deploy-cli
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

Si no tienes `requirements.txt`, instala manualmente:

```bash
pip install click fabric
```

## Uso

### Comando Básico

```bash
python main.py --user <usuario> --host <ip-o-dominio> --repository <url-repo> --project-name <nombre-proyecto>
```

### Parámetros

| Parámetro | Descripción | Ejemplo |
|-----------|-------------|---------|
| `--user` | Usuario del VPS (recomendado: root) | `root` |
| `--host` | IP o dominio del VPS | `192.168.1.100` o `mi-servidor.com` |
| `--repository` | URL del repositorio git a clonar | `https://github.com/usuario/repo.git` |
| `--project-name` | Nombre del proyecto (directorio en /var/www) | `mi-app` |

### Ejemplo Completo

```bash
python main.py \
  --user root \
  --host 192.168.1.100 \
  --repository https://github.com/miusuario/mi-web-estatica.git \
  --project-name mi-web-estatica
```

### Con autenticación por clave SSH

Si usas autenticación por clave SSH (recomendado), asegúrate de que tu clave esté en `~/.ssh/id_rsa`:

```bash
python main.py --user ubuntu --host mi-servidor.com --repository https://github.com/usuario/repo.git --project-name mi-app
```

## Flujo de Despliegue

El script ejecuta automáticamente los siguientes pasos:

1. **Instalar Nginx** - Descarga e instala el servidor web
2. **Eliminar configuración default** - Remueve la config por defecto
3. **Clonar repositorio** - Clona tu proyecto en `/var/www/{project-name}`
4. **Crear configuración Nginx** - Genera archivo de configuración personalizado
5. **Recargar Nginx** - Verifica la sintaxis y recarga el servicio

## Estructura del Proyecto

```
fast-deploy-cli/
├── main.py          # Script principal
├── README.md        # Este archivo
└── requirements.txt # Dependencias de Python
```

## Configuración Nginx Generada

El script crea automáticamente una configuración para aplicaciones Single Page App (SPA):

```nginx
server {
    listen 80;
    server_name _;

    root /var/www/{project-name};
    index index.html index.htm;

    location / {
        try_files $uri $uri/ /index.html;
    }

    error_page 404 /index.html;
}
```

Esta configuración:
- Sirve archivos estáticos desde `/var/www/{project-name}`
- Redirige todas las rutas no encontradas a `index.html` (ideal para SPAs)
- Escucha en el puerto 80

## Solución de Problemas

### Error: "Permission denied"

Asegúrate de que:
- Tu usuario tiene permisos sudo
- Estás usando el usuario correcto (`--user`)
- Tienes acceso SSH configurado correctamente

### Error: "No se pudo clonar el repositorio"

Verifica que:
- La URL del repositorio es correcta
- El repositorio es público (o tienes credenciales SSH configuradas)
- El VPS tiene acceso a internet

### Error: "Error al crear configuración de Nginx"

Comprueba que:
- El directorio `/var/www` existe
- Tienes permisos de escritura en `/etc/nginx/`
- No hay conflictos de puertos (puerto 80 disponible)

### Error: "Error al recargar Nginx"

Verifica que:
- La sintaxis de Nginx es correcta
- No hay procesos de Nginx conflictivos
- El puerto 80 no está en uso

## Actualizar una Aplicación Existente

Si ya tienes una aplicación desplegada, puedes:

1. **Actualizar manualmente** - Hacer SSH y ejecutar `git pull` en el directorio
2. **Redelegar** - Ejecutar el script nuevamente para redesplegear

La función `updating_repository()` está disponible para futuras mejoras.

## Seguridad

### Recomendaciones

- 🔐 Usa autenticación por clave SSH en lugar de contraseña
- 🛡️ Configura un firewall en tu VPS
- 🔒 Considera usar HTTPS con certificados SSL/TLS
- 👤 Evita usar root directamente; crea un usuario dedicado

### Para producción

Si planeas usar esto en producción:

1. **Agregar SSL/TLS** - Modificar la configuración de Nginx para HTTPS
2. **Validar entrada** - Sanitizar parámetros de entrada
3. **Registrar eventos** - Implementar logging más detallado
4. **Automatizar** - Integrar con CI/CD (GitHub Actions, GitLab CI, etc.)

## Ejemplo de Integración con CI/CD

Puedes automatizar el despliegue con GitHub Actions:

```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to VPS
        run: |
          pip install click fabric
          python main.py \
            --user ${{ secrets.VPS_USER }} \
            --host ${{ secrets.VPS_HOST }} \
            --repository ${{ github.repository }} \
            --project-name mi-app
```

## Funciones Disponibles

### `clone_repository_vps(c, repo_url, project_name)`
Clona el repositorio git en `/var/www/{project_name}`

### `remove_default_nginx(c)`
Elimina la configuración default de Nginx

### `create_archive_nginx(c, project_name)`
Crea el archivo de configuración personalizado de Nginx

### `checkout_running_nginx(c)`
Verifica la sintaxis y recarga el servicio Nginx

### `install_and_start_nginx(c)`
Instala Nginx e inicia el servicio

### `updating_repository(c, project_name)`
Actualiza el repositorio con `git pull`

## Limitaciones

- Solo soporta repositorios públicos (sin autenticación adicional)
- No configura SSL/TLS (requiere post-procesamiento)
- Solo funciona con sistemas basados en Debian/Ubuntu
- No incluye compresión de assets ni build process

## Roadmap

- [ ] Soporte para HTTPS automático con Let's Encrypt
- [ ] Opción para build scripts (build.sh, npm install, etc.)
- [ ] Soporte para múltiples proyectos en un mismo VPS
- [ ] Backups automáticos antes de despliegue
- [ ] Historial de despliegues

## Licencia

MIT - Libre para usar, modificar y distribuir

## Autor

Creado con ❤️ para desarrolladores

## Soporte

Si encuentras problemas o tienes sugerencias, abre un issue en el repositorio.

---

**Última actualización:** 2025-11-29
