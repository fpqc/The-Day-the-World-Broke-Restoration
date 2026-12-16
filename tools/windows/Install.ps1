# Run from an extracted Windows preview, with your own original TDTWB directory.
[CmdletBinding()]
param([Parameter(Mandatory=$true,Position=0)][string]$Source)
$ErrorActionPreference = 'Stop'
$src = (Get-Item -LiteralPath $Source).FullName
$game = Join-Path $PSScriptRoot 'game'
$patch = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'mn15.json') | ConvertFrom-Json
$hashes = [ordered]@{
    'TDTWB.EXE'  = 'c5d694b8f1f187db256235623d522fecdf37ba669de519c3585f96f4afea7f91'
    'TDTWB1.MPL' = 'f68ac3bd4662f5ef98f014224e95523d06a1077a578be38b4a6d9812b106b2bd'
    'TDTWB2.MPX' = $patch.sha256[1]
}
$cursors = [ordered]@{
    'RESOURCE/CURSORS.C95' = '78a228958cd9551d138d18cc1ea7d9df684d1c5d568f733759d92ef4548af0a2'
    'RESOURCE/TDTWB.C95' = 'c2b00e3262ec538371919f6ca1b3bf28074c7d57b31dcb0f7333b78f02ec8f79'
}
function Install-Cursors([string]$Folder) {
    # A three-file preview can be upgraded without replacing its repaired segment.
    foreach ($name in $cursors.Keys) {
        $dest = Join-Path $Folder $name
        $inputPath = if (Test-Path -LiteralPath $dest) { $dest } else { Join-Path $src $name }
        if (!(Test-Path -LiteralPath $inputPath -PathType Leaf) -or
            (Get-FileHash -Algorithm SHA256 -LiteralPath $inputPath).Hash -ne $cursors[$name]) {
            throw "Missing or unexpected $name. Supply the original TDTWB folder including RESOURCE."
        }
    }
    [IO.Directory]::CreateDirectory((Join-Path $Folder 'RESOURCE')) | Out-Null
    foreach ($name in $cursors.Keys) {
        $dest = Join-Path $Folder $name
        if (!(Test-Path -LiteralPath $dest)) {
            [IO.File]::Copy((Join-Path $src $name), $dest)
        }
    }
}
function Test-GameCopy([string]$Folder) {
    foreach ($name in $hashes.Keys) {
        if ((Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $Folder $name)).Hash -ne $hashes[$name]) {
            throw "Unexpected $name. Check that you have the matching English Windows edition."
        }
    }
}
if (Test-Path -LiteralPath $game) {
    Test-GameCopy $game
    Install-Cursors $game
} else {
    $stage = Join-Path $PSScriptRoot ('install-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $stage | Out-Null
    Install-Cursors $stage
    foreach ($name in $hashes.Keys) {
        [IO.File]::Copy((Join-Path $src $name), (Join-Path $stage $name))
    }
    $segment = Join-Path $stage 'TDTWB2.MPX'
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $segment).Hash
    if ($hash -eq $patch.sha256[0]) {
        $file = [IO.File]::Open($segment, 'Open', 'ReadWrite', 'None')
        try {
            $file.Position = $patch.offset
            if ($file.ReadByte() -ne $patch.original) { throw 'Unexpected MN15 byte' }
            $file.Position = $patch.offset
            $file.WriteByte([byte]$patch.fixed)
        } finally { $file.Dispose() }
    } elseif ($hash -ne $patch.sha256[1]) {
        throw "Unknown MPX. Your source is unchanged. Incomplete copy is in $stage"
    }
    Test-GameCopy $stage
    [IO.Directory]::Move($stage, $game)
}
[IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot 'saves')) | Out-Null
Write-Host 'Game files verified. Double-click Play.cmd to start.'
