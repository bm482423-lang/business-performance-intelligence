# Cria a base de dados do projeto. Corre-se uma vez, depois de instalar o PostgreSQL.
# Pede a palavra-passe do utilizador "postgres", usa-a uma vez e nao a guarda.
# Cria um utilizador proprio ("bpi"), com palavra-passe aleatoria, que fica em
# %USERPROFILE%\.bpi\pgpass.conf, fora da pasta do projeto.
$ErrorActionPreference = 'Stop'
$psql = 'C:\Program Files\PostgreSQL\17\bin\psql.exe'
if (-not (Test-Path $psql)) { Write-Host 'Nao encontrei o PostgreSQL 17. Instala-o primeiro.' -ForegroundColor Red; exit 1 }

$pasta = Join-Path $env:USERPROFILE '.bpi'
$ficheiro = Join-Path $pasta 'pgpass.conf'
if (Test-Path $ficheiro) { Write-Host "Ja existe $ficheiro. Nao alterei nada." -ForegroundColor Yellow; exit 1 }

$segura = Read-Host 'Palavra-passe que escolheste para o PostgreSQL' -AsSecureString
$bytes = New-Object byte[] 24
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
$nova = -join ($bytes | ForEach-Object { $_.ToString('x2') })
try {
    $env:PGPASSWORD = [Net.NetworkCredential]::new('', $segura).Password
    $ErrorActionPreference = 'Continue'
    "CREATE ROLE bpi LOGIN PASSWORD '$nova';" | & $psql -h localhost -U postgres -d postgres -v ON_ERROR_STOP=1 -q
    if ($LASTEXITCODE -ne 0) { Write-Host 'Falhou. Confirma a palavra-passe e tenta outra vez.' -ForegroundColor Red; exit 1 }
    "CREATE DATABASE bpi OWNER bpi ENCODING 'UTF8' TEMPLATE template0;" | & $psql -h localhost -U postgres -d postgres -v ON_ERROR_STOP=1 -q
    if ($LASTEXITCODE -ne 0) { Write-Host 'O utilizador foi criado, mas a base de dados nao.' -ForegroundColor Red; exit 1 }
} finally {
    Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
}
New-Item -ItemType Directory -Force $pasta | Out-Null
[IO.File]::WriteAllText($ficheiro, "localhost:5432:bpi:bpi:$nova`n")
Write-Host 'Tudo pronto: base de dados "bpi" criada.' -ForegroundColor Green
