param([string]$Luot,[string]$Head,[string]$Nen,[string]$Che)
$ErrorActionPreference='Continue'
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'; $env:PYTHONDONTWRITEBYTECODE='1'
Get-ChildItem env:CI_DANG_KY_* | % { Remove-Item "env:$($_.Name)" }
$env:TL_AGY_BIN="$env:LOCALAPPDATA\agy\bin\agy.EXE"; $env:Path="$env:LOCALAPPDATA\agy\bin;"+$env:Path
$sid='session_015GtxragebH5TKh1kG9v1BE'; $g="F:\tl-win\$sid"; $k='C:\tl-win\KHOA.txt'; $f='yyyy-MM-ddTHH:mm:ssZ'
$log="$g\$Luot.trang-thai.txt"
function Ghi($s){ Add-Content -LiteralPath $log -Value ((Get-Date).ToUniversalTime().ToString($f)+' '+$s) }
function DocKhoa { [string]$x=[IO.File]::ReadAllText($k); $x.Trim([char]0xFEFF,' ',"`r","`n") }
function GhiKhoa { $n=(Get-Date).ToUniversalTime(); [IO.File]::WriteAllText($k,"$sid`t$($script:t0.ToString($f))`t$($n.AddHours(2).ToString($f))`tdo bo ca windows $Luot #2167`t$($n.ToString($f))") }
$hetcho=(Get-Date).AddHours(7); Ghi 'cho khoa'
while((DocKhoa) -ne ''){ if((Get-Date) -gt $hetcho){ Ghi "het gio cho khoa: $(DocKhoa)"; exit 3 }; Start-Sleep (20 + (Get-Random -Maximum 20)) }
$script:t0=(Get-Date).ToUniversalTime(); GhiKhoa; Start-Sleep 3
if(-not (DocKhoa).StartsWith("$sid`t")){ Ghi 'mat khoa ngay sau khi ghi'; exit 4 }
Ghi 'da lay khoa'
try {
  $cu='C:\tl-win\sao-luu\wp1992-20261229'; if((Test-Path $cu) -and (Test-Path 'C:\tl-win\sao-luu\wp1992-20261230\w92\kho.bundle')){ [IO.Directory]::Delete($cu,$true); Ghi "xoa goi do: con=$(Test-Path $cu)" }
  $w="$g\k67"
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
    if(-not (Test-Path $do)){ git -c core.longpaths=true clone -q --shared --no-checkout $w $do 2>&1 | % { Ghi "git: $_" }; git -C $do config core.abbrev 7; git -C $do config core.longpaths true; git -C $do remote set-url origin https://github.com/ducthangho/tra-luat }
    git -C $do checkout -q --detach $c[1] 2>&1 | % { Ghi "git: $_" }
    Ghi "cay $($c[0]) head=$((git -C $do rev-parse HEAD).Trim()) ban=$((git -C $do status --porcelain | Measure-Object).Count)" }
  $thu=Start-Job -ArgumentList $g,$Luot,$o,$log,$Che -ScriptBlock { param($g,$Luot,$o,$log,$Che)
    function Bao($d){ Add-Content -Encoding UTF8 "$o\windows-rc.txt" $d; Add-Content -Encoding UTF8 $log $d }
    $env:Path+=';C:\Program Files\GitHub CLI'; $env:GIT_TERMINAL_PROMPT='0'

    $w="$g\k67"; $gc="$g.t6"; New-Item -ItemType Directory -Force $gc | Out-Null; $du='.don-rac-cho-20200101T000000Z-0123abcd'
    foreach($x in "$gc\c_moi","$gc\c_du$du"){ if(-not (Test-Path $x)){ git -c core.longpaths=true clone -q https://github.com/ducthangho/tra-luat.git $x 2>&1 | % { Bao "git: $_" } } }
    foreach($x in "$gc.wt_moi","$gc.wt_du$du"){ if(-not (Test-Path $x)){ git -C $w worktree add -q --detach $x origin/master 2>&1 | % { Bao "git: $_" } } }
    $cu=(Get-Date).AddDays(-3); foreach($x in "$gc\c_moi","$gc\c_du$du","$gc.wt_moi","$gc.wt_du$du"){ Get-ChildItem -LiteralPath $x -Recurse -Force | % { $a=$_.Attributes; if($a -band [IO.FileAttributes]::ReadOnly){ $_.Attributes=$a -bxor [IO.FileAttributes]::ReadOnly }; $_.LastWriteTime=$cu; $_.Attributes=$a }; (Get-Item -LiteralPath $x -Force).LastWriteTime=$cu }
    foreach($r in ,@('mau',$gc)){ foreach($c in 'nen','uv'){ $t=Get-Date
      cmd /c "set PYTHONPATH=&& python -B $g\do-$Luot-$c\ops\don_rac.py may --repo ducthangho/tra-luat --remote https://github.com/ducthangho/tra-luat.git --guong $g.g71 --kho $w --goc-clone $($r[1]) --sao-luu F:\tl-don-rac\sao-luu --giu F:\tl-don-rac\giu.txt --bien-nhan $o\t6-$($r[0])-$c.json > $o\t6-$($r[0])-$c.log 2>&1"
      Bao "T6 $($r[0]) $c rc=$LASTEXITCODE giay=$([int]((Get-Date)-$t).TotalSeconds) $((Get-Content -Encoding UTF8 "$o\t6-$($r[0])-$c.log" | select -Last 1))" }
      Bao "T6 $($r[0]) so: $((python -B $g\w67s.py $o\t6-$($r[0])-nen.json $o\t6-$($r[0])-uv.json 2>&1 | select -First 12) -join ' ; ')"
      if(Test-Path "$o\t6-$($r[0])-uv.json"){ ((Get-Content -Raw -Encoding UTF8 "$o\t6-$($r[0])-uv.json" | ConvertFrom-Json).muc) | % { Bao "  $($_.dich) $($_.trang_thai) $($_.ma) $($_.ghi_chu)" } } }
    $rig="$g\rig"; $csc="$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
    foreach($n in 'gh','git'){ & $csc /nologo /target:exe "/out:$rig\bin\$n.exe" "$rig\Shim.cs" 2>&1 | % { Bao "csc: $_" } }
    $env:RIG_GIT=(Get-Command git.exe).Source; $env:RIG_PY=(Get-Command python.exe).Source; $env:PYTHONPATH=$rig; $env:Path="$rig\bin;"+$env:Path
    Bao "rig git=$env:RIG_GIT py=$env:RIG_PY gh=$((Get-Command gh.exe).Source)"
    foreach($c in 'uv','nen'){ $t=Get-Date; $do="$g\do-$Luot-$c"
      cmd /c "python -B -u $g\w68.py $do $o\$c.json 7 $Che > $o\$c.log 2>&1"
      Bao "T5 $c rc=$LASTEXITCODE giay=$([int]((Get-Date)-$t).TotalSeconds) head=$(git -C $do rev-parse HEAD) ban=$((git -C $do status --porcelain | Measure-Object).Count) $(Select-String -Path "$o\$c.log" -Pattern '^(CA|DOT)' | % Line)" } }
  while($thu.State -eq 'Running'){ Start-Sleep 10; if((DocKhoa).StartsWith("$sid`t")){ GhiKhoa } else { Ghi 'khoa khong con la cua phien' } }
  Ghi "windows $([IO.File]::ReadAllText("$o\windows-rc.txt").Trim())"
  $gio=(Get-Date).ToUniversalTime()
  Add-Content C:\tl-win\do-luong.csv "$($gio.ToString($f)),$sid,wp2167,$Head,m3-cap-$Luot,,,,$([int]($gio-$t0).TotalSeconds),wt71.ps1,,,may=DESKTOP-T9R33P2"
} finally {
  if((DocKhoa).StartsWith("$sid`t")){ [IO.File]::WriteAllBytes($k,[byte[]]@()); Ghi 'da nha khoa' }
  Ghi 'KET THUC'
}
