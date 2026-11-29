# 16本目（情報流出・盗まれる編）のサムネ：A の言葉「盗まれた個人情報はどこへ？」で見せ方を変えた 4 枚（2026-11-29。サムネ案.md。
#   ユーザー「Aの言葉で見せ方とか絵を変えて何パターンかつくって」）
#   字ごと Lovart の GPT Image 2（SKILL.md §9 の 4）。型は references/thumbnail_rules.md。答え（写しが増える・名簿・輪）は描かない
#   仕上げ（帯の下の明るさ・鮮やかさ）は 7 本目の thumbs_ep07.py の finish を使う
#   使い方: python3 thumbs_ep16.py <出力フォルダ> A1 A2 A3 A4   （何も付けないと 4 つとも）
import os, sys, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "skill", "marurobo-video-production", "scripts"))
import thumb_lovart as T

ROBOT = ("THE ROBOT (must match the attached reference images exactly): a small glossy white sphere robot with ONE large round "
         "teal-and-black camera-lens eye on the front, a small teal round disc on each side, a thin dark antenna with a small glowing orange "
         "ball on top, two short dark legs with chunky dark navy feet with teal soles. NO arms, NO hands, NO mouth, NO eyebrows, no hat. ")
TAG = ("A 'name tag' means a small rounded TEAL card with NO letters, showing four simple white icons in a 2x2 grid: a person silhouette "
       "(name), a house (address), a phone handset (phone), an envelope (email). ")
THIEF = "The thief is a featureless soft black shadow figure (no face, not scary-gory, like a polished family animation). "
STYLE = ("BELOW THE BAND: a polished soft 3D render like a high-end family animation, clean and readable, vivid colors; even night scenes "
         "stay fairly bright and clear (blue moonlight, warm lamps), never muddy. Keep the bottom-right corner (x 86-100%, y 84-100%) free "
         "of important things. Red circles and red arrows are bright red with a thin white outline. No brand logos, no other text. ")
BAND = [("盗まれた", "white"), ("個人情報", "bright yellow"), ("は", "white"), ("どこへ", "bright red"), ("?", "white")]

PLANS = {
 # A1 裏口から運び出す（企画案の約束の場面）
 "A1": ("Night. A big fairytale-like stone CASTLE (it stands for a company) on the left with a tall strong front gate; in the low side wall "
        "a small wooden back door stands open. The shadow thief slips out of the back door carrying a cardboard box full of name tags; one "
        "teal name tag sticks out of the box top. The thief hurries along a path that winds away into the dark woods to the right. The small "
        "robot runs after the thief from the lower left, eye wide (robot about 22% of the image height). A red circle around the teal name "
        "tag sticking out of the box. "),
 # A2 前→後：左は倉庫の棚に名札（まるロボの名札に赤い丸）→ 赤い矢印 → 右は空っぽの棚と、暗い夜道の先の赤い ？
 "A2": ("Split image, two equal panels with a thin white gap. LEFT panel: inside a bright tidy castle storeroom, a wooden shelf full of "
        "neatly filed name tags; one teal name tag in the front is circled in red; the small robot stands proudly beside the shelf. MIDDLE: a "
        "big bold red arrow from left to right. RIGHT panel: the same shelf now EMPTY with an open box tipped over, and beyond an open back "
        "door a dark night road disappears into fog; a big red question mark on a white round badge floats over the far end of the road. "
        "The robot (small) stands at the empty shelf looking at the road, shocked. "),
 # A3 名札の寄り：まるロボの名札が影の手で暗い所へ。まるロボが跳びついて追う
 "A3": ("Dramatic close-up: one large teal name tag, the robot's own tag (it has a tiny white round lens-eye icon in one corner), is being "
        "pulled away to the right into a dark doorway by a black shadow hand; the tag fills a big part of the right half. The small robot "
        "leaps from the left toward the tag in mid-air, eye wide and desperate (robot about 28% of the image height), but it is just out of "
        "reach. Background: a warm-lit castle corridor on the left fading to darkness on the right. A red circle around the tag. "),
 # A4 消える道（18章）：机の上の地図、お城から点線の道 → 途中で地図のはしの闇へ消える
 "A4": ("A big paper map spread on a wooden table, seen from above at an angle, warm lamp light. On the map: a small castle drawing at the "
        "lower left; from its side door a dotted red path with small black footprint/tyre marks runs across the map, getting thinner, and "
        "then runs off the torn dark edge of the map into black darkness at the upper right, where the map simply ends (the map is burnt / "
        "torn there). A tiny drawing of a box with a teal name tag rides on the path. The small 3D robot stands ON the map near the castle, "
        "looking along the path toward the dark edge (robot about 24% of the image height). A red circle around the spot where the path "
        "vanishes into the dark edge. "),
}
REFS = ["robot_front", "robot_34", "robot_side", "robot_antenna"]


def prompt(name):
    return T.band_block(BAND) + "\n" + STYLE + "\n" + PLANS[name] + TAG + THIEF + "\n\n" + ROBOT


if __name__ == "__main__":
    out = sys.argv[1]; names = sys.argv[2:] or list(PLANS)
    os.makedirs(out, exist_ok=True)
    th = [threading.Thread(target=T.gen, args=(out, n, prompt(n), REFS)) for n in names]
    for t in th: t.start()
    for t in th: t.join()
