"""Local helpers for novel-forge. Python 3.9+, standard library only."""
import argparse
import re
from pathlib import Path

CARDS = {
    "00_创作约定": "题材与读者｜视角｜篇幅口径｜节奏｜考据范围｜术语密度｜幽默程度｜作者保留项｜审校周期",
    "01_故事总纲": "主角所求｜阻力｜失败代价｜第一场选择｜分卷转折｜仍可改变的事",
    "02_世界与用词": "规则或原名｜适用条件｜限制与代价｜书中称呼｜一句话用途",
    "03_人物与知情": "章号｜人物｜目标与资源｜已知及来源｜误判｜未知｜说话习惯",
    "04_伏笔": "编号｜首现章｜可见证据｜谁看见｜兑现条件｜状态｜回收章",
    "05_进度": "最近定稿章号与版本｜末尾动作\n\n## 定稿摘要\n\n章号｜事实｜代价｜未完动作\n\n## 草稿位置\n\n## 未定计划",
    "06_时间线": "故事时间｜章号｜地点与耗时｜物件流转｜依据｜虚构改动与影响",
    "07_文风与交接": "认可样段｜作者改前与改后｜适用场景｜幽默程度｜禁用习惯\n\n## 交接\n\n版本｜当前场景｜信息差｜待收伏笔｜待决定事项｜必读文件",
}
RULES = [
    ("套话候选", r"倒吸一口凉气|恐怖如斯|嘴角勾起一抹|空气仿佛凝固|如同潮水般|钢铁洪流|宛如实质|压迫感扑面而来|令人窒息的威压"),
    ("旁白预告", r"殊不知|他还不知道|她还不知道|命运的齿轮"),
    ("公文用语", r"鉴于上述|予以|进行相应的|综上所述"),
    ("长句复听", r"[^。！？!?；;\n]{75,}"),
]


def init(root):
    root = root.resolve()
    if Path(__file__).resolve().parents[1] in (root, *root.parents):
        raise ValueError("请在工具仓库外建书")
    root.mkdir(parents=True, exist_ok=False)
    for folder in ("正文", "草稿"):
        (root / folder).mkdir()
    for key, fields in CARDS.items():
        with (root / (key + ".md")).open("x", encoding="utf-8") as out:
            out.write("# " + key[3:] + "\n\n" + fields + "\n")


def scan(content):
    for number, line in enumerate(content.splitlines(), 1):
        for label, pattern in RULES:
            for match in re.finditer(pattern, line):
                yield number, label, match.group()[:24]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "check"])
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "init":
            init(args.path)
            print("已建书", args.path)
        else:
            data = args.path.read_text(encoding="utf-8-sig")
            print("基本汉字数", len(re.findall(r"[一-鿿]", data)))
            hits = list(scan(data))
            for hit in hits:
                print(*hit)
            print("待复核", len(hits))
    except FileExistsError:
        parser.error("目标已存在，停止写入，请使用新目录")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
