param([string]$EngineRoot = "$env:USERPROFILE\Epic Games\UE_5.9", [switch]$ValidateOnly)
$ErrorActionPreference = 'Stop'
$editorCmd = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$project = Join-Path $PSScriptRoot 'REEarth.uproject'
if (-not $ValidateOnly) {
    & $editorCmd $project -run=pythonscript "-script=$PSScriptRoot\Scripts\build_world.py" -unattended -nullrhi -nosound "-abslog=$PSScriptRoot\Validation\build.log"
    if ($LASTEXITCODE -ne 0) { throw 'World generation failed; see Validation/build.log' }
}
& $editorCmd $project -run=pythonscript "-script=$PSScriptRoot\Scripts\validate_assets.py" -unattended -nullrhi -nosound "-abslog=$PSScriptRoot\Validation\assets.log"
if ($LASTEXITCODE -ne 0) { throw 'Asset validation failed; see Validation/assets.log' }
