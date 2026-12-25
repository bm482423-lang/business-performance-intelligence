# Funcao comum: liga ao motor do Power BI Desktop que estiver aberto e corre consultas DAX. So le.
$bin = 'C:\Program Files\Microsoft Power BI Desktop\bin'
try { Add-Type -Path "$bin\Microsoft.PowerBI.AdomdClient.dll" } catch [System.Reflection.ReflectionTypeLoadException] { }
$motor = Get-Process msmdsrv -ErrorAction Stop | Sort-Object StartTime | Select-Object -Last 1
$porta = (Get-NetTCPConnection -State Listen -OwningProcess $motor.Id | Select-Object -First 1).LocalPort
$ligacao = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$porta")
$ligacao.Open()
function Invoke-Dax([string]$consulta) {
    $c = $ligacao.CreateCommand(); $c.CommandText = $consulta; $c.CommandTimeout = 300
    $r = $c.ExecuteReader()
    try {
        while ($r.Read()) {
            $linha = [ordered]@{}
            for ($i = 0; $i -lt $r.FieldCount; $i++) { $linha[$r.GetName($i)] = $r.GetValue($i) }
            [pscustomobject]$linha
        }
    } finally { $r.Close() }
}
