#!/usr/bin/env python3
"""Phase 2: 合并字体"""
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen, replayRecording
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.boundsPen import BoundsPen

MAX_WORKERS = os.cpu_count() or 4


def _record_glyph(glyph_set, name, scale):
    """把字形轮廓（含复合字形）按比例缩放到基字体坐标并记录为绘制命令"""
    rec = DecomposingRecordingPen(glyph_set)
    pen = TransformPen(rec, (scale, 0, 0, scale, 0, 0)) if scale != 1 else rec
    glyph_set[name].draw(pen)
    return rec.value


def _replace_ttf_glyphs(zh, en, cps):
    zcm = zh['cmap'].getBestCmap()
    ecm = en['cmap'].getBestCmap()
    scale = zh['head'].unitsPerEm / en['head'].unitsPerEm
    egs = en.getGlyphSet()
    glyf = zh['glyf']
    hmtx = zh['hmtx']
    for cp in cps:
        zh_name, en_name = zcm[cp], ecm[cp]
        ttpen = TTGlyphPen(None)
        replayRecording(_record_glyph(egs, en_name, scale), Cu2QuPen(ttpen, max_err=1.0))
        glyph = ttpen.glyph()
        glyph.recalcBounds(glyf)
        glyf.glyphs[zh_name] = glyph
        adv = round(egs[en_name].width * scale)
        hmtx.metrics[zh_name] = (adv, glyph.xMin if glyph.numberOfContours else 0)


def _replace_cff_glyphs(zh, en, cps):
    zcm = zh['cmap'].getBestCmap()
    ecm = en['cmap'].getBestCmap()
    scale = zh['head'].unitsPerEm / en['head'].unitsPerEm
    egs = en.getGlyphSet()
    cff = zh['CFF '].cff
    top = cff.topDictIndex[0]
    charstrings = top.CharStrings
    is_cid = hasattr(top, 'ROS')
    hmtx = zh['hmtx']
    for cp in cps:
        zh_name, en_name = zcm[cp], ecm[cp]
        rec = _record_glyph(egs, en_name, scale)
        bounds = BoundsPen(None)
        replayRecording(rec, bounds)
        lsb = int(bounds.bounds[0]) if bounds.bounds else 0
        if is_cid:
            fd = top.FDArray[top.FDSelect[zh.getGlyphID(zh_name)]]
            private = fd.Private
        else:
            private = top.Private
        adv = round(egs[en_name].width * scale)
        width = None if adv == private.defaultWidthX else adv - private.nominalWidthX
        t2pen = T2CharStringPen(width=width, glyphSet=None)
        replayRecording(rec, t2pen)
        charstrings[zh_name] = t2pen.getCharString(private=private, globalSubrs=cff.GlobalSubrs)
        hmtx.metrics[zh_name] = (adv, lsb)


def _set_name(font, output_name):
    for r in font['name'].names:
        if r.nameID == 1:
            value = output_name
        elif r.nameID == 4:
            value = output_name + ' Regular'
        else:
            continue
        r.string = value.encode('utf-16-be') if r.platformID == 3 else value.encode('latin-1')


def merge_single(en_path: str, zh_path: str, zh_index: int, output_name: str, output_dir: str):
    """合并单个字体组合：保留中文字体的全部字形，用英文字体的 ASCII 字形替换对应字形"""
    zh = TTFont(zh_path, lazy=True, fontNumber=zh_index)
    en = TTFont(en_path, lazy=True, fontNumber=0)
    try:
        for tag in ['vhea', 'vmtx', 'VDMX']:
            if tag in zh:
                del zh[tag]

        zcm = zh['cmap'].getBestCmap()
        ecm = en['cmap'].getBestCmap()
        # 多个码位可能共用同一字形（如 U+002D 和 U+00AD），按码位升序只取首个，避免软连字符等空字形覆盖
        seen = set()
        cps = []
        for cp in sorted(cp for cp in zcm if cp < 0x100 and cp in ecm):
            if zcm[cp] not in seen:
                seen.add(zcm[cp])
                cps.append(cp)
        if 'CFF ' in zh:
            _replace_cff_glyphs(zh, en, cps)
        else:
            _replace_ttf_glyphs(zh, en, cps)

        _set_name(zh, output_name)
        zh.save(os.path.join(output_dir, f"{output_name}.otf"))
    finally:
        zh.close()
        en.close()


def merge(
    config,
    font_paths: dict[str, str],
    combinations: list[tuple[str, str]] | None = None,
    force: bool = False,
    manifest=None,
):
    """合并字体，支持增量构建"""
    os.makedirs(config.output_dir, exist_ok=True)

    # 确定要合并的组合
    if combinations is None:
        combinations = [
            (zh.name, en.name)
            for zh in config.all_chinese
            for en in config.all_english
        ]

    # 过滤需要重建的组合
    to_build = []
    for zh_name, en_name in combinations:
        key = f"{zh_name}+{en_name}"
        output_path = os.path.join(config.output_dir, f"{key}.otf")

        if force:
            to_build.append((zh_name, en_name, output_path))
            continue

        # 检查是否需要重建
        zh_path = font_paths.get(zh_name)
        en_path = font_paths.get(en_name)

        if not zh_path or not en_path:
            print(f"  Skipping {key}: source font not found")
            continue

        need_build = False

        if not os.path.exists(output_path):
            need_build = True
        elif manifest:
            # 检查源是否变化
            zh_changed = manifest.check_source_changed(zh_name, zh_path)
            en_changed = manifest.check_source_changed(en_name, en_path)
            if zh_changed or en_changed:
                need_build = True

        if need_build:
            to_build.append((zh_name, en_name, output_path))

    total = len(to_build)
    if total == 0:
        print("\n" + "=" * 60)
        print("Merge: Nothing to build (all up to date)")
        print("=" * 60)
        return

    print("\n" + "=" * 60)
    print(f"Phase 2: Merge ({total} combinations to build, {MAX_WORKERS} workers)")
    print("=" * 60)

    completed = 0
    errors = 0

    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {}
        for zh_name, en_name, output_path in to_build:
            output_name = f"{zh_name}+{en_name}"
            zh_path = font_paths[zh_name]
            en_path = font_paths[en_name]
            future = executor.submit(merge_single, en_path, zh_path, 0, output_name, config.output_dir)
            futures[future] = output_name

        for future in as_completed(futures):
            completed += 1
            output_name = futures[future]
            try:
                future.result()
                if manifest:
                    zh_name, en_name = output_name.split('+', 1)
                    manifest.mark_clean(zh_name, en_name, os.path.join(config.output_dir, f"{output_name}.otf"))
                print(f"[{completed}/{total}] {output_name} done")
            except Exception as e:
                errors += 1
                print(f"[{completed}/{total}] {output_name} ERROR: {e}")

    print("\n" + "=" * 60)
    print(f"Merge Complete! ({total - errors} ok, {errors} errors)")
    print("=" * 60)

    if errors > 0:
        raise RuntimeError(f"{errors} combinations failed")


def list_outputs(config) -> list[str]:
    """列出所有输出文件"""
    if not os.path.exists(config.output_dir):
        return []
    return sorted([f for f in os.listdir(config.output_dir) if f.endswith('.otf')])
