[CmdletBinding(SupportsShouldProcess)]
param([string]$UserDir, [switch]$NamAve2)
. (Join-Path $PSScriptRoot 'tools/environment.ps1')
Assert-SC4Closed
$name = if ($NamAve2) { 'SC4-Advanced-Roads-AVE2-v0.1.dat' } else { 'SC4-Advanced-Roads-v0.1.dat' }
$target = Join-Path (Resolve-SC4UserDir -UserDir $UserDir) "Plugins/zzz_SC4-Advanced-Roads/$name"
if (-not (Test-Path -LiteralPath $target -PathType Leaf)) {
    Write-Output "Package not installed at $target"
    return
}
$reference = Join-Path $PSScriptRoot "dist/$name"
if (-not (Test-Path -LiteralPath $reference -PathType Leaf)) { throw 'Build the matching v0.1 package first.' }
if ((Get-FileHash -LiteralPath $target).Hash -ne (Get-FileHash -LiteralPath $reference).Hash) {
    throw "The installed file does not match the build. Verify its origin before removing it: $target"
}
Write-Warning 'Back up cities before switching network plugins. V0.1 replaces textures only. Removing NAM separately can disconnect NAM network tiles in saved cities. Keep NAM installed for cities that use it.'
if ($PSCmdlet.ShouldProcess($target, 'Remove SC4 Advanced Roads v0.1')) {
    Remove-Item -LiteralPath $target
}
