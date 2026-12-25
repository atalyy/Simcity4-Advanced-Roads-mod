[CmdletBinding()]
param()
. (Join-Path $PSScriptRoot 'tools/environment.ps1')
$game = Find-SC4Steam
if ($game.Version -ne '1.1.641.0') { throw "Unsupported EXE version $($game.Version)." }
Invoke-BuildPython -Arguments @(
    (Join-Path $PSScriptRoot 'tools/build_mod.py'),
    '--game-textures', (Join-Path $game.Root 'SimCity_5.dat')
)
