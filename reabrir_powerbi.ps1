# Volta a escrever o modelo e as paginas, valida-os e abre o Power BI. O Power BI tem de estar fechado.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:PYTHONUTF8 = '1'
if (Get-Process PBIDesktop -ErrorAction SilentlyContinue) { Write-Output 'Fecha primeiro o Power BI.'; exit 1 }
foreach ($modulo in 'src.modelo_pbi', 'src.relatorio', 'tests.esquemas_pbir') {
    & .\.venv\Scripts\python.exe -m $modulo
    if ($LASTEXITCODE -ne 0) { exit 1 }
}
powershell -NoProfile -ExecutionPolicy Bypass -File .\tests\validar_modelo.ps1
if ($LASTEXITCODE -ne 0) { exit 1 }
Invoke-Item .\powerbi\BPI.pbip
