param([string]$Luot,[string]$Head,[string]$Nen)
$ErrorActionPreference='Continue'
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'; $env:PYTHONDONTWRITEBYTECODE='1'
Get-ChildItem env:CI_DANG_KY_* | % { Remove-Item "env:$($_.Name)" }
$env:TL_AGY_BIN="$env:LOCALAPPDATA\agy\bin\agy.EXE"; $env:Path="$env:LOCALAPPDATA\agy\bin;"+$env:Path
$sid='session_015GtxragebH5TKh1kG9v1BE'; $g="F:\tl-win\$sid"; $k='C:\tl-win\KHOA.txt'; $f='yyyy-MM-ddTHH:mm:ssZ'
$log="$g\$Luot.trang-thai.txt"
function Ghi($s){ Add-Content -LiteralPath $log -Value ((Get-Date).ToUniversalTime().ToString($f)+' '+$s) }
function DocKhoa { [string]$x=[IO.File]::ReadAllText($k); $x.Trim([char]0xFEFF,' ',"`r","`n") }
function GhiKhoa { $n=(Get-Date).ToUniversalTime(); [IO.File]::WriteAllText($k,"$sid`t$($script:t0.ToString($f))`t$($n.AddHours(2).ToString($f))`tdo bo ca windows $Luot #2135`t$($n.ToString($f))") }
$hetcho=(Get-Date).AddHours(7); Ghi 'cho khoa'
while((DocKhoa) -ne ''){ if((Get-Date) -gt $hetcho){ Ghi "het gio cho khoa: $(DocKhoa)"; exit 3 }; Start-Sleep (20 + (Get-Random -Maximum 20)) }
$script:t0=(Get-Date).ToUniversalTime(); GhiKhoa; Start-Sleep 3
if(-not (DocKhoa).StartsWith("$sid`t")){ Ghi 'mat khoa ngay sau khi ghi'; exit 4 }
Ghi 'da lay khoa'
try {
  $w="$g\rv"
  if(-not (Test-Path $w)){
    git -c core.longpaths=true clone -q --no-checkout https://github.com/ducthangho/tra-luat.git $w 2>&1 | % { Ghi "git: $_" }
    git -C $w config core.abbrev 7; git -C $w config core.longpaths true
  }
  git -C $w fetch -q origin 2>&1 | % { Ghi "git: $_" }
  if(Test-Path "$g\$Luot.bundle"){ git -C $w fetch -q "$g\$Luot.bundle" "+refs/heads/*:refs/bo/$Luot/*" 2>&1 | % { Ghi "git: $_" } }
  git -C $w checkout -q --detach $Head 2>&1 | % { Ghi "git: $_" }
  $h=(git -C $w rev-parse HEAD).Trim(); $ban=(git -C $w status --porcelain | Measure-Object).Count
  Ghi "head=$h ban=$ban"
  if($h -ne $Head -or $ban -ne 0){ Ghi 'DUNG: cay sai'; exit 5 }
  $o="$g\ra\$Luot"; New-Item -ItemType Directory -Force $o | Out-Null
  Ghi "actionlint $((actionlint -version 2>&1 | Select-Object -First 1)) shellcheck $((shellcheck --version 2>&1 | Select-String '^version') -join '') $(python --version) $(git --version)"
  foreach($c in @(@('nen',$Nen),@('uv',$Head))){ $do="$g\do-$Luot-$($c[0])"
    if(-not (Test-Path $do)){ git -c core.longpaths=true clone -q --no-checkout $w $do 2>&1 | % { Ghi "git: $_" }; git -C $do config core.abbrev 7; git -C $do config core.longpaths true; git -C $do remote set-url origin https://github.com/ducthangho/tra-luat; git -C $do fetch -q origin '+refs/heads/*:refs/remotes/origin/*' 0bf2a8a7a094d9df0a84eec807c5c5e5d89d87c2 2>&1 | Out-Null; git -C $do fetch -q $w $c[1] 2>&1 | Out-Null }
    git -C $do checkout -q --detach $c[1] 2>&1 | % { Ghi "git: $_" }
    Ghi "cay $($c[0]) head=$((git -C $do rev-parse HEAD).Trim()) ban=$((git -C $do status --porcelain | Measure-Object).Count)" }
  $thu=Start-Job -ArgumentList "$g\do-$Luot",$o,$log -ScriptBlock { param($do,$o,$log)
    function Chay($ten,$cay,$lenh){ Set-Location $cay; $t=Get-Date; cmd /c "$lenh > `"$o\$ten.log`" 2>&1"; $d="$ten rc=$LASTEXITCODE giay=$([int]((Get-Date)-$t).TotalSeconds) head=$(git rev-parse HEAD) ban=$((git status --porcelain | Measure-Object).Count)"; Add-Content "$o\windows-rc.txt" $d; Add-Content $log $d }
    $t=Get-Date; $viec=@(); $w=Split-Path (Split-Path $o)
    foreach($c in @('uv','nen')){
      $viec+=,@("ds-$c",$c,"python -u $w\wid.py $do-$c $o\ds-$c.json ds1899_ r812_ r813_ r834_ moc_dot_bien") }
    $viec+=,@("tm-uv",'uv',"python -u $w\tmutw.py $do-uv $o\tm-uv.json")
    $p=$viec | % { $x=Start-Process cmd -WorkingDirectory "$do-$($_[1])" -WindowStyle Hidden -PassThru -ArgumentList "/c $($_[2]) > $o\$($_[0]).log 2>&1"; $null=$x.Handle; $x }
    $p | Wait-Process
    0..($viec.Count-1) | % { $c=$viec[$_][1]; $d="$($viec[$_][0]) rc=$($p[$_].ExitCode) head=$(git -C "$do-$c" rev-parse HEAD) ban=$((git -C "$do-$c" status --porcelain | Measure-Object).Count)"; Add-Content "$o\windows-rc.txt" $d; Add-Content $log $d }
    Add-Content $log "sau bo song song giay=$([int]((Get-Date)-$t).TotalSeconds)" }
  while($thu.State -eq 'Running'){ Start-Sleep 30; if((DocKhoa).StartsWith("$sid`t")){ GhiKhoa } else { Ghi 'khoa khong con la cua phien' } }
  Ghi "windows $([IO.File]::ReadAllText("$o\windows-rc.txt").Trim())"
  $gio=(Get-Date).ToUniversalTime()
  Add-Content C:\tl-win\do-luong.csv "$($gio.ToString($f)),$sid,wp2135,$Head,m3-cap-$Luot,,,,$([int]($gio-$t0).TotalSeconds),wt35.ps1,,,may=DESKTOP-T9R33P2"
} finally {
  if((DocKhoa).StartsWith("$sid`t")){ [IO.File]::WriteAllBytes($k,[byte[]]@()); Ghi 'da nha khoa' }
  Ghi 'KET THUC'
}
