# Apply this transfer to the PC's tern.db on branch $B forked at d9cb2f26165d (the snapshot the changes were made on).
param([string]$B = "cmp-py-0325", [string]$From = "dot-orient-0325")
$ErrorActionPreference = "Stop"
$ti = "C:\YuChan\tern\bin\ti.exe"; $db = "C:\YuChan\tern\tern.db"; $here = $PSScriptRoot
& $ti --db $db branch $B --from $From
$ops = Get-Content "$here\ops.json" -Raw | ConvertFrom-Json
foreach ($o in $ops) {
  if ($o.after) { & $ti --db $db -b $B put $o.ref --after $o.after --file "$here\$($o.file)" }
  else { & $ti --db $db -b $B put $o.ref --file "$here\$($o.file)" }
  if ($LASTEXITCODE -ne 0) { throw "put $($o.ref) failed" }
}
Get-ChildItem "$here\files" -Recurse -File | ForEach-Object {
  $rel = $_.FullName.Substring("$here\files\".Length).Replace("\", "/")
  & $ti --db $db -b $B write $rel --file $_.FullName | Out-Null
  if ($LASTEXITCODE -ne 0) { throw "write $rel failed" }
}
& $ti --db $db -b $B status | Select-Object -First 3
