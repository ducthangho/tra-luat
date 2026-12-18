$k = 'C:\tl-win\KHOA.txt'
$t = ''
if (Test-Path $k) { $t = '' + (Get-Content -Raw $k) }
Write-Output ('KHOA=[' + $t.Trim() + ']')
$cpu = (Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average
$os = Get-CimInstance Win32_OperatingSystem
Write-Output ('CPU=' + $cpu + ' RAM_trong_MB=' + [int]($os.FreePhysicalMemory/1024))
if ($t.Trim() -ne '') { Write-Output 'DUNG: khoa dang co nguoi giu'; exit 3 }
$p = Start-Process -FilePath python -ArgumentList 'C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1\chay_ag_ma.py' -WorkingDirectory 'C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1' -WindowStyle Hidden -PassThru
Write-Output ('PID=' + $p.Id)
