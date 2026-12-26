# generate_descriptions.py
# -*- coding: utf-8 -*-

"""
功能：生成 Oxford 102 Flowers 的“类别 -> 中英名称/简介”文件，供 GUI 调用展示
输出：flower_descriptions_zh_en.json（默认）
特点：
1）离线也能生成：至少包含 1..102 的英文名（en_name）
2）可选联网：抓 Wikipedia 英文摘要（en_intro），并翻译为中文（zh_intro）
3）与数据集目录强绑定：你的类别文件夹是 1..102，这里 class_id 也按 1..102 输出
"""

import json
import argparse
from pathlib import Path

# 102 类英文名（经典 cat_to_name 映射，按 1..102）
# 注意：你数据集文件夹名是 "1".."102"，ImageFolder 会按字符串排序建立 class_to_idx
# 我们这里输出 class_id=1..102，用于 GUI 展示和后期你补中文名/简介。
CAT_TO_NAME_EN = {
    "1": "pink primrose",
    "2": "hard-leaved pocket orchid",
    "3": "canterbury bells",
    "4": "sweet pea",
    "5": "english marigold",
    "6": "tiger lily",
    "7": "moon orchid",
    "8": "bird of paradise",
    "9": "monkshood",
    "10": "globe thistle",
    "11": "snapdragon",
    "12": "colt's foot",
    "13": "king protea",
    "14": "spear thistle",
    "15": "yellow iris",
    "16": "globe-flower",
    "17": "purple coneflower",
    "18": "peruvian lily",
    "19": "balloon flower",
    "20": "giant white arum lily",
    "21": "fire lily",
    "22": "pincushion flower",
    "23": "fritillary",
    "24": "red ginger",
    "25": "grape hyacinth",
    "26": "corn poppy",
    "27": "prince of wales feathers",
    "28": "stemless gentian",
    "29": "artichoke",
    "30": "sweet william",
    "31": "carnation",
    "32": "garden phlox",
    "33": "love in the mist",
    "34": "mexican aster",
    "35": "alpine sea holly",
    "36": "ruby-lipped cattleya",
    "37": "cape flower",
    "38": "great masterwort",
    "39": "siam tulip",
    "40": "lenten rose",
    "41": "barbeton daisy",
    "42": "daffodil",
    "43": "sword lily",
    "44": "poinsettia",
    "45": "bolero deep blue",
    "46": "wallflower",
    "47": "marigold",
    "48": "buttercup",
    "49": "oxeye daisy",
    "50": "common dandelion",
    "51": "petunia",
    "52": "wild pansy",
    "53": "primula",
    "54": "sunflower",
    "55": "pelargonium",
    "56": "bishop of llandaff",
    "57": "gaura",
    "58": "geranium",
    "59": "orange dahlia",
    "60": "pink-yellow dahlia",
    "61": "cautleya spicata",
    "62": "japanese anemone",
    "63": "black-eyed susan",
    "64": "silverbush",
    "65": "californian poppy",
    "66": "osteospermum",
    "67": "spring crocus",
    "68": "bearded iris",
    "69": "windflower",
    "70": "tree poppy",
    "71": "gazania",
    "72": "azalea",
    "73": "water lily",
    "74": "rose",
    "75": "thorn apple",
    "76": "morning glory",
    "77": "passion flower",
    "78": "lotus",
    "79": "toad lily",
    "80": "anthurium",
    "81": "frangipani",
    "82": "clematis",
    "83": "hibiscus",
    "84": "columbine",
    "85": "desert-rose",
    "86": "tree mallow",
    "87": "magnolia",
    "88": "cyclamen",
    "89": "watercress",
    "90": "canna lily",
    "91": "hippeastrum",
    "92": "bee balm",
    "93": "ball moss",
    "94": "foxglove",
    "95": "bougainvillea",
    "96": "camellia",
    "97": "mallow",
    "98": "mexican petunia",
    "99": "bromelia",
    "100": "blanket flower",
    "101": "trumpet creeper",
    "102": "blackberry lily",
}

def wiki_summary(title: str) -> str:
    """
    联网抓 Wikipedia 英文摘要（失败返回空）
    使用 Wikipedia REST API：/page/summary/xxx
    """
    import requests
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{title.replace(' ', '%20')}"
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "flower-demo/1.0"})
        if r.status_code == 200:
            data = r.json()
            return (data.get("extract") or "").strip()
    except Exception:
        pass
    return ""

def translate_zh(text_en: str) -> str:
    """
    联网翻译 英文->中文（失败返回空）
    依赖 deep-translator
    """
    if not text_en:
        return ""
    try:
        from deep_translator import GoogleTranslator
        return GoogleTranslator(source="en", target="zh-CN").translate(text_en)
    except Exception:
        return ""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="flower_descriptions_zh_en.json", help="输出JSON文件路径")
    ap.add_argument("--fetch_wiki", action="store_true", help="是否联网抓取英文简介")
    ap.add_argument("--translate_zh", action="store_true", help="是否把英文简介翻译成中文简介")
    args = ap.parse_args()

    items = []
    for k in range(1, 103):
        cid_str = str(k)
        en_name = CAT_TO_NAME_EN.get(cid_str, f"class_{cid_str}")

        # 1) 英文简介：可选
        en_intro = wiki_summary(en_name) if args.fetch_wiki else ""

        # 2) 中文简介：可选
        zh_intro = translate_zh(en_intro) if args.translate_zh else ""

        # 3) 中文名 zh_name：建议你后期人工补（更严谨）
        items.append({
            "class_id": k,       # 1..102（与你文件夹一致）
            "en_name": en_name,  # 英文类名
            "zh_name": "",       # 中文名（可后补）
            "en_intro": en_intro,
            "zh_intro": zh_intro,
        })

    Path(args.out).write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] 已生成：{args.out}  (类别数={len(items)})")
    print("提示：若 zh_name 为空，可后续手动补齐中文花名。")

if __name__ == "__main__":
    main()
