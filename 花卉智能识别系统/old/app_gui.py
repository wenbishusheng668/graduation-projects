# app_gui.py
# -*- coding: utf-8 -*-

"""
毕设展示型 GUI（多模型对比版）
- 选择图片 -> 指定模型预测（Top-1/Top-5 + 耗时）
- 一键对比所有可用模型
- 展示中英简介 + 花语 + 扩展字段（若JSON中存在）
- 记录历史并导出 CSV/Excel
"""

import json
import time
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

import pandas as pd
import torch
from PIL import Image, ImageTk
from torchvision import transforms
import ttkbootstrap as ttk

from model_zoo import MODEL_CONFIGS, build_model


def load_desc():
    base_path = Path("flower_descriptions_zh_en.json")
    if not base_path.exists():
        return {}, "N/A"

    base_items = json.loads(base_path.read_text(encoding="utf-8"))
    data = {int(x["class_id"]): x for x in base_items}
    source = [base_path.name]

    patch_path = Path("flower_descriptions_rich_patch.json")
    if patch_path.exists():
        patch_items = json.loads(patch_path.read_text(encoding="utf-8"))
        for x in patch_items:
            cid = int(x["class_id"])
            if cid not in data:
                data[cid] = {}
            data[cid].update(x)
        source.append(patch_path.name)

    return data, " + ".join(source)


