[CmdletBinding()]
param(
    [string]$UserDir = (Join-Path $env:LOCALAPPDATA 'SC4-Advanced-Roads/qa'),
    [switch]$NamAve2,
    [switch]$GradeSeparation,
    [switch]$PrepareOnly,
    [switch]$AllowNamTextureOverrides
)
$root = Split-Path -Parent $PSScriptRoot
. (Join-Path $PSScriptRoot 'environment.ps1')
Assert-SC4Closed
$game = Find-SC4Steam
if ($game.Version -ne '1.1.641.0') { throw "Unsupported EXE version $($game.Version)." }
$qa = [IO.Path]::GetFullPath($UserDir)
$active = [IO.Path]::GetFullPath((Resolve-SC4UserDir)).TrimEnd('\')
if ($qa.TrimEnd('\') -eq $active -or $qa.StartsWith("$active\", [StringComparison]::OrdinalIgnoreCase)) {
    throw 'QA requires a separate user directory outside the live profile.'
}
& (Join-Path $root 'install.ps1') -UserDir $qa -AllowNamTextureOverrides:$AllowNamTextureOverrides
if ($NamAve2) {
    & (Join-Path $root 'install.ps1') -UserDir $qa -NamAve2 -AllowNamTextureOverrides:$AllowNamTextureOverrides
}
if ($GradeSeparation) {
    & (Join-Path $root 'install.ps1') -UserDir $qa -GradeSeparation
}
$regions = Join-Path $qa 'Regions'
$regionName = if ($GradeSeparation) { 'Grade Separation QA' } else { 'Advanced Roads QA' }
$region = Join-Path $regions $regionName
New-Item -ItemType Directory -Path $region -Force | Out-Null
$config = Join-Path $region 'config.bmp'
if (-not (Test-Path -LiteralPath $config)) {
    Add-Type -AssemblyName System.Drawing
    $size = if ($GradeSeparation) { 4 } else { 2 }
    $color = if ($GradeSeparation) { [System.Drawing.Color]::Blue } else { [System.Drawing.Color]::Red }
    $img = New-Object System.Drawing.Bitmap($size, $size, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
    try {
        for ($x = 0; $x -lt $size; $x++) {
            for ($y = 0; $y -lt $size; $y++) { $img.SetPixel($x, $y, $color) }
        }
        $img.Save($config, [System.Drawing.Imaging.ImageFormat]::Bmp)
    } finally { $img.Dispose() }
}
$ini = Join-Path $region 'region.ini'
if (-not (Test-Path -LiteralPath $ini)) {
    [IO.File]::WriteAllLines($ini, @('[Regional Settings]', "Name = $regionName", 'Terrain type = 0', 'Water Min = 60', 'Water Max = 100'))
}
if ($PrepareOnly) {
    Write-Output "Prepared $regionName in $qa"
    return
}
# Two trailing backslashes preserve one inside the Windows quoted argument.
$arg = '-applaunch 24780 -w -r1280x800x32 -intro:off -CPUCount:1 -UserDir:"' + $qa.TrimEnd('\') + '\\"'
Start-Process -FilePath $game.Steam -ArgumentList $arg
Write-Output "Steam launch requested with isolated user directory $qa"
