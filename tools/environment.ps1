$ErrorActionPreference = 'Stop'

function Find-SC4Steam {
    $steamRoots = @(
        (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath
        (Get-ItemProperty 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam' -ErrorAction SilentlyContinue).InstallPath
    ) | Where-Object { $_ } | Select-Object -Unique
    foreach ($steam in $steamRoots) {
        $libraries = @($steam)
        $vdf = Join-Path $steam 'steamapps/libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf) {
            $raw = Get-Content -LiteralPath $vdf -Raw
            foreach ($entry in [regex]::Matches($raw, '(?im)^\s*"path"\s*"([^"]+)"')) {
                $libraries += $entry.Groups[1].Value.Replace('\\', '\')
            }
        }
        foreach ($library in ($libraries | Select-Object -Unique)) {
            $apps = Join-Path $library 'steamapps'
            $manifest = Join-Path $apps 'appmanifest_24780.acf'
            if (-not (Test-Path -LiteralPath $manifest)) { continue }
            $raw = Get-Content -LiteralPath $manifest -Raw
            $match = [regex]::Match($raw, '(?im)^\s*"installdir"\s*"([^"]+)"')
            if (-not $match.Success) { continue }
            $game = Join-Path (Join-Path $apps 'common') $match.Groups[1].Value
            $exe = Join-Path $game 'Apps/SimCity 4.exe'
            if (Test-Path -LiteralPath $exe -PathType Leaf) {
                return [pscustomobject]@{
                    Root = (Get-Item -LiteralPath $game).FullName
                    Executable = (Get-Item -LiteralPath $exe).FullName
                    Version = (Get-Item -LiteralPath $exe).VersionInfo.FileVersion
                    Steam = Join-Path $steam 'steam.exe'
                }
            }
        }
    }
    throw 'Steam AppID 24780 could not be located.'
}

function Resolve-SC4UserDir {
    param([string]$UserDir)
    if ($UserDir) { return [IO.Path]::GetFullPath($UserDir) }
    $docs = [Environment]::GetFolderPath('MyDocuments')
    if (-not $docs) { throw 'Windows did not return a Documents known folder.' }
    return Join-Path $docs 'SimCity 4'
}

function Assert-SC4Closed {
    if (Get-Process -Name 'SimCity 4' -ErrorAction SilentlyContinue) {
        throw 'Close SimCity 4 before changing active plugins.'
    }
}

function Invoke-BuildPython {
    param([string[]]$Arguments, [switch]$BelowNormal)
    $shellProcess = Get-Process -Id $PID
    $previousPriority = $shellProcess.PriorityClass
    if ($BelowNormal -and $previousPriority -eq 'Normal') {
        $shellProcess.PriorityClass = 'BelowNormal'
    }
    try {
        if (Get-Command py -ErrorAction SilentlyContinue) {
            & py -3.12 @Arguments
        } elseif (Get-Command python -ErrorAction SilentlyContinue) {
            & python @Arguments
        } else {
            throw 'Python 3.12 is required. Install the Python launcher or put python on PATH.'
        }
        if ($LASTEXITCODE -ne 0) { throw "Python exited with code $LASTEXITCODE." }
    } finally {
        if ($BelowNormal -and $previousPriority -eq 'Normal') {
            $shellProcess.PriorityClass = $previousPriority
        }
    }
}
