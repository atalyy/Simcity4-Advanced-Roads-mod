[CmdletBinding()]
param([string]$NamAve2Textures)
. (Join-Path $PSScriptRoot 'tools/environment.ps1')
$game = Find-SC4Steam
if ($game.Version -ne '1.1.641.0') { throw "Unsupported EXE version $($game.Version)." }
$arguments = @(
    (Join-Path $PSScriptRoot 'tools/build_mod.py'),
    '--game-textures', (Join-Path $game.Root 'SimCity_5.dat')
)
if ($NamAve2Textures) {
    $arguments += @('--nam-ave2-textures', (Resolve-Path -LiteralPath $NamAve2Textures).Path)
}
Invoke-BuildPython -Arguments $arguments
