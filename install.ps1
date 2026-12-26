[CmdletBinding()]
param(
    [string]$UserDir,
    [switch]$NamAve2,
    [switch]$GradeSeparation,
    [switch]$AllowNamTextureOverrides,
    [switch]$ScanOnly
)
. (Join-Path $PSScriptRoot 'tools/environment.ps1')
$game = Find-SC4Steam
if ($game.Version -ne '1.1.641.0') { throw "Unsupported EXE version $($game.Version)." }
if ($NamAve2 -and $GradeSeparation) { throw 'Select one add-on per install.' }
if (-not $ScanOnly) { Assert-SC4Closed }
$plugins = Join-Path (Resolve-SC4UserDir -UserDir $UserDir) 'Plugins'
$package = if ($GradeSeparation) { 'SC4-Advanced-Roads-Grade-Separation-v0.2.dat' }
elseif ($NamAve2) { 'SC4-Advanced-Roads-AVE2-v0.1.dat' }
else { 'SC4-Advanced-Roads-v0.1.dat' }
$arguments = @(
    (Join-Path $PSScriptRoot 'tools/install_mod.py'),
    '--package', (Join-Path $PSScriptRoot "dist/$package"),
    '--plugins', $plugins, '--game-plugins', (Join-Path $game.Root 'Plugins')
)
if ($AllowNamTextureOverrides) { $arguments += '--allow-nam-texture-overrides' }
if ($ScanOnly) { $arguments += '--scan-only' }
Invoke-BuildPython -BelowNormal:$GradeSeparation -Arguments $arguments
