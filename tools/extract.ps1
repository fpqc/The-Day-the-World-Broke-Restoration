$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot/.."
$src = 'The Day The World Broke'
$z = 'C:/Program Files/7-Zip/7z.exe'
$disk = (Get-Item "$src/PCem/hard drive/*.img").FullName
$iso = "$src/Game/TDTWB.iso"
New-Item -ItemType Directory -Force work | Out-Null
if (!(Test-Path work/reference)) {
    Copy-Item -LiteralPath $src -Destination work/reference -Recurse
}
Get-ChildItem $src -Recurse -File | Select-Object FullName,Length | Export-Csv work/installation.csv
Get-FileHash $disk,$iso | Export-Csv work/images.csv
& $z l $disk > work/disk.txt
& $z l $iso > work/cd.txt
& $z x $disk TDTWB -owork -y
if ($LASTEXITCODE) {throw 'Disk extraction failed'}
# This Toast CD has two records with the same name. Preserve both.
if (!(Test-Path work/cd)) {
    & $z x $iso TDTWB2.MPX HINTS.WRI -owork/cd -aou
    if ($LASTEXITCODE) {throw 'CD extraction failed'}
}
$segment = Get-ChildItem work/cd/*.MPX | Where-Object Length -eq 663745644
if (!$segment) {throw 'Missing Windows segment'}
Copy-Item -LiteralPath $segment.FullName -Destination work/TDTWB/TDTWB2.MPX
Get-ChildItem work/TDTWB -Recurse -File | Get-FileHash | Export-Csv work/assets.csv
