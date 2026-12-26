[CmdletBinding()]
param(
    [string]$NamAve2Textures,
    [switch]$GradeSeparation,
    [string]$NamPlugins
)
. (Join-Path $PSScriptRoot 'tools/environment.ps1')
$game = Find-SC4Steam
if ($game.Version -ne '1.1.641.0') { throw "Unsupported EXE version $($game.Version)." }
if ($GradeSeparation) {
    if (-not $NamPlugins) { $NamPlugins = Join-Path (Resolve-SC4UserDir) 'Plugins' }
    Invoke-BuildPython -BelowNormal -Arguments @(
        (Join-Path $PSScriptRoot 'tools/grade_separation.py'),
        '--nam-plugins', (Resolve-Path -LiteralPath $NamPlugins).Path,
        '--output', (Join-Path $PSScriptRoot 'dist')
    )
    return
}
$arguments = @(
    (Join-Path $PSScriptRoot 'tools/build_mod.py'),
    '--game-textures', (Join-Path $game.Root 'SimCity_5.dat')
)
if ($NamAve2Textures) {
    $arguments += @('--nam-ave2-textures', (Resolve-Path -LiteralPath $NamAve2Textures).Path)
}
Invoke-BuildPython -Arguments $arguments
