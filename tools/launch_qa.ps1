[CmdletBinding()]
param(
    [string]$UserDir = (Join-Path $env:LOCALAPPDATA 'SC4-Advanced-Roads/qa'),
    [switch]$NamAve2,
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
$regions = Join-Path $qa 'Regions'
$region = Join-Path $regions 'Advanced Roads QA'
New-Item -ItemType Directory -Path $region -Force | Out-Null
$config = Join-Path $region 'config.bmp'
if (-not (Test-Path -LiteralPath $config)) {
    Add-Type -AssemblyName System.Drawing
    $img = New-Object System.Drawing.Bitmap(2, 2, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
    try {
        $img.SetPixel(0, 0, [System.Drawing.Color]::Red)
        $img.SetPixel(0, 1, [System.Drawing.Color]::Red)
        $img.SetPixel(1, 0, [System.Drawing.Color]::Red)
        $img.SetPixel(1, 1, [System.Drawing.Color]::Red)
        $img.Save($config, [System.Drawing.Imaging.ImageFormat]::Bmp)
    } finally { $img.Dispose() }
}
$ini = Join-Path $region 'region.ini'
if (-not (Test-Path -LiteralPath $ini)) {
    [IO.File]::WriteAllLines($ini, @('[Regional Settings]', 'Name = Advanced Roads QA', 'Terrain type = 0', 'Water Min = 60', 'Water Max = 100'))
}
# Two trailing backslashes preserve one inside the Windows quoted argument.
$arg = '-applaunch 24780 -w -r1280x800x32 -intro:off -CPUCount:1 -UserDir:"' + $qa.TrimEnd('\') + '\\"'
Start-Process -FilePath $game.Steam -ArgumentList $arg
Write-Output "Steam launch requested with isolated user directory $qa"
