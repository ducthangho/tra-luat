#requires -Version 7.0
param([Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9._-]{1,64}$')][string]$ExpectedComputer)
$ErrorActionPreference='Stop';
if($ExpectedComputer -notin @($env:COMPUTERNAME,[System.Net.Dns]::GetHostName())){throw 'Wrong machine'};
$app=Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'UltraViewer\UltraViewer_Desktop.exe';
$sig=Get-AuthenticodeSignature -LiteralPath $app;
if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.GetNameInfo('SimpleName',$false) -ne 'DUC FABULOUS CO.,LTD'){throw 'Unexpected publisher'};
$session=(Get-Process -Id $PID).SessionId;
if(!$session -or !(Get-Process explorer | Where-Object SessionId -eq $session)){throw 'No interactive desktop'};
if(!(Get-Process UltraViewer_Desktop -ErrorAction SilentlyContinue | Where-Object SessionId -eq $session)){Start-Process -FilePath $app -WorkingDirectory (Split-Path $app)};
Start-Sleep 4;
$p=Get-Process UltraViewer_Desktop -ErrorAction SilentlyContinue | Where-Object SessionId -eq $session;
[pscustomobject]@{PC=$env:COMPUTERNAME; Window=[bool]($p | Where-Object MainWindowHandle -ne 0); Running=[bool]$p; Service=[bool](Get-Process UltraViewer_Service -ErrorAction SilentlyContinue)} | ConvertTo-Json -Compress