class App(ttk.Window):
    def __init__(self):
        super().__init__(
            title="Flower Classifier (Oxford 102) - 毕设演示版",
            themename="flatly",
            size=(1280, 820),
        )
        self.minsize(1100, 740)

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.desc, self.desc_source = load_desc()
        self.history = []
        self.model_cache = {}
        self.current_image_path = None

        self.tf = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ])

        self.available_backbones = []
        for name, cfg in MODEL_CONFIGS.items():
            ckpt_path = Path(cfg["default_ckpt"])
            if ckpt_path.exists():
                self.available_backbones.append(name)

        if not self.available_backbones:
            messagebox.showerror(
                "缺少模型文件",
                "未找到任何可用模型，请先训练：\n"
                "python train.py --backbone resnet50\n"
                "python train.py --backbone desnet101\n"
                "python train.py --backbone vgg16",
            )
            self.destroy()
            return

        self._load_history()
        self._ui()
        self.status_var.set(f"设备: {self.device} | 描述文件: {self.desc_source}")

    def _load_history(self):
        history_path = Path("history.csv")
        if history_path.exists():
            self.history = pd.read_csv(history_path).to_dict(orient="records")

    def _ui(self):
        top = ttk.Frame(self, padding=12)
        top.pack(fill="x")
        ttk.Label(
            top,
            text="Oxford 102 Flowers - 多模型花卉识别与知识展示平台",
            font=("Segoe UI", 16, "bold"),
        ).pack(side="left")

        right_top = ttk.Frame(top)
        right_top.pack(side="right")
        ttk.Button(right_top, text="选择图片", bootstyle="primary", command=self.open_image).pack(side="left", padx=4)
        ttk.Button(right_top, text="模型对比", bootstyle="success", command=self.compare_all_models).pack(side="left", padx=4)
        ttk.Button(right_top, text="导出历史", bootstyle="info", command=self.export_history).pack(side="left", padx=4)
        ttk.Button(right_top, text="切换主题", bootstyle="secondary", command=self.toggle_theme).pack(side="left", padx=4)

        ctrl = ttk.Frame(self, padding=(12, 0, 12, 8))
        ctrl.pack(fill="x")
        ttk.Label(ctrl, text="当前模型：").pack(side="left")
        labels = [f"{name} | {MODEL_CONFIGS[name]['label']}" for name in self.available_backbones]
        self.model_var = tk.StringVar(value=labels[0])
        self.model_combo = ttk.Combobox(ctrl, textvariable=self.model_var, values=labels, width=45, state="readonly")
        self.model_combo.pack(side="left", padx=(0, 10))
        ttk.Label(ctrl, text="提示：建议以 ResNet50 为基线，再切换其他模型做效果对比。", bootstyle="secondary").pack(side="left")

        main = ttk.Frame(self, padding=12)
        main.pack(fill="both", expand=True)

        left = ttk.Frame(main)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right = ttk.Frame(main)
        right.pack(side="right", fill="both", expand=True)

        img_card = ttk.Labelframe(left, text="图片预览", padding=10)
        img_card.pack(fill="both", expand=True)
        self.img_label = ttk.Label(img_card, text="请选择一张花卉图片", anchor="center")
        self.img_label.pack(fill="both", expand=True)

        hist_card = ttk.Labelframe(left, text="最近预测历史", padding=8)
        hist_card.pack(fill="x", pady=(10, 0))
        self.hist_tree = ttk.Treeview(
            hist_card,
            columns=("time", "model", "name", "prob"),
            show="headings",
            height=6,
        )
        for col, text, width in [
            ("time", "时间", 140),
            ("model", "模型", 140),
            ("name", "Top-1", 180),
            ("prob", "概率", 70),
        ]:
            self.hist_tree.heading(col, text=text)
            self.hist_tree.column(col, width=width, anchor="center")
        self.hist_tree.pack(fill="x")
        self._refresh_history_tree()

        res_card = ttk.Labelframe(right, text="识别结果", padding=10)
        res_card.pack(fill="x")
        self.title_pred = ttk.Label(res_card, text="Top-1：-", font=("Segoe UI", 14, "bold"))
        self.title_pred.pack(anchor="w")
        self.info_pred = ttk.Label(res_card, text="模型: - | 耗时: - ms | 设备: -", bootstyle="secondary")
        self.info_pred.pack(anchor="w", pady=(2, 8))
        self.top5_box = ttk.Frame(res_card)
        self.top5_box.pack(fill="x")

        compare_card = ttk.Labelframe(right, text="模型对比结果", padding=10)
        compare_card.pack(fill="x", pady=(10, 0))
        self.compare_text = tk.Text(compare_card, height=6, wrap="word")
        self.compare_text.pack(fill="x")
        self._set_text(self.compare_text, "点击“模型对比”可显示所有已训练模型在当前图片上的Top-1与耗时。")

        intro_card = ttk.Labelframe(right, text="花卉介绍（中英扩展）", padding=10)
        intro_card.pack(fill="both", expand=True, pady=(10, 0))
        self.intro_text = tk.Text(intro_card, wrap="word")
        self.intro_text.pack(fill="both", expand=True)
        self._set_text(
            self.intro_text,
            "识别后显示：英文名、中文名、中英文简介、花语，以及扩展字段（若JSON中存在）。",
        )

        self.status_var = tk.StringVar(value="")
        ttk.Label(self, textvariable=self.status_var, anchor="w", bootstyle="secondary").pack(fill="x", padx=12, pady=(0, 8))

    def _set_text(self, widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    def _selected_backbone(self):
        return self.model_var.get().split("|")[0].strip()

    def _load_runtime_model(self, backbone):
        if backbone in self.model_cache:
            return self.model_cache[backbone]

        ckpt_path = Path(MODEL_CONFIGS[backbone]["default_ckpt"])
        if not ckpt_path.exists():
            raise FileNotFoundError(f"checkpoint missing: {ckpt_path}")

        ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        class_to_idx = ckpt["class_to_idx"]
        idx_to_class = {v: k for k, v in class_to_idx.items()}
        model = build_model(backbone=backbone, num_classes=len(class_to_idx)).to(self.device)
        model.load_state_dict(ckpt["model"], strict=True)
        model.eval()

        runtime = {
            "model": model,
            "class_to_idx": class_to_idx,
            "idx_to_class": idx_to_class,
            "ckpt": str(ckpt_path),
        }
        self.model_cache[backbone] = runtime
        return runtime

    def toggle_theme(self):
        cur = self.style.theme.name
        self.style.theme_use("darkly" if cur != "darkly" else "flatly")

    def open_image(self):
        fp = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.webp")])
        if not fp:
            return
        self.current_image_path = fp
        self.predict_current_model()

    def _show_image(self, fp):
        pil = Image.open(fp).convert("RGB")
        show = pil.copy()
        show.thumbnail((560, 560))
        tkimg = ImageTk.PhotoImage(show)
        self.img_label.configure(image=tkimg, text="")
        self.img_label.image = tkimg
        return pil

    def _predict_with_backbone(self, pil, backbone):
        runtime = self._load_runtime_model(backbone)
        x = self.tf(pil).unsqueeze(0).to(self.device)

        t0 = time.perf_counter()
        with torch.no_grad():
            logits = runtime["model"](x)[0]
            prob = torch.softmax(logits, dim=0).cpu()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        topk = torch.topk(prob, k=min(5, len(prob)))
        top_probs = topk.values.numpy()
        top_idx = topk.indices.numpy()
        top_class_ids = [int(runtime["idx_to_class"][int(i)]) for i in top_idx]

        top1_id = top_class_ids[0]
        top1_prob = float(top_probs[0])
        item = self.desc.get(top1_id, {})
        en_name = item.get("en_name", f"class_{top1_id}")
        zh_name = item.get("zh_name", "")

        return {
            "backbone": backbone,
            "elapsed_ms": elapsed_ms,
            "top_probs": top_probs,
            "top_class_ids": top_class_ids,
            "top1_id": top1_id,
            "top1_prob": top1_prob,
            "en_name": en_name,
            "zh_name": zh_name,
            "desc_item": item,
            "ckpt": runtime["ckpt"],
        }

    def predict_current_model(self):
        if not self.current_image_path:
            messagebox.showwarning("提示", "请先选择图片。")
            return

        try:
            pil = self._show_image(self.current_image_path)
            result = self._predict_with_backbone(pil, self._selected_backbone())
            self._render_prediction(result)
            self._append_history(result)
        except Exception as e:
            messagebox.showerror("预测失败", str(e))

    def _render_prediction(self, result):
        top1_text = f"Top-1：{result['en_name']}"
        if result["zh_name"]:
            top1_text += f" / {result['zh_name']}"
        self.title_pred.configure(text=f"{top1_text} (p={result['top1_prob']:.3f})")
        self.info_pred.configure(
            text=f"模型: {result['backbone']} | 耗时: {result['elapsed_ms']:.1f} ms | 设备: {self.device}"
        )

        for w in self.top5_box.winfo_children():
            w.destroy()
        for cid, p in zip(result["top_class_ids"], result["top_probs"]):
            it = self.desc.get(cid, {})
            nm = it.get("en_name", f"class_{cid}")
            row = ttk.Frame(self.top5_box)
            row.pack(fill="x", pady=2)
            ttk.Label(row, text=f"{cid:03d}  {nm}", width=28).pack(side="left")
            pb = ttk.Progressbar(row, value=float(p * 100), maximum=100)
            pb.pack(side="left", fill="x", expand=True, padx=8)
            ttk.Label(row, text=f"{float(p):.3f}", width=6).pack(side="right")

        it = result["desc_item"]
        en_intro = it.get("en_intro", "")
        zh_intro = it.get("zh_intro", "")
        flower_language = it.get("flower_language", "暂无")
        care_tips = it.get("care_tips", "")
        morphology = it.get("morphology", "")
        scene = it.get("recommended_scene", "")

        text = [
            f"类别ID：{result['top1_id']}\n",
            f"English：{result['en_name']}\n",
            f"中文：{result['zh_name'] or '（待补充）'}\n\n",
            "【English Intro】\n",
            en_intro or "（可补充）",
            "\n\n【中文简介】\n",
            zh_intro or "（可补充）",
            f"\n\n【花语】\n{flower_language}",
        ]
        if morphology:
            text.append(f"\n\n【形态特征】\n{morphology}")
        if care_tips:
            text.append(f"\n\n【养护建议】\n{care_tips}")
        if scene:
            text.append(f"\n\n【推荐场景】\n{scene}")
        self._set_text(self.intro_text, "".join(text))
        self.status_var.set(f"当前权重: {result['ckpt']} | 数据文件: {self.desc_source}")

    def compare_all_models(self):
        if not self.current_image_path:
            messagebox.showwarning("提示", "请先选择图片。")
            return

        try:
            pil = Image.open(self.current_image_path).convert("RGB")
            rows = []
            for backbone in self.available_backbones:
                r = self._predict_with_backbone(pil, backbone)
                rows.append(r)
            rows.sort(key=lambda x: x["top1_prob"], reverse=True)

            lines = ["模型对比（当前图片）", "-" * 46]
            for i, r in enumerate(rows, 1):
                zh = f"/{r['zh_name']}" if r["zh_name"] else ""
                lines.append(
                    f"{i}. {r['backbone']:<20} p={r['top1_prob']:.3f} "
                    f"time={r['elapsed_ms']:.1f}ms  {r['en_name']}{zh}"
                )
            self._set_text(self.compare_text, "\n".join(lines))
        except Exception as e:
            messagebox.showerror("对比失败", str(e))

    def _append_history(self, result):
        row = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "file": self.current_image_path,
            "model": result["backbone"],
            "top1_id": result["top1_id"],
            "top1_prob": result["top1_prob"],
            "en_name": result["en_name"],
            "zh_name": result["zh_name"],
        }
        self.history.append(row)
        self._refresh_history_tree()

    def _refresh_history_tree(self):
        if not hasattr(self, "hist_tree"):
            return
        for item in self.hist_tree.get_children():
            self.hist_tree.delete(item)
        for row in self.history[-12:][::-1]:
            name = row.get("en_name", "")
            if row.get("zh_name"):
                name += f"/{row['zh_name']}"
            self.hist_tree.insert(
                "",
                "end",
                values=(
                    str(row.get("time", ""))[-8:],
                    row.get("model", ""),
                    name[:28],
                    f"{float(row.get('top1_prob', 0.0)):.3f}",
                ),
            )

    def export_history(self):
        if not self.history:
            messagebox.showwarning("历史记录为空", "没有任何历史记录可导出。")
            return
        df = pd.DataFrame(self.history)
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("Excel Files", "*.xlsx")],
        )
        if not file_path:
            return
        if file_path.endswith(".csv"):
            df.to_csv(file_path, index=False, encoding="utf-8-sig")
        else:
            df.to_excel(file_path, index=False)
        Path("history.csv").write_text(df.to_csv(index=False), encoding="utf-8")
        messagebox.showinfo("导出成功", f"历史记录已导出到：{file_path}")


if __name__ == "__main__":
    App().mainloop()
