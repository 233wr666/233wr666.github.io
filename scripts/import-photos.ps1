<#
.SYNOPSIS
  一键批量导入摄影原图到「我的摄影作品集」：
  默认采用画质/性能平衡方案（2.5K 视觉无损渐进式主图 + 960px 画廊缩略图，完整保留原片 EXIF 字节与 ICC 色彩配置），
  并自动输出可直接追加到 photos.config.js 的配置片段。
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\scripts\import-photos.ps1 -SourceDir "D:\相片\未命名导出" -Category "随拍"
#>
param(
  [Parameter(Mandatory = $true)][string]$SourceDir,
  [string]$Category = "随拍"
)

$siteRoot = Split-Path -Parent $PSScriptRoot
$outDir = Join-Path $siteRoot "assets\photos"
$optimizer = Join-Path $PSScriptRoot "optimize-photos.py"
$tmpReport = Join-Path $env:TEMP ("photo_opt_report_" + [Guid]::NewGuid().ToString("N") + ".json")

New-Item -ItemType Directory -Force -Path $outDir | Out-Null

uv run --with pillow python $optimizer --src-dir $SourceDir --out-dir $outDir --report-json $tmpReport
if ($LASTEXITCODE -ne 0) {
  throw "optimize-photos.py failed with exit code $LASTEXITCODE"
}

$report = Get-Content -LiteralPath $tmpReport -Raw -Encoding UTF8 | ConvertFrom-Json
Remove-Item -LiteralPath $tmpReport -Force -ErrorAction SilentlyContinue

$entries = @()
foreach ($item in $report) {
  $baseName = [System.IO.Path]::GetFileNameWithoutExtension($item.name)
  $slug = ($baseName -replace '[^A-Za-z0-9_-]', '-').ToLower().Trim('-')
  if (-not $slug) { $slug = 'photo-' + [Guid]::NewGuid().ToString('N').Substring(0, 6) }
  $entries += [ordered]@{
    id = $slug
    title = $baseName
    subtitle = ''
    category = $Category
    src = "assets/photos/$($item.name)"
    thumb = "assets/photos/thumbs/$($item.name)"
    w = $item.masterW
    h = $item.masterH
    asBackground = $true
    bgPos = '50% 50%'
    exif = $item.exifAfter
  }
}

Write-Host "`n--- 将以下条目追加到 photos.config.js 的 window.SITE_PHOTOS 数组中 ---"
$entries | ConvertTo-Json -Depth 4
