import click
from fabric import Connection


def clone_repository_vps(c, repo_url, project_name):
    """Clona el repositorio en el servidor VPS"""
    try:
        click.echo(f'📦 Clonando repositorio: {repo_url}')
        c.run(f'cd /var/www && git clone {repo_url} {project_name}')
        click.secho(f'✓ Repositorio clonado en /var/www/{project_name}', fg='green')
        return True
    except Exception as e:
        click.secho(f'✗ Error al clonar repositorio: {str(e)}', fg='red')
        return False


def remove_default_nginx(c):
    """Elimina la configuración default de Nginx"""
    try:
        click.echo('🗑️  Eliminando configuración default de Nginx...')

        # Eliminar archivo default
        c.run('rm -f /etc/nginx/sites-enabled/default', warn=True)

        click.secho('✓ Archivo default eliminado', fg='green')
        return True
    except Exception as e:
        click.secho(f'✗ Error al eliminar archivo default: {str(e)}', fg='red')
        return False


def create_archive_nginx(c, project_name):
    """Crea el archivo de configuración de Nginx para el proyecto"""
    try:
        click.echo(f'⚙️  Creando configuración de Nginx para {project_name}')

        nginx_config = f'''server {{
    listen 80;
    server_name _;

    root /var/www/{project_name};
    index index.html index.htm;

    location / {{
        try_files $uri $uri/ /index.html;
    }}

    error_page 404 /index.html;
}}'''

        # Crear archivo de configuración
        config_path = f'/etc/nginx/sites-available/{project_name}'
        c.run(f'cat > {config_path} << \'EOF\'\n{nginx_config}\nEOF')

        # Habilitar el sitio
        c.run(f'ln -sf /etc/nginx/sites-available/{project_name} /etc/nginx/sites-enabled/{project_name}')

        click.secho(f'✓ Configuración de Nginx creada en {config_path}', fg='green')
        return True
    except Exception as e:
        click.secho(f'✗ Error al crear configuración de Nginx: {str(e)}', fg='red')
        return False


def checkout_running_nginx(c):
    """Verifica que Nginx esté ejecutándose y recarga la configuración"""
    try:
        click.echo('🔄 Recargando configuración de Nginx...')

        # Verificar sintaxis de Nginx
        c.run('nginx -t')

        # Recargar Nginx
        c.run('systemctl reload nginx')

        click.secho('✓ Nginx reconfigurado y ejecutándose', fg='green')
        return True
    except Exception as e:
        click.secho(f'✗ Error al recargar Nginx: {str(e)}', fg='red')
        return False


def install_and_start_nginx(c):
    """Instala Nginx si no está instalado y lo inicia"""
    try:
        click.echo('📥 Descargando e instalando Nginx...')

        # Actualizar lista de paquetes
        c.run('apt-get update', warn=True)

        # Instalar Nginx
        c.run('apt-get install -y nginx', warn=True)

        # Iniciar servicio Nginx
        c.run('systemctl start nginx')

        # Habilitar Nginx para que inicie con el sistema
        c.run('systemctl enable nginx')

        click.secho('✓ Nginx instalado e iniciado', fg='green')
        return True
    except Exception as e:
        click.secho(f'✗ Error al instalar Nginx: {str(e)}', fg='red')
        return False


def updating_repository(c, project_name):
    """Actualiza el repositorio tirando los cambios más recientes"""
    try:
        click.echo(f'🔄 Actualizando repositorio de {project_name}...')

        c.run(f'cd /var/www/{project_name} && git pull origin main')

        click.secho(f'✓ Repositorio actualizado', fg='green')
        return True
    except Exception as e:
        click.secho(f'✗ Error al actualizar repositorio: {str(e)}', fg='red')
        return False


@click.command()
@click.option("--user", required=True, help="Usuario del VPS (ej: root)")
@click.option('--host', required=True, help='IP o dominio del VPS')
@click.option('--repository', required=True, help='URL del repositorio git a clonar')
@click.option('--project-name', required=True, help='Nombre del proyecto (directorio en /var/www)')
def connect_with_vps(user, host, repository, project_name):
    """Conecta al VPS y despliega una aplicación web estática con Nginx"""
    try:
        click.secho('🚀 Fast Deploy CLI - Desplegador de aplicaciones estáticas', fg='cyan', bold=True)
        click.echo(f'Conectando a {user}@{host}...')

        # Conectar al servidor
        c = Connection(f'{user}@{host}')

        # Verificar conexión
        c.run('echo "Conexión establecida"', hide=True)
        click.secho('✓ Conectado al servidor VPS', fg='green')

        # Workflow de despliegue
        click.echo('\n--- Iniciando despliegue ---\n')

        # 1. Instalar y levantar Nginx
        if not install_and_start_nginx(c):
            raise Exception('No se pudo instalar Nginx')

        # 2. Eliminar archivo default de Nginx
        if not remove_default_nginx(c):
            raise Exception('No se pudo eliminar archivo default')

        # 3. Clonar repositorio
        if not clone_repository_vps(c, repository, project_name):
            raise Exception('No se pudo clonar el repositorio')

        # 4. Crear configuración de Nginx
        if not create_archive_nginx(c, project_name):
            raise Exception('No se pudo crear la configuración de Nginx')

        # 5. Verificar y recargar Nginx
        if not checkout_running_nginx(c):
            raise Exception('No se pudo recargar Nginx')

        # Despliegue completado
        click.echo()
        click.secho('=' * 50, fg='green')
        click.secho('✓ ¡Deploy completado exitosamente!', fg='green', bold=True)
        click.secho('=' * 50, fg='green')
        click.echo(f'\nTu aplicación está disponible en: http://{host}')

    except Exception as e:
        click.secho(f'\n✗ Error durante el despliegue: {str(e)}', fg='red', bold=True)
        raise click.Abort()


if __name__ == "__main__":
    connect_with_vps()