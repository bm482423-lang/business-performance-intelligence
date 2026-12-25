# Compara cada medida DAX com o valor da consulta SQL independente, nos 6 contextos de referencia.
# Uso, com o relatorio aberto e atualizado:  powershell -File tests\reconciliar_dax.ps1
# Tolerancia do plano: 0,01 euros ou 0,01 pontos percentuais. A referencia tem 6 casas decimais.
$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot
. "$PSScriptRoot\dax.ps1"
$ingles = [Globalization.CultureInfo]::InvariantCulture
$referencia = Import-Csv "$raiz\evidencias\kpis_referencia.csv" -Encoding UTF8
$formatos = @{}
foreach ($l in [IO.File]::ReadAllLines("$raiz\powerbi\medidas.dax")) {
    if ($l -match '^# (.+?) \| .+? \| (\w+)\s*$') { $formatos[$Matches[1]] = $Matches[2] }
}
$filtros = [ordered]@{
    'Total' = @()
    '2025' = @('Data[ano] = 2025')
    '2024' = @('Data[ano] = 2024')
    '2025 + Set*bal' = @('Data[ano] = 2025', 'Local[id_local] = 5')
    '2025 + Casa e Cozinha' = @('Data[ano] = 2025', 'Categoria[id_categoria] = 1')
    '2024 + Online (canal)' = @('Data[ano] = 2024', 'Canal[id_canal] = 2')
}
$saida = foreach ($c in $filtros.Keys) {
    $linhas = @($referencia | Where-Object { $_.contexto -like $c })
    if ($linhas.Count -eq 0) { throw "Sem referencia para $c" }
    $colunas = ($linhas | ForEach-Object { '"' + $_.kpi + '", [' + $_.kpi + ']' }) -join ', '
    $q = "EVALUATE CALCULATETABLE(ROW($colunas)" + $(($filtros[$c] | ForEach-Object { ", $_" }) -join '') + ')'
    $r = Invoke-Dax $q
    foreach ($l in $linhas) {
        $v = $r.PSObject.Properties["[" + $l.kpi + "]"].Value
        $dax = if ($null -eq $v -or $v -is [DBNull]) { $null } else { [double]$v }
        $sql = if ($l.valor -eq '') { $null } else { [double]::Parse($l.valor, $ingles) }
        $tol = if ($formatos[$l.kpi] -eq 'pct') { 0.0001 } else { 0.01 }
        $certo = if ($null -eq $dax -or $null -eq $sql) { ($null -eq $dax) -and ($null -eq $sql) } else { [math]::Abs($dax - $sql) -le $tol }
        [pscustomobject]@{ contexto = $l.contexto; kpi = $l.kpi
            sql = $(if ($null -ne $sql) { $sql.ToString('0.######', $ingles) }); dax = $(if ($null -ne $dax) { $dax.ToString('0.######', $ingles) })
            certo = $(if ($certo) { 'sim' } else { 'NAO' }) }
    }
}
$saida | Export-Csv "$raiz\evidencias\reconciliacao_dax.csv" -NoTypeInformation -Encoding UTF8
$erros = @($saida | Where-Object { $_.certo -eq 'NAO' })
$vazios = @($saida | Where-Object { -not $_.sql -and -not $_.dax }).Count
$erros | Format-Table -AutoSize | Out-String -Width 160
"$($saida.Count) comparacoes, $($erros.Count) diferentes, $vazios vazias nos dois lados"
if ($erros.Count) { exit 1 }
# Segmentos RFM e classes ABC: numero de clientes ou produtos e receita de 2025
$difs = 0; $total = 0
foreach ($s in Import-Csv "$raiz\evidencias\segmentos_referencia.csv" -Encoding UTF8) {
    $medida = if ($s.coluna -like 'Cliente*') { 'COUNTROWS(Cliente)' } else { '[' + "N$([char]250)mero de produtos" + ']' }
    $receita = "[Receita l$([char]237)quida]"
    $r = Invoke-Dax "EVALUATE CALCULATETABLE(ROW(""n"", $medida, ""v"", CALCULATE($receita, Data[ano] = 2025) + 0), $($s.coluna) = ""$($s.segmento)"")"
    $total++
    $n = [double]$r.PSObject.Properties['[n]'].Value; $v = [double]$r.PSObject.Properties['[v]'].Value
    if ($n -ne [double]$s.quantos -or [math]::Abs($v - [double]::Parse($s.receita_2025, $ingles)) -gt 0.01) { $difs++; Write-Output "DIFERENTE: $($s.segmento) $n $v" }
}
Write-Output "$total segmentos e classes, $difs diferentes"
if ($difs) { exit 1 }
