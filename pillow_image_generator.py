import requests
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import os
import random
from datetime import datetime

# ── CREDENTIALS ──────────────────────────────────────────────
UNSPLASH_ACCESS = "efua4nxlvFiEPH-ebtx0c64NL8wmz_T6BkJJF0yg65U"

# ── DESIGN SETTINGS ──────────────────────────────────────────
CANVAS_SIZE     = (1200, 1200)
OVERLAY_COLOR   = (255, 255, 255, 150)   # lower = more photo visible
DIVIDER_COLOR   = (108, 99, 255)         # purple — change to your brand color
TITLE_COLOR     = (20, 20, 20)
SUMMARY_COLOR   = (60, 60, 60)
TITLE_SIZE      = 90
SUMMARY_SIZE    = 52
DIVIDER_WIDTH   = 100
DIVIDER_HEIGHT  = 8
PADDING         = 100

# ── CURATED PHOTO IDs PER SECTOR ─────────────────────────────
# These are hand-picked high quality Unsplash photos
# Python randomly picks one from the list each day
SECTOR_PHOTOS = {
    "agentic_ai": [
        "eYpcLDXHVb0",   # neural network purple/blue
        "0E_vhMVqL9g",   # AI data visualization
        "m_HRfLhgABo",   # tech abstract blue
        "iar-afB0QQw",   # circuit board closeup
        "JKUTrJ4vK00",   # glowing tech lines
    ],
    "enterprise_ops": [
        "hpjSkU2UYSU",   # modern office tech
        "Q1p7bh3SHj8",   # business analytics
        "7okkFhxrxNw",   # office collaboration
        "fIq0tET6llw",   # data dashboard
        "Oalh2MojUuk",   # business meeting tech
    ],
    "edtech": [
        "WE_Kv_ZB1l0",   # online learning laptop
        "5fNmWej4tAA",   # education technology
        "gMsnXqILjp4",   # student with tablet
        "RLw-UC03Gwc",   # digital learning
        "505eectW54k",   # coding education
    ],
    "pcb_hardware": [
        "4hbJ-eymZ1o",   # microchip closeup
        "SFEvfN01-ao",   # circuit board
        "m_HRfLhgABo",   # processor tech
        "jXd2FSvcRr8",   # semiconductor
        "iar-afB0QQw",   # PCB green
    ],
    "fintech_trading": [
        "fiXLQXAhCfk",   # stock market graphs
        "ZzOa5G8hSPI",   # financial trading
        "s9CC2SKySJM",   # crypto blockchain
        "nApaSgkzaxg",   # financial data
        "Wb63zqJ5gnE",   # trading charts
    ],
}

# fallback for unknown sectors
DEFAULT_PHOTOS = [
    "eYpcLDXHVb0",
    "0E_vhMVqL9g",
    "m_HRfLhgABo",
]

