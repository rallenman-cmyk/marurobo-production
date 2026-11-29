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

 # 2026-11-29 ユーザー「名札は動画見ないと分かんない」→ だれでも分かる物で。「124で」＝B1・B2・B4
 # B1 おわびのメール：スマホに流出のお知らせ、そこから個人情報の紙が闇へ吸い出される
 "B1": ("Bright clean room, daytime. A LARGE modern smartphone stands upright in the right-center, facing the camera; its screen shows a plain "
        "email app with one opened email whose subject line reads exactly 「お客様情報流出のお知らせ」 in bold black Japanese text, the email body "
        "below is only grey placeholder lines. From the phone screen, several white paper forms are being sucked out and fly away toward the "
        "upper right into a swirling dark void; each form has small printed Japanese labels 氏名 / 住所 / 電話番号 with grey blurred lines as the "
        "values (no real data). The small robot stands on the desk at the lower left, frozen in shock, eye wide (robot about 24% of the image "
        "height). A red circle around the email subject line. "),
 # B2 身分証が闇へ：ノートパソコンの画面から、免許証のような身分証が黒い手で引き出される。まるロボが追う
 "B2": ("Bright clean desk, daytime. An open laptop in the center-right; out of its screen, a black shadow hand pulls a LARGE generic ID card "
        "(like a driver's licence: a blue-green card with a grey person silhouette photo, the label 氏名 and 住所 in small Japanese text, all "
        "other fields are blurred grey lines, no real data, no flag or emblem) away toward a dark swirling hole at the upper right. The small "
        "robot leaps from the desk on the left toward the card, eye wide (robot about 24% of the image height), just out of reach. A red circle "
        "around the ID card. "),
 # B4 ハッカーの手の中：フードの影が、顔写真つきの会員情報の画面を見る。まるロボが後ろからのぞく
 "B4": ("A dim but clearly lit room with cool blue screen light. A hooded shadow hacker figure (no face visible, seen from behind and the side) "
        "sits at a desk with a large monitor. The monitor shows a clean 'member information' page: a grey person silhouette photo, and rows "
        "with Japanese labels 氏名 / 住所 / 電話番号 / メール, each value only a grey blurred bar (no real data); many more such pages are "
        "stacked behind it on the screen. The small robot peeks from behind the edge of the chair at the lower left, eye wide (robot about 22% "
        "of the image height). A red circle around the member information page. "),

 # C1（2026-11-29 ユーザー「c1で」）：スマホが知らない着信・あやしいメール・SMS の通知で埋まり、あふれ出す。帯は C1 専用（BANDS）
 "C1": ("Bright clean room, daytime, light desk. A LARGE modern smartphone stands upright in the right-center facing the camera; its screen is "
        "completely flooded with notification cards, and dozens more notification cards burst OUT of the screen and pour over the desk like a "
        "wave toward the robot. Each card is a simple rounded white card with one icon and ONE short Japanese word only: a red phone icon with "
        "「着信」, a yellow envelope icon with 「メール」, a green speech-bubble icon with 「SMS」 (repeat these three kinds, no other text). "
        "On the phone's app icon corner, a red badge 「99+」. The small robot at the lower left is being pushed back by the wave of cards, "
        "leaning back, eye wide in alarm (robot about 24% of the image height). A red circle around the 「99+」 badge. "),

 # C1 の字のまま絵と見せ方を変える（2026-11-29 ユーザー「文字はそれで絵や見せ方変えた何個か作って」）。字は少なく大きく
 # C1b 前→後：昼に買い物で名前と住所を入力 → 夜、知らない番号の着信と、あやしい封筒の山
 "C1b": ("Split image, two equal panels with a thin white gap. LEFT panel (bright daytime): the small robot happily sits at a laptop doing "
         "online shopping; the laptop screen shows a simple form with two fields labelled 「名前」 and 「住所」 (values are grey bars). MIDDLE: a "
         "big bold red arrow from left to right. RIGHT panel (evening, still clearly lit): the same room, a smartphone on the desk ringing "
         "(vibration lines) with a big incoming call screen showing only 「非通知」, and a pile of suspicious plain envelopes; the robot "
         "leans back alarmed; a big red question mark on a white round badge floats above. No other text. "),
 # C1c 家に押し寄せる：郵便受けからあやしい封筒があふれ、窓の中で電話が鳴り、玄関の前に影。まるロボはカーテンのすき間から
 "C1c": ("Daytime, a cute small house seen from the front yard. The mailbox by the gate is overflowing with plain envelopes spilling onto the "
         "ground; through the window a landline phone is ringing (vibration lines); a featureless black shadow figure stands at the front "
         "door holding a clipboard. The small robot peeks out nervously from behind the curtain in the window (robot about 20% of the image "
         "height). A red circle around the overflowing mailbox. No text anywhere. "),
 # C1d 着信のアップ：大きなスマホに「非通知」の着信、その後ろに不在着信の通知が何件も。まるロボが震える
 "C1d": ("Close-up on a desk, daytime. A LARGE smartphone in the right-center facing the camera shows a full-screen incoming call with the "
         "big text 「非通知」 and red/green answer buttons; behind and around the phone, several translucent notification cards stack up, each "
         "showing a red phone icon and the word 「不在着信」. The small robot stands in front of the phone at the lower left, trembling (small "
         "shake lines), eye wide (robot about 26% of the image height). A red circle around 「非通知」. "),
 # C1e 鍵束：影が、買い物・銀行・動画の絵の鍵がついた鍵束で、ドアを次々に試す。まるロボがぎょっとする
 "C1e": ("A bright street of colorful front doors in a row, each door has a simple icon sign (a shopping cart, a bank building, a play button, "
         "a music note). A featureless black shadow figure holds up a huge key ring with many keys and is trying the keys in the doors one "
         "after another; two doors are already swinging open. The small robot stands in the foreground at the lower left, shocked, eye wide "
         "(robot about 24% of the image height). A red circle around the open doors. No text. "),
}
BANDS = {k: [("個人情報", "bright yellow"), ("が漏れたら", "white"), ("何が起きる", "bright red"), ("?", "white")] for k in ("C1", "C1b", "C1c", "C1d", "C1e")}
REFS = ["robot_front", "robot_34", "robot_side", "robot_antenna"]


def prompt(name):
    extra = TAG + THIEF if name.startswith("A") else THIEF
    return T.band_block(BANDS.get(name, BAND)) + "\n" + STYLE + "\n" + PLANS[name] + extra + "\n\n" + ROBOT


if __name__ == "__main__":
    out = sys.argv[1]; names = sys.argv[2:] or list(PLANS)
    os.makedirs(out, exist_ok=True)
    th = [threading.Thread(target=T.gen, args=(out, n, prompt(n), REFS)) for n in names]
    for t in th: t.start()
    for t in th: t.join()
