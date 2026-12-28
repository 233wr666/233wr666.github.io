#!/usr/bin/env python3
"""
摄影作品集画质/性能平衡优化脚本（视觉几乎无损 + 完整保留原片 EXIF & ICC 色彩配置）

标准规格（以后新增作品默认均按此标准执行）：
1. 主图（assets/photos/<id>.jpg）：
   - 常规画幅（长宽比 <= 2.0）：长边上限 2560px（1:1 方形上限 2400px），2K/Retina 视网膜清晰度
   - 超宽全景（长宽比 > 2.0，如 21:9 / 3:1）：短边保底 >= 1200px，长边上限 3600px，铺满不发糊
   - Lanczos 重采样 + 渐进式优化 JPEG（quality=88, subsampling=1 [4:2:2], optimize=True）
   - 若极高噪点夜景超过 1.8MB，柔和微调至 quality=85，保证肉眼难辨差异且加载流畅
   - 完整透传原片 EXIF 字节与 ICC 色彩配置（若原片带旋转方向则正置并归位 Orientation=1）
2. 画廊/首页预览缩略图（assets/photos/thumbs/<id>.jpg）：
   - 常规长边上限 960px（超宽全景短边保底 >= 420px，长边上限 1400px）
   - Lanczos + 渐进式优化 JPEG（quality=83, subsampling=2, optimize=True）+ 保留 ICC 色彩配置
"""

import argparse
import io
import json
import os
import sys
from pathlib import Path
from PIL import Image, ImageOps


def compute_target_size(w: int, h: int, is_thumb: bool = False) -> tuple[int, int]:
    long_edge = max(w, h)
    short_edge = min(w, h)
    ratio = long_edge / max(1, short_edge)

    if is_thumb:
        if ratio > 2.0:
            # Panorama thumb: keep short edge >= 420 while capping long edge <= 1400
            scale = min(1.0, max(420 / short_edge, 960 / long_edge))
            if long_edge * scale > 1400:
                scale = 1400 / long_edge
        else:
            scale = min(1.0, 960 / long_edge)
    else:
        if ratio > 2.0:
            # Ultra-wide panorama master: keep short edge >= 1200 (clear of 1080p cover) and long <= 3600
            scale = min(1.0, max(1200 / short_edge, 2560 / long_edge))
            if long_edge * scale > 3600:
                scale = 3600 / long_edge
        elif ratio <= 1.08:
            # Square (1:1): cap at 2400px (5.76 MP)
            scale = min(1.0, 2400 / long_edge)
        else:
            # Standard photo (3:2, 2:3, 16:9, 4:5): 2560px Retina 2.5K sweet spot
            scale = min(1.0, 2560 / long_edge)

    nw = max(1, round(w * scale))
    nh = max(1, round(h * scale))
    return nw, nh


def prepare_exif_bytes(img: Image.Image, was_transposed: bool) -> bytes | None:
    raw_exif = img.info.get("exif")
    if not raw_exif:
        return None
    if not was_transposed:
        # Preserve original APP1 EXIF bytes verbatim (0 metadata loss!)
        return raw_exif
    # Only rewrite Orientation=1 if pixels were physically rotated
    try:
        exif_obj = img.getexif()
        exif_obj[0x0112] = 1
        return exif_obj.tobytes()
    except Exception:
        return raw_exif


def encode_jpeg_bytes(
    pil_img: Image.Image,
    quality: int,
    subsampling: int,
    exif_bytes: bytes | None,
    icc_profile: bytes | None,
) -> bytes:
    buf = io.BytesIO()
    save_kwargs = {
        "format": "JPEG",
        "quality": quality,
        "subsampling": subsampling,
        "optimize": True,
        "progressive": True,
    }
    if exif_bytes:
        save_kwargs["exif"] = exif_bytes
    if icc_profile:
        save_kwargs["icc_profile"] = icc_profile
    pil_img.save(buf, **save_kwargs)
    return buf.getvalue()


def extract_exif_summary(img: Image.Image) -> dict:
    out = {}
    try:
        ex = img.getexif()
        ifd = ex.get_ifd(0x8769) if hasattr(ex, "get_ifd") else {}
        make = str(ex.get(0x010F, "") or "").strip()
        model = str(ex.get(0x0110, "") or "").strip()
        if model:
            if make.upper() == "SONY" and not model.lower().startswith("sony"):
                out["camera"] = f"Sony {model}"
            else:
                out["camera"] = model
        lens = str(ifd.get(0xA434, "") or "").strip()
        if lens:
            out["lens"] = lens.replace("F2.8-2.8", "F2.8")
        fl = ifd.get(0x920A)
        if fl:
            out["focal"] = f"{round(float(fl))}mm"
        fn = ifd.get(0x829D)
        if fn:
            v = round(float(fn), 1)
            out["aperture"] = f"f/{int(v) if v.is_integer() else v}"
        et = ifd.get(0x829A)
        if et:
            ev = float(et)
            if 0 < ev < 1:
                out["shutter"] = f"1/{round(1.0 / ev)}s"
            elif ev >= 1:
                out["shutter"] = f"{int(round(ev)) if abs(ev - round(ev)) < 0.05 else round(ev, 1)}s"
        iso = ifd.get(0x8827)
        if iso:
            if isinstance(iso, (list, tuple)):
                iso = iso[0]
            out["iso"] = str(int(iso))
        dt = str(ifd.get(0x9003, "") or ex.get(0x0132, "") or "").strip()
        if len(dt) >= 10 and dt[4] == ":" and dt[7] == ":":
            out["date"] = dt[:10].replace(":", "-")
    except Exception:
        pass
    return out


