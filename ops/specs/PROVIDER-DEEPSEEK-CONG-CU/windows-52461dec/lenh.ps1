param([string]$Luot,[string]$Head,[string]$Nen)
$ErrorActionPreference='Continue'
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'; $env:PYTHONDONTWRITEBYTECODE='1'
Get-ChildItem env:CI_DANG_KY_* | % { Remove-Item "env:$($_.Name)" }
$env:TL_AGY_BIN="$env:LOCALAPPDATA\agy\bin\agy.EXE"; $env:Path="$env:LOCALAPPDATA\agy\bin;"+$env:Path
$sid='session_015GtxragebH5TKh1kG9v1BE'; $g="F:\tl-win\$sid"; $k='C:\tl-win\KHOA.txt'; $f='yyyy-MM-ddTHH:mm:ssZ'
$log="$g\$Luot.trang-thai.txt"
function Ghi($s){ Add-Content -LiteralPath $log -Value ((Get-Date).ToUniversalTime().ToString($f)+' '+$s) }
function DocKhoa { [string]$x=[IO.File]::ReadAllText($k); $x.Trim([char]0xFEFF,' ',"`r","`n") }
function GhiKhoa { $n=(Get-Date).ToUniversalTime(); [IO.File]::WriteAllText($k,"$sid`t$($script:t0.ToString($f))`t$($n.AddHours(2).ToString($f))`tdo bo ca windows $Luot #1927`t$($n.ToString($f))") }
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
    if(-not (Test-Path $do)){ git -c core.longpaths=true clone -q --no-checkout $w $do 2>&1 | % { Ghi "git: $_" }; git -C $do config core.abbrev 7; git -C $do config core.longpaths true; git -C $do fetch -q $w $c[1] 2>&1 | Out-Null }
    git -C $do checkout -q --detach $c[1] 2>&1 | % { Ghi "git: $_" }
    Ghi "cay $($c[0]) head=$((git -C $do rev-parse HEAD).Trim()) ban=$((git -C $do status --porcelain | Measure-Object).Count)" }
  $thu=Start-Job -ArgumentList "$g\do-$Luot",$o,$log -ScriptBlock { param($do,$o,$log)
    function Chay($ten,$cay,$lenh){ Set-Location $cay; $t=Get-Date; cmd /c "$lenh > `"$o\$ten.log`" 2>&1"; $d="$ten rc=$LASTEXITCODE giay=$([int]((Get-Date)-$t).TotalSeconds) head=$(git rev-parse HEAD) ban=$((git status --porcelain | Measure-Object).Count)"; Add-Content "$o\windows-rc.txt" $d; Add-Content $log $d }
    Chay 't2-uv' "$do-uv" 'python -u ops/deepseek_ban_va_test.py'
    Chay 't2-uv-id' "$do-uv" 'python F:\tl-win\session_015GtxragebH5TKh1kG9v1BE\nhoid.py'
    Chay 't1-nen' "$do-nen" 'python -u .claude/dev/ci_dang_ky_test.py'
    Chay 't1-uv' "$do-uv" 'python -u .claude/dev/ci_dang_ky_test.py' }
  while($thu.State -eq 'Running'){ Start-Sleep 30; if((DocKhoa).StartsWith("$sid`t")){ GhiKhoa } else { Ghi 'khoa khong con la cua phien' } }
  Ghi "windows $([IO.File]::ReadAllText("$o\windows-rc.txt").Trim())"
  $gio=(Get-Date).ToUniversalTime()
  Add-Content C:\tl-win\do-luong.csv "$($gio.ToString($f)),$sid,wp1927,$Head,m3-cap-$Luot,,,,$([int]($gio-$t0).TotalSeconds),wt5.ps1,,,may=DESKTOP-T9R33P2"
} finally {
  if((DocKhoa).StartsWith("$sid`t")){ [IO.File]::WriteAllBytes($k,[byte[]]@()); Ghi 'da nha khoa' }
  Ghi 'KET THUC'
}
