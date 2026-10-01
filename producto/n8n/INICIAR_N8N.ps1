$ErrorActionPreference = 'Stop'
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'Falta Docker Desktop. Instala Docker Desktop para Windows desde https://docs.docker.com/desktop/setup/install/windows-install/ y abrelo antes de continuar.'
}
$taskCompose = Join-Path $PSScriptRoot 'compose.yaml'
& docker compose -p mrfreshlab-n8n -f $taskCompose up -d
if ($LASTEXITCODE -ne 0) { throw 'No se pudo iniciar n8n. Comprueba Docker y la conexion.' }
Write-Host 'n8n iniciandose en http://localhost:5678. Completa tu cuenta local e importa supervision.json.'
