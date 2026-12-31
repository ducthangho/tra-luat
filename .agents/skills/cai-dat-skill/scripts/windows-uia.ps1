param(
 [Parameter(Mandatory)][ValidateSet('ChatGPT','Claude','Codex','Antigravity')][string]$Site,
 [ValidateSet('List','Inspect','Select','Upload')][string]$Action='List',
 [long]$WindowId=0, [ValidateSet('Button','TabItem','MenuItem','Hyperlink')][string]$Role='Button',
 [string]$Label, [string]$ZipPath, [string]$FolderPath, [string]$Sha256
)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$ae=[Windows.Automation.AutomationElement]
$scope=[Windows.Automation.TreeScope]::Descendants
function Plain([string]$s) {
 (($s.Normalize([Text.NormalizationForm]::FormD) -replace '\p{Mn}','') -replace '[\u0110\u0111]','d').Trim()
}
function ConfirmPage($w) {
 if((Get-Process -Id $w.Current.ProcessId).ProcessName -ne 'chrome'){return $false}
 $edit=$w.FindFirst($scope,[Windows.Automation.PropertyCondition]::new($ae::ClassNameProperty,'OmniboxViewViews'))
 if(!$edit){return $false}
 $address=$edit.GetCurrentPropertyValue([Windows.Automation.ValuePattern]::ValueProperty)
 $pattern=@{
  ChatGPT='chatgpt\.com/(plugins|skills)'
  Claude='claude\.ai/(plugins|customize/skills|settings/skills)'
  Codex='chatgpt\.com/codex/settings'
  Antigravity='antigravity\.google(\.com)?'
 }[$Site]
 return ($address -match ('^(https://)?'+$pattern+'([/?#]|$)'))
}
function Get-TreeDigest([IO.DirectoryInfo]$Dir) {
 if($Dir.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Linked folder'}
 if($Dir.Name -notmatch '^[a-z0-9]+(-[a-z0-9]+)*$' -or $Dir.Name.Length -gt 64){throw 'Invalid skill folder name'}
 $relMap=[System.Collections.Generic.SortedDictionary[string,string]]::new([System.StringComparer]::Ordinal)
 $totalBytes=0L
 $count=0
 function Walk([IO.DirectoryInfo]$Cur,[string]$Prefix) {
  foreach($item in ($Cur.GetFileSystemInfos() | Sort-Object Name)) {
   if($item.Name -in @('__pycache__','.DS_Store') -or $item.Name.EndsWith('.pyc')){continue}
   if($item.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Linked entry inside folder'}
   $rel=if($Prefix){"$Prefix/$($item.Name)"}else{$item.Name}
   if($item -is [IO.DirectoryInfo]) {
    if($item.Name -ieq '.git'){throw 'Git metadata not allowed'}
    Walk $item $rel
   } else {
    if($rel -imatch '\.(zip|7z|tar|gz|rar|enc)$'){throw 'Archive not allowed in skill folder'}
    $bytes=[IO.File]::ReadAllBytes($item.FullName)
    $script:totalBytes += $bytes.Length
    $script:count += 1
    $sha=[Security.Cryptography.SHA256]::Create()
    try{$h=[BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
    $relMap[$rel]=$h
   }
  }
 }
 Walk $Dir ''
 if(!$relMap.ContainsKey('SKILL.md')){throw 'Missing SKILL.md'}
 if($count -gt 100 -or $totalBytes -gt 2097152){throw 'Exceeds Antigravity 100-file / 2 MiB limit'}
 $sb=[Text.StringBuilder]::new()
 [void]$sb.Append("skill:$($Dir.Name)`n")
 foreach($kv in $relMap.GetEnumerator()){[void]$sb.Append("$($kv.Key):$($kv.Value)`n")}
 $shaTop=[Security.Cryptography.SHA256]::Create()
 try{return [BitConverter]::ToString($shaTop.ComputeHash([Text.Encoding]::UTF8.GetBytes($sb.ToString()))).Replace('-','')}finally{$shaTop.Dispose()}
}
if($Action -eq 'List'){
 $wins=$ae::RootElement.FindAll([Windows.Automation.TreeScope]::Children,[Windows.Automation.PropertyCondition]::new($ae::ClassNameProperty,'Chrome_WidgetWin_1'))
 foreach($w in $wins){if(ConfirmPage $w){ "$Site window=$($w.Current.NativeWindowHandle)" }}
 return
}
if(!$WindowId){throw 'WindowId required'}
$win=$ae::FromHandle([intptr]$WindowId)
if(!(ConfirmPage $win)){throw 'Wrong page'}
if($Site -eq 'Codex' -and $Action -ne 'Inspect'){throw 'No upload to environment settings'}
$doc=$win.FindFirst($scope,[Windows.Automation.PropertyCondition]::new($ae::ControlTypeProperty,[Windows.Automation.ControlType]::Document))
if($Action -ne 'Upload' -and !$doc){throw 'Page not ready'}
if($Action -eq 'Upload'){
 if($Sha256 -notmatch '^[a-fA-F0-9]{64}$'){throw 'Valid SHA-256 required'}
 $expected=$Sha256.ToUpperInvariant()
 $targetPath=$null
 $isFolder=$false
 if($FolderPath){
  if($ZipPath){throw 'Specify either -ZipPath or -FolderPath, not both'}
  if($FolderPath -notmatch '^[A-Za-z]:\\.+'){throw 'Local folder path required'}
  $dir=Get-Item -LiteralPath $FolderPath
  if(!$dir.PSIsContainer){throw 'Expected directory'}
  $digest=Get-TreeDigest $dir
  if($digest -ne $expected){throw 'Folder tree hash mismatch'}
  $targetPath=$dir.FullName
  $isFolder=$true
 } else {
  if($ZipPath -notmatch '^[A-Za-z]:\\.*\.zip$'){throw 'Local ZIP and hash required'}
  $file=Get-Item -LiteralPath $ZipPath
  if($file.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Linked file'}
  $hash=[Security.Cryptography.SHA256]::Create()
  try{$digest=[BitConverter]::ToString($hash.ComputeHash([IO.File]::ReadAllBytes($file.FullName))).Replace('-','')}finally{$hash.Dispose()}
  if($digest -ne $expected){throw 'Hash mismatch'}
  $targetPath=$file.FullName
 }
 $dlgs=@($win.FindAll($scope,[Windows.Automation.PropertyCondition]::new($ae::ClassNameProperty,'#32770')))
 $allowedDlg=if($isFolder){@('Select Folder','Upload','Open','Chon thu muc','Tai len','Mo')}else{@('Open','Mo')}
 if($dlgs.Count -ne 1 -or (Plain $dlgs[0].Current.Name) -notin $allowedDlg){throw 'Expected one picker dialog'}
 $controls=$dlgs[0].FindAll($scope,[Windows.Automation.Condition]::TrueCondition)
 $field=@($controls|Where-Object {$_.Current.ClassName -eq 'Edit' -and $_.Current.AutomationId -in @('1148','1152')})
 $allowedBtn=if($isFolder){@('Upload','Select Folder','Open','Tai len','Chon thu muc','Mo')}else{@('Open','Mo')}
 $open=@($controls|Where-Object {$_.Current.ClassName -eq 'Button' -and $_.Current.AutomationId -eq '1' -and (Plain $_.Current.Name) -in $allowedBtn})
 if($field.Count -ne 1 -or $open.Count -ne 1){throw 'Ambiguous dialog'}
 if(!('SkillPicker.Native' -as [type])){
 Add-Type -Namespace SkillPicker -Name Native -MemberDefinition @'
[System.Runtime.InteropServices.DllImport("user32.dll",CharSet=System.Runtime.InteropServices.CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h,uint m,IntPtr w,string s);
[System.Runtime.InteropServices.DllImport("user32.dll",CharSet=System.Runtime.InteropServices.CharSet.Unicode,EntryPoint="SendMessageW")] public static extern IntPtr ReadField(IntPtr h,uint m,IntPtr w,System.Text.StringBuilder s);
[System.Runtime.InteropServices.DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h,uint m,IntPtr w,IntPtr l);
'@
 }
 $handle=[intptr]$field[0].Current.NativeWindowHandle
 if(!$handle -or !$open[0].Current.NativeWindowHandle){throw 'Missing handle'}
 $ok=[SkillPicker.Native]::SendMessage($handle,12,[intptr]::Zero,$targetPath)
 $buf=[Text.StringBuilder]::new(4096)
 [void][SkillPicker.Native]::ReadField($handle,13,[intptr]4096,$buf)
 if($ok.ToInt64() -ne 1 -or $buf.ToString() -ne $targetPath -or !(ConfirmPage $win)){throw 'Selection mismatch'}
 if(![SkillPicker.Native]::PostMessage([intptr]$open[0].Current.NativeWindowHandle,245,[intptr]::Zero,[intptr]::Zero)){throw 'Selection failed'}
 'Selection submitted. Check the page for completion.'
 return
}
$items=$doc.FindAll($scope,[Windows.Automation.Condition]::TrueCondition)
$labels='^(Customizations?|Skills?( & Rules)?|Plugins?|Add|Add [Ss]kill|Add plugin|Upload( folder| a skill| skill| plugin| from your computer)?|Create skill|Create a skill|Done|Install|Save|Next|Confirm|Your skills|Yours|Personal|Installed|Created by me|Tuy chinh|Them|Them ky nang|Ky nang|Tai len( thu muc| tu may tinh)?|Xong|Cai dat|Luu|Do toi tao|Da cai dat|Keo va tha tep .{0,130}|[+])$'
if($Action -eq 'Inspect'){
 "Nodes=$($items.Count)"
 foreach($i in $items){
  $n=Plain $i.Current.Name
  if($n -match $labels -or $n -match '^(Log in|Sign in|Dang nhap|Needs review|Blocked|Da tai ky nang len|dieu.khien.may.tinh|cai.dat.skill|Environments|Remote|Upload failed|Upload successful)'){
   "$($i.Current.ControlType.ProgrammaticName) $($n.Substring(0,[math]::Min(120,$n.Length)))"
  }
 }
 return
}
if((Plain $Label) -notmatch $labels){throw 'Unsupported control'}
$hits=@($items | Where-Object {$_.Current.ControlType.ProgrammaticName -eq "ControlType.$Role" -and (Plain $_.Current.Name) -eq (Plain $Label) -and $_.Current.IsEnabled})
if($hits.Count -ne 1 -or !(ConfirmPage $win)){throw 'Ambiguous control or page changed'}
$el=$hits[0]
$pat=$null
if($el.TryGetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern,[ref]$pat)){$pat.Select()}
elseif($el.TryGetCurrentPattern([Windows.Automation.InvokePattern]::Pattern,[ref]$pat)){$pat.Invoke()}
elseif($el.TryGetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern,[ref]$pat)){$pat.Expand()}
else{throw 'Unsupported control pattern'}
