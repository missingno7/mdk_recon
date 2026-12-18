$dir=(Resolve-Path build/fx1).Path
$env:JAVA_TOOL_OPTIONS="-Duser.home=$dir -Djava.io.tmpdir=$dir"
$env:APPDATA=$env:LOCALAPPDATA=$env:TEMP=$env:TMP=$dir
python -B -c "import sys; sys.path.insert(0,'tools'); import pe; from pathlib import Path; Path('build/fx1/MDK95.EXE').write_bytes(pe.load('mdk95').data)"
if($LASTEXITCODE){throw 'oracle failed'}
& C:\tools\ghidra_12.1_PUBLIC\support\analyzeHeadless.bat $dir SW -import "$dir\MDK95.EXE" -overwrite -max-cpu 4 -scriptPath (Resolve-Path tools/ghidra).Path -postScript ExportMdk.java "$dir\sw.csv" *> "$dir\sw.log"
if($LASTEXITCODE -or !(Test-Path "$dir\sw.csv")){throw 'see sw.log'}

