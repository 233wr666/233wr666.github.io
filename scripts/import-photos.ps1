<#
.SYNOPSIS
  一键批量导入摄影原图到网站照片墙：自动压缩高清图与缩略图、自动提取相机 EXIF 并输出 photos.config.js 条目片段。
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\scripts\import-photos.ps1 -SourceDir "D:\Photos\Export" -Category "随拍"
#>
param(
  [Parameter(Mandatory = $true)][string]$SourceDir,
  [string]$Category = "随拍",
  [int]$HdMaxSide = 1920,
  [int]$ThumbMaxSide = 900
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
function Save-Resized($img, [string]$dst, [int]$maxSide, [long]$quality) {
  $scale = [Math]::Min(1.0, [double]$maxSide / [double][Math]::Max($img.Width, $img.Height))
  $nw = [int][Math]::Round($img.Width * $scale)
  $nh = [int][Math]::Round($img.Height * $scale)
  $bmp = [System.Drawing.Bitmap]::new($nw, $nh)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
  $g.DrawImage($img, 0, 0, $nw, $nh)
  $g.Dispose()
  $codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
  $ep = [System.Drawing.Imaging.EncoderParameters]::new(1)
  $ep.Param[0] = [System.Drawing.Imaging.EncoderParameter]::new([System.Drawing.Imaging.Encoder]::Quality, $quality)
  $bmp.Save($dst, $codec, $ep)
  $bmp.Dispose()
  return @{ w = $nw; h = $nh }
}

$files = Get-ChildItem -Path $SourceDir -File | Where-Object { $_.Extension -match '^\.(jpe?g|png)$' }
$entries = @()

foreach ($f in $files) {
  $slug = ($f.BaseName -replace '[^A-Za-z0-9_-]', '-').ToLower().Trim('-')
  if (-not $slug) { $slug = 'photo-' + [Guid]::NewGuid().ToString('N').Substring(0, 6) }
  $img = [System.Drawing.Bitmap]::new($f.FullName)
  $orient = Get-ExifUShort $img 0x0112
  if ($orient -eq 3) { $img.RotateFlip([System.Drawing.RotateFlipType]::Rotate180FlipNone) }
  elseif ($orient -eq 6) { $img.RotateFlip([System.Drawing.RotateFlipType]::Rotate90FlipNone) }
  elseif ($orient -eq 8) { $img.RotateFlip([System.Drawing.RotateFlipType]::Rotate270FlipNone) }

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

  $hd = Save-Resized $img (Join-Path $outDir "$slug.jpg") $HdMaxSide 88
  $null = Save-Resized $img (Join-Path $outDir "thumb-$slug.jpg") $ThumbMaxSide 84
  $isLandscape = ($hd.w -ge $hd.h)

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
    src = "assets/photos/$slug.jpg"
    thumb = "assets/photos/thumb-$slug.jpg"
    w = $hd.w
    h = $hd.h
    asBackground = $isLandscape
    bgPos = '50% 50%'
    exif = $exifObj
  }
  $img.Dispose()
  Write-Host "Imported: $slug ($($hd.w)x$($hd.h))"
}

Write-Host "`n--- 将以下条目追加到 photos.config.js 的 window.SITE_PHOTOS 数组中 ---"
$entries | ConvertTo-Json -Depth 4
