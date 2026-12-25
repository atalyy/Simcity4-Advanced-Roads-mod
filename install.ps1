[CmdletBinding()]
param(
    [string]$UserDir,
    [switch]$AllowNamTextureOverrides,
    [switch]$ScanOnly
)
. (Join-Path $PSScriptRoot 'tools/environment.ps1')
$game = Find-SC4Steam
if ($game.Version -ne '1.1.641.0') { throw "Unsupported EXE version $($game.Version)." }
if (-not $ScanOnly) { Assert-SC4Closed }
$plugins = Join-Path (Resolve-SC4UserDir -UserDir $UserDir) 'Plugins'
$arguments = @(
    (Join-Path $PSScriptRoot 'tools/install_mod.py'),
    '--package', (Join-Path $PSScriptRoot 'dist/SC4-Advanced-Roads-v0.1.dat'),
    '--plugins', $plugins, '--game-plugins', (Join-Path $game.Root 'Plugins')
)
if ($AllowNamTextureOverrides) { $arguments += '--allow-nam-texture-overrides' }
if ($ScanOnly) { $arguments += '--scan-only' }
Invoke-BuildPython -Arguments $arguments
