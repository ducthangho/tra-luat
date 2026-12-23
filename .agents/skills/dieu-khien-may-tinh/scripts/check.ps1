#requires -Version 7.0
param([Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9._-]{1,64}$')][string]$ExpectedComputer,[switch]$ShowId)
$ErrorActionPreference='Stop';
if($ExpectedComputer -notin @($env:COMPUTERNAME,[System.Net.Dns]::GetHostName())){throw 'Wrong PC'};
$crd=Get-Service chromoting -ErrorAction SilentlyContinue;
$ad=Get-Service AnyDesk -ErrorAction SilentlyContinue;
$status='Unknown';
$address='';
$version='';
$valid=$false;
foreach($root in @([Environment]::GetFolderPath('ProgramFilesX86'),[Environment]::GetFolderPath('ProgramFiles'))){if(!$root){continue};
$app=Join-Path $root 'AnyDesk\AnyDesk.exe';
if(!(Test-Path -LiteralPath $app)){continue};
try { $sig=Get-AuthenticodeSignature -LiteralPath $app } catch { continue };
if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.GetNameInfo('SimpleName',$false) -ne 'AnyDesk Software GmbH'){continue};
$valid=$true;
$version=(Get-Item -LiteralPath $app).VersionInfo.ProductVersion;
if($ad.Status -eq 'Running' -and (Get-Process AnyDesk -ErrorAction SilentlyContinue)){$status=(& $app --get-status | Out-String).Trim();
if($status -notin @('online','offline')){$status='Unknown'};
if($ShowId){$n=(& $app --get-id | Out-String).Trim();
if($n -match '^[0-9]{9,10}$'){$address=$n}}};
break};
[pscustomobject]@{PC=$env:COMPUTERNAME;AnyDeskService=[string]$ad.Status;Signed=$valid;Version=$version;Network=$status;Address=$address;GoogleService=[string]$crd.Status;UltraViewerUI=[bool](Get-Process UltraViewer_Desktop -ErrorAction SilentlyContinue | Where-Object MainWindowHandle -ne 0);GoogleHost=[bool](Get-Process remoting_host -ErrorAction SilentlyContinue)} | ConvertTo-Json -Compress
