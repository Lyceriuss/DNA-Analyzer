"""The 2026-11-27 Ask screenshots (D:/DNA-Analyzer-build/Random stuff) cropped for the outreach PDF into img/v2/: each
crop keeps one part of the screen and leaves out UI faults still open on that date (a duplicated medicine card, an empty
heading, raw field names on the child cards, a doubled PMID in source lists, the cancer scales' reversed ends).
Shows XY_1 and XX_1, who consent to it (CLAUDE.md); never XX_2."""
import os

from PIL import Image, ImageDraw, ImageFont

SRC = r"D:\DNA-Analyzer-build\Random stuff"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img", "v2")

# name: (source file, (left, top, right, bottom) in source pixels, or None for the whole picture)
CROPS = {
    "start": ("ASK_Feature_1.PNG", None),
    "privacy": ("ASK-Feature_2_Data_protection.PNG", (0, 0, 1045, 1161)),
    "privacy_panel": ("ASK-Feature_2_Data_protection.PNG", (1840, 0, 2239, 800)),
    "models": ("Ask_feature_3_API_keys.PNG", None),
    "med_working": ("ask_feature_4_processing_1.PNG", None),
    "med_followup": ("ask_feature_4_processing_2.PNG", (0, 664, 1800, 1285)),
    "med_answer": ("ask_feature_5_results_1.PNG", (0, 0, 2175, 826)),
    "med_dose": ("ask_feature_5_results_2.PNG", (0, 600, 1560, 1301)),
    "cancer_working": ("ASK_feature_cancer_1.PNG", None),
    "cancer_cards": ("ASK_feature_cancer_result_1.PNG", (40, 708, 1590, 1068)),
    "cancer_footer": ("ASK_feature_cancer_result_1.PNG", (40, 1183, 1590, 1248)),
    "lung_web": ("ASK_feature_cancer_result_2.PNG", (28, 150, 870, 398)),
    "lung_evidence": ("ASK_feature_cancer_result_2.PNG", (20, 404, 1570, 628)),
    "child_height": ("ask_feature_child_tall.PNG", (0, 0, 1572, 1000)),
    "child_height_top": ("ask_feature_child_tall.PNG", (20, 0, 1572, 668)),
    "child_cancer": ("ask_feature_child_Cancer_other.PNG", (20, 0, 1572, 1287)),
    "child_weight": ("ask_feature_child_Cancer_other_2.PNG", (14, 0, 1566, 1112)),
    "tools": ("Ask_sources.PNG", None),
    "height_trait": ("height_trait.PNG", None),
    "cancer_evidence": ("ASK_feature_cancer_result_1.PNG", (30, 0, 1590, 300)),
    "cancer_sources": ("ASK_feature_cancer_result_1.PNG", (1628, 0, 1960, 690)),
    "height_card": ("height_trait.PNG", (14, 95, 1955, 305)),
    "height_genes": ("height_trait.PNG", (20, 640, 1130, 998)),
}


# name: (source file, [(x, y, number)]): numbered markers drawn on a whole screenshot, in the deck's blue
MARKS = {
    "cancer_working_marked": ("ASK_feature_cancer_1.PNG", [(14, 40, 1), (20, 116, 2), (24, 205, 3), (1600, 44, 4)]),
    "cancer_answer_marked": ("ASK_feature_cancer_result_1.PNG", [(20, 42, 1), (812, 42, 2), (24, 323, 3), (1622, 20, 4)]),
    "cancer_readings_marked": ("ASK_feature_cancer_result_1.PNG", [(30, 734, 1), (24, 1083, 2), (24, 1197, 3),
                                                                  (24, 1233, 4)]),
    "inh_toggle": ("ask_feature_inheritance_toggle.PNG", []),
    "inh_ldl_marked": ("inheritance_ldl_card.PNG", [(12, 55, 1), (12, 178, 2), (12, 241, 3), (12, 312, 4), (12, 400, 5)], 10),
    "child_height_marked": ("ask_feature_child_tall.PNG", [(12, 21, 1), (24, 63, 2), (22, 270, 3), (24, 478, 4), (20, 695, 5),
                                                          (12, 864, 6)]),
    "child_cancer_marked": ("ask_feature_child_Cancer_other.PNG", [(14, 22, 1), (26, 64, 2), (22, 293, 3), (26, 557, 4),
                                                                   (26, 1043, 5)]),
    "child_weight_marked": ("ask_feature_child_Cancer_other_2.PNG", [(20, 238, 1), (16, 455, 2), (10, 782, 3), (10, 1132, 4)]),
}


def mark(im, points, r=13):
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", round(r * 1.3))
    for x, y, n in points:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(52, 81, 198), outline=(255, 255, 255), width=2)
        d.text((x, y), str(n), fill=(255, 255, 255), font=font, anchor="mm")
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (src, box) in CROPS.items():
        im = Image.open(os.path.join(SRC, src)).convert("RGB")
        if box:
            im = im.crop(box)
        im.save(os.path.join(OUT, name + ".png"), optimize=True)
        print(name, im.size)
    for name, (src, points, *r) in MARKS.items():
        im = mark(Image.open(os.path.join(SRC, src)).convert("RGB"), points, *r)
        im.save(os.path.join(OUT, name + ".png"), optimize=True)
        print(name, im.size)


if __name__ == "__main__":
    main()
