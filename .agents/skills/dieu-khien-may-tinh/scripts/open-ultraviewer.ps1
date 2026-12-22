#requires -Version 7.0
param([Parameter(Mandatory)][ValidateSet('ASUS-LAPTOP','DESKTOP-T9R33P2')][string]$ExpectedComputer)
$ErrorActionPreference='Stop';
if($env:COMPUTERNAME -ne $ExpectedComputer){throw 'Wrong machine'};
$app=Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'UltraViewer\UltraViewer_Desktop.exe';
$sig=Get-AuthenticodeSignature -LiteralPath $app;
if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.GetNameInfo('SimpleName',$false) -ne 'DUC FABULOUS CO.,LTD'){throw 'Unexpected publisher'};
$session=(Get-Process -Id $PID).SessionId;
if(!$session -or !(Get-Process explorer | Where-Object SessionId -eq $session)){throw 'No interactive desktop'};
if(!(Get-Process UltraViewer_Desktop -ErrorAction SilentlyContinue | Where-Object SessionId -eq $session)){Start-Process -FilePath $app -WorkingDirectory (Split-Path $app)};
Start-Sleep 4;
$p=Get-Process UltraViewer_Desktop -ErrorAction SilentlyContinue | Where-Object SessionId -eq $session;
[pscustomobject]@{PC=$env:COMPUTERNAME; Window=[bool]($p | Where-Object MainWindowHandle -ne 0); Running=[bool]$p; Service=[bool](Get-Process UltraViewer_Service -ErrorAction SilentlyContinue)} | ConvertTo-Json -Compress
