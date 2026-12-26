# -*- coding: utf-8 -*-

"""
Enrich flower_descriptions_zh_en.json into flower_descriptions_rich.json.
"""

import json
from pathlib import Path


SRC = Path("flower_descriptions_zh_en.json")
DST = Path("flower_descriptions_rich.json")


def enrich_item(x):
    en_name = (x.get("en_name") or "").strip()
    zh_name = (x.get("zh_name") or "").strip()
    display_name = zh_name or en_name or f"class_{x.get('class_id', 'unknown')}"

    if not x.get("zh_intro"):
        x["zh_intro"] = (
            f"{display_name}是一种常见观赏花卉，花型与色彩具有较高辨识度，"
            "常用于园艺观赏、花坛配置与摄影创作。"
        )

    if not x.get("flower_language"):
        x["flower_language"] = "寓意美好、祝福与希望。"

    if not x.get("morphology"):
        x["morphology"] = (
            f"{display_name}通常具有清晰的花瓣层次与明显花心结构，整体株形协调，观赏性强。"
        )

    if not x.get("care_tips"):
        x["care_tips"] = "建议保持通风和充足散射光，土壤微湿不积水，花期前后可适量追肥。"

    if not x.get("recommended_scene"):
        x["recommended_scene"] = "适合用于校园花境展示、家庭阳台盆栽和节日花束搭配。"

    return x


def main():
    if not SRC.exists():
        raise FileNotFoundError(f"missing: {SRC}")

    items = json.loads(SRC.read_text(encoding="utf-8"))
    out = [enrich_item(dict(x)) for x in items]
    DST.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] saved: {DST}")
    print(f"[OK] records: {len(out)}")


if __name__ == "__main__":
    main()

