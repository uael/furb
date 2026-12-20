param([string]$Log)
# Logs the commit charge of the machine, its limit, the available memory and the six largest processes every 2 s.
while ($true) {
  $m = Get-CimInstance Win32_PerfFormattedData_PerfOS_Memory
  $top = Get-Process | Sort-Object PrivateMemorySize64 -Descending | Select-Object -First 6 |
    ForEach-Object { '{0}:{1}:{2}' -f $_.ProcessName, $_.Id, [math]::Round($_.PrivateMemorySize64 / 1MB) }
  '{0} commit {1}/{2} MB avail {3} MB top {4}' -f (Get-Date -Format HH:mm:ss), [math]::Round($m.CommittedBytes / 1MB),
    [math]::Round($m.CommitLimit / 1MB), $m.AvailableMBytes, ($top -join ' ') | Add-Content $Log
  Start-Sleep -Seconds 2
}
