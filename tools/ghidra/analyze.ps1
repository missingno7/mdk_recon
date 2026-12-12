param([switch]$ExportOnly)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot\..\..").Path
$dir = "$root\build\ghidra"
New-Item -ItemType Directory -Force $dir | Out-Null
$env:JAVA_TOOL_OPTIONS = "-Duser.home=$dir -Djava.io.tmpdir=$dir"
$env:APPDATA = $dir
$env:LOCALAPPDATA = $dir
$env:TEMP = $dir
$env:TMP = $dir
Push-Location $root
try {
    python -c "import sys; sys.path.insert(0,'tools'); import pe; from pathlib import Path; Path('build/ghidra/MDKD3D.EXE').write_bytes(pe.load('mdkd3d').data)"
    if ($LASTEXITCODE) { throw 'oracle failed' }
    $mode = if ($ExportOnly) { '-process','MDKD3D.EXE','-noanalysis' } else { '-import',"$dir\MDKD3D.EXE",'-overwrite' }
    $export = "$dir\export-$PID.tmp"
    $ErrorActionPreference = 'Continue'
    & C:\tools\ghidra_12.1_PUBLIC\support\analyzeHeadless.bat $dir MDK @mode -max-cpu 4 -scriptPath $PSScriptRoot -postScript ExportMdk.java $export *> "$dir\headless.log"
    $ErrorActionPreference = 'Stop'
    if ($LASTEXITCODE -or !(Test-Path $export)) { throw "See $dir\headless.log" }
    Move-Item -Force -LiteralPath $export -Destination "$dir\export.csv"
} finally { Pop-Location }

