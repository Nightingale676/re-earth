param([string]$EngineRoot = "$env:USERPROFILE\Epic Games\UE_5.9", [switch]$Editor, [switch]$FreshStart, [switch]$PrepareOnly)
$ErrorActionPreference = 'Stop'
$editorExe = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
if (-not (Test-Path -LiteralPath $editorExe)) { throw "Unreal editor not found. Pass -EngineRoot 'C:\path\to\UE_5.9'." }
$project = Join-Path $PSScriptRoot 'REEarth.uproject'
if ($FreshStart) {
    if ($Editor) { throw 'FreshStart is for playing the game. Close the editor and launch Start Fresh REEarth.cmd.' }
    $runningGame = Get-Process -Name 'UnrealEditor' -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like 'REEarth (*' }
    if ($runningGame) { throw 'Close the RE:Earth game window first. It could otherwise write its old progress back when exiting. Then run Start Fresh REEarth.cmd again.' }
    $saveFile = Join-Path $PSScriptRoot 'Saved\SaveGames\REEarth_Phase1.sav'
    if (Test-Path -LiteralPath $saveFile) {
        $backupName = 'REEarth_Phase1.' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.' + [guid]::NewGuid().ToString('N').Substring(0,8) + '.sav.backup'
        $backupPath = Join-Path (Split-Path -Parent $saveFile) $backupName
        Move-Item -LiteralPath $saveFile -Destination $backupPath
        Write-Host "Previous progress backed up to: $backupPath"
    }
    if (Test-Path -LiteralPath $saveFile) { throw 'The checkpoint is still present; fresh launch stopped to protect progress.' }
    Write-Host 'Starting a fresh valley: flood, power and habitat are all unresolved.'
}
if ($PrepareOnly) { if (-not $FreshStart) { throw 'PrepareOnly requires FreshStart.' }; return }
if ($Editor) { & $editorExe $project -dx11 -corelimit=4 } else { & $editorExe $project /Game/REEarth/Maps/NewDawnValley -game -dx11 -windowed -ResX=1280 -ResY=720 -NoSplash -corelimit=4 }