# ── LOAD FONT (Windows compatible) ───────────────────────────
def load_font(size, bold=False):
    candidates = []
    if bold:
        candidates = [
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/calibrib.ttf",
            "C:/Windows/Fonts/verdanab.ttf",
            "C:/Windows/Fonts/georgiab.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    else:
        candidates = [
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/calibri.ttf",
            "C:/Windows/Fonts/verdana.ttf",
            "C:/Windows/Fonts/georgia.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except:
                pass
    try:
        return ImageFont.load_default(size=size)
    except:
        return ImageFont.load_default()

# ── GET PHOTO BY ID FROM UNSPLASH ────────────────────────────
def get_photo_by_id(photo_id):
    url = f"https://api.unsplash.com/photos/{photo_id}"
    params = {"client_id": UNSPLASH_ACCESS}
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            img_url = data["urls"]["regular"]
            photographer = data["user"]["name"]
            print(f"  Photo by: {photographer}")
            img_bytes = requests.get(img_url, timeout=15).content
            return Image.open(BytesIO(img_bytes)).convert("RGBA")
    except Exception as e:
        print(f"  Photo fetch error: {e}")
    return None

# ── GET PHOTO FOR SECTOR ──────────────────────────────────────
def get_sector_photo(sector):
    photos = SECTOR_PHOTOS.get(sector, DEFAULT_PHOTOS)
    photo_id = random.choice(photos)
    print(f"  Using photo ID: {photo_id} for sector: {sector}")
    img = get_photo_by_id(photo_id)
    if img is None:
        # fallback — try random from defaults
        photo_id = random.choice(DEFAULT_PHOTOS)
        img = get_photo_by_id(photo_id)
    return img

# ── DRAW WRAPPED + CENTERED TEXT ─────────────────────────────
def draw_wrapped_text(draw, text, font, color, x, y, max_width):
    words = text.split()
    lines, cur = [], []
    for word in words:
        test = " ".join(cur + [word])
        bb = draw.textbbox((0, 0), test, font=font)
        if bb[2] - bb[0] <= max_width:
            cur.append(word)
        else:
            if cur: lines.append(" ".join(cur))
            cur = [word]
    if cur: lines.append(" ".join(cur))

    for line in lines:
        bb = draw.textbbox((0, 0), line, font=font)
        lw = bb[2] - bb[0]
        lh = bb[3] - bb[1]
        lx = x + (max_width - lw) // 2
        draw.text((lx, y), line, font=font, fill=color)
        y += lh + 20
    return y

# ── GENERATE IMAGE ────────────────────────────────────────────
def generate_image(headline, summary, sector, output_path=None):
    print(f"\nGenerating image for: {sector}")
    W, H = CANVAS_SIZE

    # Background photo
    bg = get_sector_photo(sector)
    if bg:
        ratio = max(W / bg.width, H / bg.height)
        nw, nh = int(bg.width * ratio), int(bg.height * ratio)
        bg = bg.resize((nw, nh), Image.LANCZOS)
        left, top = (nw - W) // 2, (nh - H) // 2
        bg = bg.crop((left, top, left + W, top + H))
    else:
        bg = Image.new("RGBA", (W, H), (30, 30, 60, 255))

    # Semi-transparent overlay
    overlay = Image.new("RGBA", (W, H), OVERLAY_COLOR)
    canvas  = Image.alpha_composite(bg, overlay)
    draw    = ImageDraw.Draw(canvas)

    # Fonts
    font_title   = load_font(TITLE_SIZE, bold=True)
    font_summary = load_font(SUMMARY_SIZE, bold=False)

    # Trim text
    if len(headline) > 80:  headline = headline[:77] + "..."
    if len(summary)  > 220: summary  = summary[:217] + "..."

    text_w = W - PADDING * 2
    cx = W // 2

    # Draw title
    ty = draw_wrapped_text(draw, headline, font_title, TITLE_COLOR, PADDING, 260, text_w)

    # Divider
    dy = ty + 45
    draw.rectangle([cx - DIVIDER_WIDTH//2, dy, cx + DIVIDER_WIDTH//2, dy + DIVIDER_HEIGHT], fill=DIVIDER_COLOR)

    # Summary
    draw_wrapped_text(draw, summary, font_summary, SUMMARY_COLOR, PADDING, dy + 55, text_w)

    # Save
    if not output_path:
        os.makedirs("output_images", exist_ok=True)
        today = datetime.now().strftime("%Y-%m-%d")
        output_path = f"output_images/linkedin_{today}.png"

    canvas.convert("RGB").save(output_path, "PNG", quality=95)
    print(f"  Saved: {output_path}")
    return output_path

# ── TEST ──────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 55)
    print("  Python Pillow Image Generator v4")
    print("=" * 55)

    dummy = {
        "headline": "OpenAI Launches GPT-5 With Real-Time Reasoning",
        "summary":  "GPT-5 thinks step by step in real time, solving complex enterprise workflows 10x faster. Major banks and hospitals are already running pilots.",
        "sector":   "agentic_ai"
    }

    path = generate_image(**dummy)
    print(f"\nDone! Open: {path}")