def optimize_one(src_path: Path, dst_master: Path, dst_thumb: Path, max_master_bytes: int = 1_850_000) -> dict:
    orig_size = src_path.stat().st_size
    with Image.open(src_path) as im:
        exif_summary = extract_exif_summary(im)
        icc = im.info.get("icc_profile")
        orient = im.getexif().get(0x0112, 1)
        was_transposed = orient in (2, 3, 4, 5, 6, 7, 8)
        raw_exif = prepare_exif_bytes(im, was_transposed)

        work = ImageOps.exif_transpose(im) if was_transposed else im
        if work.mode != "RGB":
            work = work.convert("RGB")

        ow, oh = work.size
        mw, mh = compute_target_size(ow, oh, is_thumb=False)
        master_img = work.resize((mw, mh), Image.Resampling.LANCZOS) if (mw, mh) != (ow, oh) else work

        # Visually lossless primary encode: quality=88, 4:2:2 chroma, progressive + optimized Huffman
        used_q = 88
        data = encode_jpeg_bytes(master_img, quality=used_q, subsampling=1, exif_bytes=raw_exif, icc_profile=icc)
        if len(data) > max_master_bytes:
            # Gentle step-down ONLY for extreme high-ISO noise images; stays perceptually indistinguishable
            used_q = 85
            data = encode_jpeg_bytes(master_img, quality=used_q, subsampling=1, exif_bytes=raw_exif, icc_profile=icc)
            if len(data) > 2_200_000:
                used_q = 83
                data = encode_jpeg_bytes(master_img, quality=used_q, subsampling=2, exif_bytes=raw_exif, icc_profile=icc)

        dst_master.parent.mkdir(parents=True, exist_ok=True)
        dst_master.write_bytes(data)

        # Fast gallery wall / home triptych thumbnail
        tw, th = compute_target_size(ow, oh, is_thumb=True)
        thumb_img = master_img.resize((tw, th), Image.Resampling.LANCZOS) if (tw, th) != (mw, mh) else master_img
        thumb_data = encode_jpeg_bytes(thumb_img, quality=83, subsampling=2, exif_bytes=None, icc_profile=icc)
        dst_thumb.parent.mkdir(parents=True, exist_ok=True)
        dst_thumb.write_bytes(thumb_data)

    # Re-verify EXIF survived inside written master JPEG
    with Image.open(dst_master) as verify_im:
        verified_exif = extract_exif_summary(verify_im)
        has_raw_exif = bool(verify_im.info.get("exif"))

    return {
        "name": src_path.name,
        "origSize": orig_size,
        "origW": ow,
        "origH": oh,
        "masterSize": len(data),
        "masterW": mw,
        "masterH": mh,
        "quality": used_q,
        "thumbSize": len(thumb_data),
        "thumbW": tw,
        "thumbH": th,
        "hasExif": has_raw_exif,
        "exifBefore": exif_summary,
        "exifAfter": verified_exif,
    }


def main():
    ap = argparse.ArgumentParser(description="Optimize portfolio photos (balanced visually-lossless 2.5K + EXIF + 960px thumbs)")
    ap.add_argument("--src-dir", required=True, help="Directory of original photos (or single file)")
    ap.add_argument("--out-dir", required=True, help="Output directory for masters (thumbs go to <out-dir>/thumbs)")
    ap.add_argument("--report-json", help="Optional path to write JSON report")
    args = ap.parse_args()

    src = Path(args.src_dir)
    out_dir = Path(args.out_dir)
    thumb_dir = out_dir / "thumbs"

    files = [src] if src.is_file() else sorted(
        p for p in src.iterdir()
        if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    )

    results = []
    tot_orig = 0
    tot_master = 0
    tot_thumb = 0
    for f in files:
        dst_m = out_dir / (f.stem + ".jpg")
        dst_t = thumb_dir / (f.stem + ".jpg")
        r = optimize_one(f, dst_m, dst_t)
        results.append(r)
        tot_orig += r["origSize"]
        tot_master += r["masterSize"]
        tot_thumb += r["thumbSize"]
        exif_ok = r["hasExif"] and (r["exifBefore"] == r["exifAfter"])
        print(
            f"{r['name']:<30} | {r['origSize']/1e6:5.2f}MB ({r['origW']}x{r['origH']}) "
            f"-> {r['masterSize']/1e3:6.0f}KB ({r['masterW']}x{r['masterH']} q{r['quality']}) "
            f"+ thumb {r['thumbSize']/1e3:4.0f}KB | EXIF_OK={exif_ok}"
        )

    print("-" * 105)
    print(
        f"TOTAL ({len(results)} photos): {tot_orig/1e6:.2f} MB -> "
        f"masters {tot_master/1e6:.2f} MB + thumbs {tot_thumb/1e6:.2f} MB = "
        f"{(tot_master + tot_thumb)/1e6:.2f} MB ({(1 - (tot_master + tot_thumb)/max(1, tot_orig))*100:.1f}% smaller)"
    )

    if args.report_json:
        Path(args.report_json).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
