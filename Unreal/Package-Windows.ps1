param([string]$EngineRoot = "$env:USERPROFILE\Epic Games\UE_5.9")
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$uat = Join-Path $EngineRoot 'Engine\Build\BatchFiles\RunUAT.bat'
if (-not (Test-Path -LiteralPath $uat)) { throw "RunUAT not found: $uat" }
$packageRoot = Join-Path $projectRoot 'Submission\PackageProject'
New-Item -ItemType Directory -Path $packageRoot -Force | Out-Null
foreach ($folder in @('Content','Config')) {
    $linkPath = Join-Path $packageRoot $folder
    $sourcePath = Join-Path $projectRoot "Unreal\$folder"
    if (-not (Test-Path -LiteralPath $linkPath)) { New-Item -ItemType Junction -Path $linkPath -Target $sourcePath | Out-Null }
}
$descriptor = Get-Content -LiteralPath (Join-Path $projectRoot 'Unreal\REEarth.uproject') -Raw | ConvertFrom-Json
$descriptor.PSObject.Properties.Remove('DisableEnginePluginsByDefault')
foreach ($plugin in $descriptor.Plugins) {
    if ($plugin.Name -in @('GeometryScripting','PythonScriptPlugin','EditorScriptingUtilities','AnimationWarping')) { $plugin.Enabled = $false }
}
$project = Join-Path $packageRoot 'REEarth.uproject'
$descriptor | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $project
$archive = Join-Path $projectRoot 'Submission\Windows'
& $uat BuildCookRun "-project=$project" -noP4 -installed -nocompile -nocompileuat -nocompileeditor -skipbuild -cook -stage -pak -compressed -archive "-archivedirectory=$archive" -platform=Win64 -clientconfig=Shipping -utf8output -unattended -nop4 -prereqs -nodebuginfo -map=/Game/REEarth/Maps/NewDawnValley -AdditionalCookerOptions=-corelimit=4
if ($LASTEXITCODE -ne 0) { throw "Unreal packaging failed with exit code $LASTEXITCODE. See Submission/packaging.log." }



