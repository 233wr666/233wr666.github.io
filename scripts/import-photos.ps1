<#
.SYNOPSIS
  一键批量导入摄影原图到「我的摄影作品集」：默认原图无损直拷（绝不压缩重编码），自动读取相机真实 EXIF 并生成 photos.config.js 条目片段。
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\scripts\import-photos.ps1 -SourceDir "D:\Photos\Originals" -Category "随拍"
#>
param(
  [Parameter(Mandatory = $true)][string]$SourceDir,
  [string]$Category = "随拍"
)

Add-Type -AssemblyName System.Drawing
$siteRoot = Split-Path -Parent $PSScriptRoot
$outDir = Join-Path $siteRoot "assets\photos"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

function Get-ExifAscii($img, [int]$id) {
  try { return ([System.Text.Encoding]::ASCII.GetString($img.GetPropertyItem($id).Value)).Trim([char]0, ' ') } catch { return '' }
}
function Get-ExifRational($img, [int]$id) {
  try {
    $p = $img.GetPropertyItem($id)
    $num = [BitConverter]::ToUInt32($p.Value, 0)
    $den = [BitConverter]::ToUInt32($p.Value, 4)
    if ($den -eq 0) { return $null }
    return @{ num = $num; den = $den; val = [double]$num / [double]$den }
  } catch { return $null }
}
function Get-ExifUShort($img, [int]$id) {
  try { return [BitConverter]::ToUInt16($img.GetPropertyItem($id).Value, 0) } catch { return $null }
}

$files = Get-ChildItem -Path $SourceDir -File | Where-Object { $_.Extension -match '^\.(jpe?g|png|webp)$' }
$entries = @()

foreach ($f in $files) {
  $slug = ($f.BaseName -replace '[^A-Za-z0-9_-]', '-').ToLower().Trim('-')
  if (-not $slug) { $slug = 'photo-' + [Guid]::NewGuid().ToString('N').Substring(0, 6) }
  $ext = $f.Extension.ToLower()
  $dstName = "$slug$ext"
  $dstPath = Join-Path $outDir $dstName

  # 无损原文件直拷，零重编码、零分辨率缩水、保留原文件完整字节与 EXIF
  Copy-Item -LiteralPath $f.FullName -Destination $dstPath -Force

  $img = [System.Drawing.Image]::FromFile($f.FullName)
  $orient = Get-ExifUShort $img 0x0112
  $w = $img.Width
  $h = $img.Height
  if ($orient -in @(5, 6, 7, 8)) {
    $tmp = $w; $w = $h; $h = $tmp
  }

  $model = Get-ExifAscii $img 0x0110
  $lens = Get-ExifAscii $img 0xA434
  $dateRaw = Get-ExifAscii $img 0x9003
  $date = if ($dateRaw -match '^(\d{4}):(\d{2}):(\d{2})') { "$($Matches[1])-$($Matches[2])-$($Matches[3])" } else { '' }
  $iso = Get-ExifUShort $img 0x8827
  $focalR = Get-ExifRational $img 0x920A
  $fnumR = Get-ExifRational $img 0x829D
  $expR = Get-ExifRational $img 0x829A

  $focal = if ($focalR) { "$([Math]::Round($focalR.val))mm" } else { '' }
  $aperture = if ($fnumR) { "f/$([Math]::Round($fnumR.val, 1))" } else { '' }
  $shutter = if ($expR) {
    if ($expR.val -lt 1 -and $expR.num -gt 0) { "1/$([Math]::Round($expR.den / $expR.num))s" } else { "$([Math]::Round($expR.val, 1))s" }
  } else { '' }

  $exifObj = [ordered]@{}
  if ($model) { $exifObj.camera = $model }
  if ($lens) { $exifObj.lens = $lens }
  if ($focal) { $exifObj.focal = $focal }
  if ($aperture) { $exifObj.aperture = $aperture }
  if ($shutter) { $exifObj.shutter = $shutter }
  if ($iso) { $exifObj.iso = [string]$iso }
  if ($date) { $exifObj.date = $date }

  $entries += [ordered]@{
    id = $slug
    title = $f.BaseName
    subtitle = ''
    category = $Category
    src = "assets/photos/$dstName"
    w = $w
    h = $h
    asBackground = $true
    bgPos = '50% 50%'
    exif = $exifObj
  }
  $img.Dispose()
  Write-Host "Copied lossless: $dstName (${w}x${h}, $([Math]::Round($f.Length / 1KB, 1)) KB)"
}

Write-Host "`n--- 将以下条目追加到 photos.config.js 的 window.SITE_PHOTOS 数组中 ---"
$entries | ConvertTo-Json -Depth 4
