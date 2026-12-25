# Le o modelo em texto com a biblioteca do proprio Power BI Desktop.
# Deteta erros de escrita no TMDL sem abrir o Power BI. Nao calcula as medidas.
$ErrorActionPreference = 'Stop'
$global:bin = 'C:\Program Files\Microsoft Power BI Desktop\bin'
[string]$pasta = Join-Path (Split-Path $PSScriptRoot) 'powerbi\BPI.SemanticModel\definition'
[AppDomain]::CurrentDomain.add_AssemblyResolve([ResolveEventHandler]{
    param($s, $e)
    $p = Join-Path $global:bin (([Reflection.AssemblyName]$e.Name).Name + '.dll')
    if (Test-Path $p) { [Reflection.Assembly]::LoadFrom($p) } else { $null }
})
try {
    $dll = [Reflection.Assembly]::LoadFrom("$bin\Microsoft.PowerBI.Tabular.dll")
    try { $tipos = $dll.GetTypes() } catch { $tipos = $_.Exception.InnerException.Types }
    $serializador = $tipos | Where-Object { $_ -and $_.Name -eq 'TmdlSerializer' } | Select-Object -First 1
    $metodo = $serializador.GetMethods() | Where-Object { $_.Name -eq 'DeserializeDatabaseFromFolder' -and $_.GetParameters().Count -eq 1 } | Select-Object -First 1
    $bd = $metodo.Invoke($null, [object[]]@([string]$pasta))
} catch {
    $x = $_.Exception
    while ($x) { Write-Output ($x.GetType().Name + ': ' + $x.Message); $x = $x.InnerException }
    exit 1
}
$m = $bd.Model
Write-Output "Modelo valido: $($m.Tables.Count) tabelas, $($m.Relationships.Count) relacoes, $(($m.Tables | ForEach-Object { $_.Measures.Count } | Measure-Object -Sum).Sum) medidas"
