[CmdletBinding(SupportsShouldProcess)]
param([string]$UserDir, [switch]$NamAve2, [switch]$GradeSeparation)
. (Join-Path $PSScriptRoot 'tools/environment.ps1')
Assert-SC4Closed
if ($NamAve2 -and $GradeSeparation) { throw 'Select one add-on per uninstall.' }
$name = if ($GradeSeparation) { 'SC4-Advanced-Roads-Grade-Separation-v0.2.dat' }
elseif ($NamAve2) { 'SC4-Advanced-Roads-AVE2-v0.1.dat' }
else { 'SC4-Advanced-Roads-v0.1.dat' }
$target = Join-Path (Resolve-SC4UserDir -UserDir $UserDir) "Plugins/zzz_SC4-Advanced-Roads/$name"
if (-not (Test-Path -LiteralPath $target -PathType Leaf)) {
    Write-Output "Package not installed at $target"
    return
}
$reference = Join-Path $PSScriptRoot "dist/$name"
if (-not (Test-Path -LiteralPath $reference -PathType Leaf)) { throw 'Build the matching package first.' }
if ((Get-FileHash -LiteralPath $target).Hash -ne (Get-FileHash -LiteralPath $reference).Hash) {
    throw "The installed file does not match the build. Verify its origin before removing it: $target"
}
Write-Warning 'Back up cities before switching network plugins. Removing this texture add-on restores the underlying visuals. Keep NAM installed for cities that use its networks.'
if ($PSCmdlet.ShouldProcess($target, "Remove $name")) {
    Remove-Item -LiteralPath $target
}
