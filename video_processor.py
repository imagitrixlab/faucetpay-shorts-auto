import asyncio
import gc
import os
import re
import sys
import time
import shutil
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# আপনার Google Drive অরিজিনাল (164 MB) ভিডিওর লিংক:
GDRIVE_SCREEN_LINK = "https://drive.google.com/file/d/1kLiCwOmWDtjVoCYbMXBqE6Gc0egVcMo-/view?usp=sharing"

# Pillow 10+ compatibility fix for MoviePy 1.0.3
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.LANCZOS

from moviepy.editor import (
    VideoFileClip, AudioFileClip, ImageClip, VideoClip,
    CompositeVideoClip, CompositeAudioClip, concatenate_videoclips
)

W, H = 1080, 1920
OUTPUT_DIR = "outputs"
PHONE_W, PHONE_H = 660, 1240
PHONE_X = (W - PHONE_W) // 2
PHONE_Y = 220

# প্রতিটি ভিডিওর এক্স্যাক্ট সেকেন্ড (start_s, end_s, blur_deposit_modal) — 01:52 (Gmail) সম্পূর্ণ বাদ
VIDEO_CONFIGS = [
    {
        "id": 1,
        "slug": "01_earn_hub_crypto_staking",
        "segments": [
            (0.0, 9.5, False),
            (9.5, 15.8, False),
            (103.0, 110.0, False),
            (15.8, 19.5, False),
        ],
        "voice": "en-US-AndrewNeural",
        "broll": "fp-broll-ui-balance",
        "theme": {"bg_top": (5, 20, 26), "bg_bot": (12, 42, 52), "glow": (0, 42, 32), "accent": (40, 235, 165), "gold": (255, 225, 65)},
        "intro_l1": "FAUCETPAY EARN & STAKING GUIDE",
        "intro_l2": "EXPLORE 4 BUILT-IN EARNING TOOLS",
        "outro_l1": "EXPLORE FAUCETPAY EARN HUB",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "If you are new to FaucetPay, it is a crypto micro-wallet supporting over twenty coins and six hundred verified partner faucets in one place. "
            "Here is how I navigate its main Earn Hub in three steps. "
            "Step one: check the live dashboard overview to see supported assets, verified partner counts, and real payout stats. "
            "Step two: open the Earn tab to view Flagship Crypto Staking, where you can explore pooled, native, and liquidity products right inside the wallet. "
            "Step three: scroll down to Ways to Earn to access Faucets, Paid-to-Click ads, and Offerwalls, with micro-rewards crediting directly to your balance. "
            "Try FaucetPay yourself using my official link in the description."
        ),
        "headers": [
            ("STEP 1 OF 3 • LIVE PLATFORM OVERVIEW", "20+ COINS & 600+ VERIFIED PARTNERS"),
            ("STEP 2 OF 3 • CRYPTO STAKING HUB", "POOLED, NATIVE & LIQUIDITY OPTIONS"),
            ("STEP 3 OF 3 • WAYS TO EARN TAB", "FAUCETS, PTC ADS & OFFERWALLS"),
        ],
        "captions": [
            ("STEP 1: ONE MICRO-WALLET FOR 20+ COINS", "612 VERIFIED FAUCET PARTNERS LIVE"),
            ("STEP 2: CHECK FLAGSHIP STAKING", "POOLED, NATIVE & LIQUIDITY PRODUCTS"),
            ("TRACK LIVE DAILY EARNINGS", "CREDITED STRAIGHT TO YOUR WALLET"),
            ("STEP 3: PICK YOUR EARNING TOOL!", "FAUCETS • PAID-TO-CLICK • OFFERWALL"),
        ],
    },
    {
        "id": 2,
        "slug": "02_faucet_directory_filter",
        "segments": [
            (21.5, 26.5, False),
            (26.5, 31.5, False),
            (31.5, 45.5, False),
            (45.5, 58.0, False),
        ],
        "voice": "en-US-AvaNeural",
        "broll": "fp-broll-ui-claim",
        "theme": {"bg_top": (8, 16, 34), "bg_bot": (16, 34, 68), "glow": (12, 34, 52), "accent": (75, 185, 255), "gold": (255, 215, 70)},
        "intro_l1": "FAUCETPAY FAUCET LIST GUIDE",
        "intro_l2": "FILTER 100% HEALTH FAUCETS IN 3 STEPS",
        "outro_l1": "TRY THE FAUCETPAY DIRECTORY",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "Picking random crypto faucets wastes time on empty sites, so here is how I filter active ones inside FaucetPay, "
            "a micro-wallet built to receive small payouts without heavy gas fees. "
            "Step one: open the Earn menu and tap Faucets to load the public Faucet Directory. "
            "Step two: choose your preferred paying coin—here I selected Litecoin—and filter by category so you only see matching sites. "
            "Step three: before clicking Claim, check three live metrics on every card: seven-day total paid, users paid, and the green health percentage, aiming for high health scores like eighty-seven to one hundred percent. "
            "Check my official link in the description to explore it."
        ),
        "headers": [
            ("STEP 1 OF 3 • OPEN FAUCET DIRECTORY", "TAP EARN → SELECT FAUCETS"),
            ("STEP 2 OF 3 • PICK COIN & CATEGORY", "FILTER LITECOIN & VERIFIED SITES"),
            ("STEP 3 OF 3 • CHECK HEALTH & CLAIM", "LOOK FOR 85%–100% GREEN HEALTH"),
        ],
        "captions": [
            ("STEP 1: OPEN PUBLIC DIRECTORY", "BROWSE VERIFIED PARTNER FAUCETS"),
            ("STEP 2: SELECT YOUR PAYING COIN", "FILTERING LIVE LITECOIN FAUCETS"),
            ("CHECK 7-DAY PAID & USER RATINGS", "AVOID EMPTY 0% HEALTH SITES"),
            ("STEP 3: PICK 100% HEALTH & CLAIM!", "PAYOUTS CREDIT TO YOUR BALANCE"),
        ],
    },
    {
        "id": 3,
        "slug": "03_ptc_ads_safety_guide",
        "segments": [
            (65.0, 69.5, False),
            (69.5, 74.5, False),
            (74.5, 86.0, False),
            (86.0, 96.0, False),
        ],
        "voice": "en-US-BrianNeural",
        "broll": "fp-broll-ui-claim",
        "theme": {"bg_top": (18, 12, 34), "bg_bot": (36, 22, 62), "glow": (34, 18, 52), "accent": (175, 130, 255), "gold": (255, 220, 80)},
        "intro_l1": "FAUCETPAY PTC ADS TUTORIAL",
        "intro_l2": "HOW PAID-TO-CLICK & SAFETY WORK",
        "outro_l1": "EXPLORE FAUCETPAY PTC SECTION",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "Want to know how FaucetPay's Paid-to-Click section actually works and how to stay safe while using it? "
            "FaucetPay is a crypto micro-wallet where micro-rewards settle straight into your account. "
            "Step one: open the Earn tab and tap Paid-to-Click to see active USDT campaigns. "
            "Step two: read the built-in Caution banner first—never send money to advertised links or fall for unrealistic return promises. "
            "Step three: check each listing's exact timer—ranging from ten to thirty seconds—and its upfront USDT payout before tapping Watch. "
            "Once the countdown and quick captcha finish, the small USDT reward credits directly to your wallet. Official link is in the description."
        ),
        "headers": [
            ("STEP 1 OF 3 • OPEN PTC CAMPAIGNS", "TAP EARN → PAID-TO-CLICK"),
            ("STEP 2 OF 3 • FOLLOW SAFETY NOTICE", "CHECK BUILT-IN CAUTION BANNER"),
            ("STEP 3 OF 3 • CHECK TIMER & WATCH", "10s–30s ADS • UPFRONT USDT PAYOUT"),
        ],
        "captions": [
            ("STEP 1: OPEN PAID-TO-CLICK TAB", "70+ FRESH MICRO-AD CAMPAIGNS"),
            ("STEP 2: STAY SAFE WITH CAUTION BOX", "NEVER SEND MONEY TO AD LINKS"),
            ("COMPARE EXACT TIMERS & PAYOUTS", "CLEAR USDT REWARD SHOWN UPFRONT"),
            ("STEP 3: WATCH & SOLVE CAPTCHA!", "REWARD CREDITS RIGHT TO WALLET"),
        ],
    },
    {
        "id": 4,
        "slug": "04_safe_crypto_deposit",
        "segments": [
            (126.0, 130.5, False),
            (114.5, 117.8, True),
            (117.8, 121.2, True),
            (121.2, 124.5, True),
        ],
        "voice": "en-US-EmmaNeural",
        "broll": "fp-broll-ui-swap",
        "theme": {"bg_top": (22, 16, 10), "bg_bot": (44, 30, 14), "glow": (46, 32, 10), "accent": (255, 195, 65), "gold": (120, 245, 195)},
        "intro_l1": "SAFE FAUCETPAY DEPOSIT GUIDE",
        "intro_l2": "AVOID NETWORK ERRORS IN 3 STEPS",
        "outro_l1": "SET UP YOUR FAUCETPAY WALLET",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "Sending crypto on the wrong network can permanently lose your funds, so here is how I safely check deposit details on FaucetPay, "
            "a multi-coin micro-wallet for small everyday balances. "
            "Step one: open the Wallet tab and tap Deposit next to your chosen coin, like Litecoin. "
            "Step two: carefully read the yellow warning box—for Litecoin, send strictly on the LTC chain and never mix networks. "
            "Step three: verify the live deposit rules at the bottom before transferring. Here, Litecoin shows a tiny zero point zero zero zero zero zero one LTC minimum, just one confirmation, and zero platform deposit fee. "
            "Get started using my official link in the description."
        ),
        "headers": [
            ("STEP 1 OF 3 • OPEN DEPOSIT SCREEN", "WALLET → TAP DEPOSIT ON YOUR COIN"),
            ("STEP 2 OF 3 • CHECK NETWORK RULE", "MATCH EXACT CHAIN (LTC ONLY)"),
            ("STEP 3 OF 3 • VERIFY LIVE LIMITS", "1 CONFIRMATION • 0 DEPOSIT FEE"),
        ],
        "captions": [
            ("STEP 1: WALLET → TAP DEPOSIT", "PICK YOUR EXACT CRYPTOCURRENCY"),
            ("STEP 2: COPY ONLY VERIFIED ADDRESS", "NEVER MIX WRONG BLOCKCHAINS"),
            ("READ THE LTC-ONLY WARNING BOX", "PREVENTS PERMANENT FUND LOSS"),
            ("STEP 3: CHECK MIN & FEE RULES!", "0.000001 LTC MIN • 0 NETWORK FEE"),
        ],
    },
    {
        "id": 5,
        "slug": "05_wallet_payouts_swap_history",
        "segments": [
            (126.0, 131.5, False),
            (131.5, 137.5, False),
            (137.5, 143.0, False),
            (161.5, 170.5, False),
        ],
        "voice": "en-US-ChristopherNeural",
        "broll": "fp-broll-ui-balance",
        "theme": {"bg_top": (6, 22, 28), "bg_bot": (10, 46, 56), "glow": (8, 44, 48), "accent": (50, 230, 245), "gold": (255, 225, 70)},
        "intro_l1": "23-COIN WALLET & LEDGER TOUR",
        "intro_l2": "TRACK BALANCES, PAYOUTS & SWAPS",
        "outro_l1": "START WITH FAUCETPAY TODAY",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "Here is a quick tour of how I track my multi-coin wallet, payouts, and swap records inside FaucetPay, "
            "a crypto micro-wallet designed for small transactions across twenty-three coins. "
            "Step one: on the main Wallet screen, you get one-tap access to Deposit, Withdraw, Swap, and Send right above your individual coin balances like Litecoin, Polygon, Bitcoin, and BNB. "
            "Step two: scroll down to Recent Activity to audit every incoming reward and completed withdrawal in one transparent feed—including my recent Litecoin withdrawals and creator USDT payouts. "
            "Step three: open the Swap tab to view every past USDT-to-Litecoin conversion settled against internal liquidity with full amounts logged. "
            "Check my official link in the description."
        ),
        "headers": [
            ("STEP 1 OF 3 • 23-COIN WALLET HUB", "DEPOSIT, WITHDRAW, SWAP & SEND"),
            ("STEP 2 OF 3 • LIVE PAYOUT LEDGER", "AUDIT REAL WITHDRAWALS & CREDITS"),
            ("STEP 3 OF 3 • RECENT SWAP HISTORY", "INTERNAL LIQUIDITY • FULL LOGS"),
        ],
        "captions": [
            ("STEP 1: 23 COINS IN ONE WALLET", "ALL CORE ACTIONS AT THE TOP"),
            ("SCROLL LIVE COIN BALANCES", "LTC, POL, BTC, BNB & MORE"),
            ("STEP 2: VERIFIED RECENT ACTIVITY", "REAL WITHDRAWALS & USDT PAYOUTS"),
            ("STEP 3: FULL SWAP HISTORY LOG!", "EVERY USDT → LTC SWAP TRACKED"),
        ],
    },
]


def get_screen_recording():
    """Downloads the 164MB screen recording cleanly from Google Drive."""
    link = GDRIVE_SCREEN_LINK.strip()
    if not link.startswith("http"):
        raise RuntimeError("❌ Invalid GDRIVE_SCREEN_LINK!")

    print("☁️ Downloading original 164MB screen recording from Google Drive...")
    out_file = "screen_record.mp4"
    if os.path.exists(out_file):
        os.remove(out_file)

    match = re.search(r"/d/([a-zA-Z0-9_-]+)", link) or re.search(r"id=([a-zA-Z0-9_-]+)", link)
    file_id = match.group(1) if match else None

    try:
        import gdown
        if file_id:
            gdown.download(id=file_id, output=out_file, quiet=False)
        else:
            gdown.download(url=link, output=out_file, quiet=False, fuzzy=True)
    except Exception as exc:
        print(f"⚠️ Python gdown API fallback: {exc}")

    if not (os.path.exists(out_file) and os.path.getsize(out_file) > 5_000_000):
        target = file_id if file_id else link
        subprocess.run([sys.executable, "-m", "gdown", target, "-O", out_file], check=True)

    if os.path.exists(out_file) and os.path.getsize(out_file) > 5_000_000:
        size_mb = os.path.getsize(out_file) / (1024 * 1024)
        print(f"✅ Screen Recording Ready -> {out_file} ({size_mb:.1f} MB)")
        return out_file

    raise RuntimeError("❌ Google Drive download failed! Verify sharing is 'Anyone with the link -> Viewer'.")


def find_asset_file(filename_part):
    for folder in ("assets", "."):
        if not os.path.isdir(folder):
            continue
        for fname in sorted(os.listdir(folder)):
            if filename_part.lower() in fname.lower():
                fpath = os.path.join(folder, fname)
                if os.path.isfile(fpath):
                    return fpath
    return None


def get_video_info(video_path):
    cap = cv2.VideoCapture(video_path)
    ret, frame = cap.read()
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
    cap.release()
    raw_dur = (frame_count / fps) if (fps > 0 and frame_count > 0) else 171.6
    if not ret:
        return (0, 80, 1080, 2280), raw_dur
    fh, fw, _ = frame.shape
    if fh > fw:
        y1 = int(fh * 0.042)
        y2 = int(fh * 0.962)
        return (0, y1, fw, y2), raw_dur
    return (int(fw * 0.406), int(fh * 0.190), int(fw * 0.594), int(fh * 0.943)), raw_dur


def build_studio_base_and_mask(theme):
    y_grid, x_grid = np.mgrid[0:H, 0:W].astype(np.float32)
    t_r, t_g, t_b = theme["bg_top"]
    b_r, b_g, b_b = theme["bg_bot"]
    g_r, g_g, g_b = theme["glow"]
    ac_r, ac_g, ac_b = theme["accent"]

    bg = np.zeros((H, W, 3), dtype=np.float32)
    bg[:, :, 0] = t_r + (y_grid / H) * (b_r - t_r)
    bg[:, :, 1] = t_g + (y_grid / H) * (b_g - t_g)
    bg[:, :, 2] = t_b + (y_grid / H) * (b_b - t_b)

    dist_center = np.sqrt(((x_grid - W * 0.5) / 540.0) ** 2 + ((y_grid - H * 0.45) / 620.0) ** 2)
    glow = np.exp(-dist_center ** 2)
    bg[:, :, 0] += glow * g_r
    bg[:, :, 1] += glow * g_g
    bg[:, :, 2] += glow * g_b
    base_rgb = np.clip(bg, 0, 255).astype(np.uint8)

    bezel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(bezel)
    draw.rounded_rectangle(
        [PHONE_X - 16, PHONE_Y - 14, PHONE_X + PHONE_W + 16, PHONE_Y + PHONE_H + 18],
        radius=46, fill=(2, 10, 14, 212)
    )
    draw.rounded_rectangle(
        [PHONE_X - 7, PHONE_Y - 7, PHONE_X + PHONE_W + 7, PHONE_Y + PHONE_H + 7],
        radius=38, outline=(ac_r, ac_g, ac_b, 240), width=4
    )
    bezel_np = np.array(bezel)
    bezel_rgb = bezel_np[:, :, :3].astype(np.float32)
    bezel_alpha = (bezel_np[:, :, 3:4].astype(np.float32)) / 255.0

    mask_img = Image.new("L", (PHONE_W, PHONE_H), 0)
    ImageDraw.Draw(mask_img).rounded_rectangle([0, 0, PHONE_W - 1, PHONE_H - 1], radius=32, fill=255)
    screen_alpha = (np.array(mask_img).astype(np.float32) / 255.0)[:, :, None]
    return base_rgb, bezel_rgb, bezel_alpha, screen_alpha


def fit_font(draw, text, max_w, start_size):
    for sz in range(start_size, 18, -2):
        try:
            f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sz)
        except Exception:
            return ImageFont.load_default()
        bbox = draw.textbbox((0, 0), text, font=f)
        if (bbox[2] - bbox[0]) <= max_w:
            return f
    return ImageFont.load_default()


def generate_auto_voice(script_text, voice_name, work_dir):
    """Generates natural neural TTS voiceover with rate-limit backoff and gTTS fallback."""
    raw_mp3 = os.path.join(work_dir, "tts_raw.mp3")
    try:
        import edge_tts

        async def _run():
            comm = edge_tts.Communicate(script_text, voice_name, rate="+0%")
            await comm.save(raw_mp3)

        for attempt in range(3):
            try:
                asyncio.run(_run())
                if os.path.exists(raw_mp3) and os.path.getsize(raw_mp3) > 5000:
                    print(f"🎙️ Generated Neural Voice ({voice_name})")
                    return raw_mp3
            except Exception as exc:
                print(f"⚠️ edge-tts attempt {attempt + 1} failed: {exc}")
                time.sleep(2.0)
    except Exception as exc:
        print(f"⚠️ edge-tts import issue: {exc}")

    print("🎙️ Falling back to gTTS...")
    from gtts import gTTS
    gTTS(text=script_text, lang="en", slow=False).save(raw_mp3)
    return raw_mp3


def humanize_voice_for_review(voice_path, work_dir):
    raw_wav = os.path.join(work_dir, "voice_clean.wav")
    human_wav = os.path.join(work_dir, "voice_human.wav")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", voice_path,
        "-vn", "-ac", "2", "-ar", "44100",
        "-af", (
            "highpass=f=90,lowpass=f=11200,"
            "equalizer=f=220:t=q:w=1.1:g=1.8,"
            "equalizer=f=2700:t=q:w=1.2:g=1.9,"
            "aecho=0.8:0.88:18:0.07,"
            "acompressor=threshold=-19dB:ratio=2.3:attack=12:release=160,alimiter=limit=0.95"
        ),
        raw_wav
    ], check=True)
    probe = AudioFileClip(raw_wav)
    dur = probe.duration
    probe.close()
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", raw_wav,
        "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.0055:duration={dur + 0.2}",
        "-filter_complex",
        f"[0:a]afade=t=out:st={max(0.5, dur - 0.25)}:d=0.25[v];"
        f"[1:a]highpass=f=110,lowpass=f=2200[air];"
        f"[v][air]amix=inputs=2:duration=first:weights=1 0.22",
        human_wav
    ], check=True)
    return AudioFileClip(human_wav)


def load_alpha_webm_clip(webm_path, prefix, target_w, target_h, target_dur, work_dir, to_close):
    if not webm_path or not os.path.exists(webm_path):
        return None
    rgb_out = os.path.join(work_dir, f"alpha_{prefix}_rgb.mp4")
    msk_out = os.path.join(work_dir, f"alpha_{prefix}_msk.mp4")

    cap = cv2.VideoCapture(webm_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    fc = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 90.0
    cap.release()
    src_dur = max(0.5, fc / fps)
    pts_factor = target_dur / src_dur

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-c:v", "libvpx-vp9", "-i", webm_path,
        "-filter_complex",
        f"[0:v]setpts={pts_factor:.6f}*PTS,fps=30,scale={target_w}:{target_h}:flags=lanczos,format=rgba,split[c][a];"
        f"[a]alphaextract[m]",
        "-map", "[c]", "-t", f"{target_dur:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-an", rgb_out,
        "-map", "[m]", "-t", f"{target_dur:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-an", msk_out
    ], check=True)

    c_clip = VideoFileClip(rgb_out).without_audio().set_fps(30).set_duration(target_dur)
    m_clip = VideoFileClip(msk_out).without_audio().to_mask().set_fps(30).set_duration(target_dur)
    to_close.extend([c_clip, m_clip])
    return c_clip.set_mask(m_clip)


def make_greenscreen_sticker(mp4_path, size_px, start_t, duration, pos, to_close):
    if not mp4_path or not os.path.exists(mp4_path):
        return None
    raw = VideoFileClip(mp4_path).without_audio().resize((size_px, size_px)).set_fps(30)
    to_close.append(raw)
    src_dur = max(0.5, raw.duration)

    def key_rgb(get_frame, t):
        return get_frame(t % src_dur)

    def key_mask(get_frame, t):
        frame = get_frame(t % src_dur)
        hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)
        green = (hsv[:, :, 0] >= 35) & (hsv[:, :, 0] <= 90) & (hsv[:, :, 1] >= 55) & (hsv[:, :, 2] >= 55)
        alpha = np.where(green, 0.0, 1.0).astype(np.float32)
        return cv2.GaussianBlur(alpha, (3, 3), 0)

    rgb_clip = raw.fl(key_rgb).set_duration(duration)
    msk_clip = VideoClip(lambda t: key_mask(raw.get_frame, t), ismask=True, duration=duration).set_fps(30)
    return rgb_clip.set_mask(msk_clip).set_start(start_t).set_position(pos)


def prepare_broll_backdrop_reader(broll_path, total_dur, work_dir, to_close):
    if not broll_path or not os.path.exists(broll_path):
        return None
    broll_bg_path = os.path.join(work_dir, "broll_bg.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-stream_loop", "-1", "-i", broll_path,
        "-t", f"{total_dur:.2f}",
        "-vf", f"fps=30,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=24:4,eq=brightness=-0.30:saturation=0.55",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-an",
        broll_bg_path
    ], check=True)
    clip = VideoFileClip(broll_bg_path).without_audio().set_fps(30)
    to_close.append(clip)
    return clip


def prepare_crystal_phone_clip(screen_path, seg_idx, start_t, end_t, blur_deposit, raw_dur, crop_box, target_dur, stage_offset_t, broll_clip, stage_pack, work_dir, to_close):
    base_rgb, bezel_rgb, bezel_alpha, screen_alpha = stage_pack
    safe_start = min(max(0.0, start_t), max(0.0, raw_dur - 1.5))
    safe_end = min(max(safe_start + 1.0, end_t), raw_dur - 0.05)
    src_dur = max(1.0, safe_end - safe_start)
    pts_factor = min(2.2, max(0.65, target_dur / src_dur))

    x1, y1, x2, y2 = crop_box
    cw = max(2, (x2 - x1) // 2 * 2)
    ch = max(2, (y2 - y1) // 2 * 2)

    seg_file = os.path.join(work_dir, f"seg_{seg_idx}.mp4")
    vf = (
        f"setpts={pts_factor:.6f}*PTS,fps=30,"
        f"crop={cw}:{ch}:{x1}:{y1},"
        f"scale={PHONE_W}:{PHONE_H}:flags=lanczos,"
        f"unsharp=3:3:0.52:3:3:0.0,eq=contrast=1.03:brightness=0.01"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-ss", f"{safe_start:.3f}", "-t", f"{src_dur:.3f}", "-i", screen_path,
        "-vf", vf, "-r", "30",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", "-an",
        seg_file
    ], check=True)

    sub = VideoFileClip(seg_file).without_audio().set_fps(30)
    to_close.append(sub)
    sub_dur = max(0.5, sub.duration)

    def composite_on_stage(get_frame, t):
        safe_t = min(t, max(0.0, sub_dur - 0.05))
        screen = get_frame(safe_t)
        if screen.shape[0] != PHONE_H or screen.shape[1] != PHONE_W:
            screen = cv2.resize(screen, (PHONE_W, PHONE_H), interpolation=cv2.INTER_LANCZOS4)

        # ডিপোজিট স্ক্রিনের QR কোড ও LTC অ্যাড্রেসে ডাবল ফ্রস্টেড প্রাইভেসি ব্লার
        if blur_deposit:
            screen = screen.copy()
            by1, by2 = int(PHONE_H * 0.325), int(PHONE_H * 0.505)
            bx1, bx2 = int(PHONE_W * 0.08), int(PHONE_W * 0.92)
            patch = screen[by1:by2, bx1:bx2]
            small = cv2.resize(patch, (16, 8), interpolation=cv2.INTER_AREA)
            frosted = cv2.resize(small, (bx2 - bx1, by2 - by1), interpolation=cv2.INTER_LINEAR)
            screen[by1:by2, bx1:bx2] = cv2.GaussianBlur(frosted, (45, 45), 0)

        canvas_f = base_rgb.astype(np.float32)
        if broll_clip is not None:
            bt = min(stage_offset_t + t, max(0.0, broll_clip.duration - 0.05))
            bframe = broll_clip.get_frame(bt).astype(np.float32)
            canvas_f = canvas_f * 0.85 + bframe * 0.15
        canvas_f = bezel_rgb * bezel_alpha + canvas_f * (1.0 - bezel_alpha)
        canvas = np.clip(canvas_f, 0, 255).astype(np.uint8)
        roi = canvas[PHONE_Y:PHONE_Y + PHONE_H, PHONE_X:PHONE_X + PHONE_W].astype(np.float32)
        blended = screen.astype(np.float32) * screen_alpha + roi * (1.0 - screen_alpha)
        canvas[PHONE_Y:PHONE_Y + PHONE_H, PHONE_X:PHONE_X + PHONE_W] = blended.astype(np.uint8)
        return canvas

    return sub.fl(composite_on_stage).set_duration(target_dur)


def build_animated_stream_card(stream_webm_path, logo_path, prefix, duration, l1, l2, base_rgb, theme, work_dir, to_close):
    base_bg = ImageClip(base_rgb.copy()).set_duration(duration).set_fps(30)
    card_layers = [base_bg]
    anim_overlay = load_alpha_webm_clip(stream_webm_path, prefix, W, H, duration, work_dir, to_close)
    if anim_overlay is not None:
        card_layers.append(anim_overlay.set_position((0, 0)))
    elif logo_path and os.path.exists(logo_path):
        card_layers.append(ImageClip(logo_path).resize(width=620).set_duration(duration).set_position(("center", 680)))

    pill_w, pill_h = 900, 128
    p_img = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(p_img)
    ac = theme["accent"]
    gd = theme["gold"]
    draw.rounded_rectangle([4, 4, pill_w - 4, pill_h - 4], radius=30, fill=(4, 18, 24, 240), outline=(ac[0], ac[1], ac[2], 255), width=4)
    f1 = fit_font(draw, l1, pill_w - 70, 36)
    f2 = fit_font(draw, l2, pill_w - 70, 30)
    b1 = draw.textbbox((0, 0), l1, font=f1)
    b2 = draw.textbbox((0, 0), l2, font=f2)
    draw.text(((pill_w - (b1[2] - b1[0])) // 2, 20), l1, font=f1, fill=(255, 255, 255, 255))
    draw.text(((pill_w - (b2[2] - b2[0])) // 2, 70), l2, font=f2, fill=(gd[0], gd[1], gd[2], 255))
    card_layers.append(ImageClip(np.array(p_img)).set_duration(duration).set_position(((W - pill_w) // 2, 1460)))
    return CompositeVideoClip(card_layers, size=(W, H)).set_duration(duration).set_fps(30)


def make_step_header(step_tag, bot_text, start_t, duration, theme):
    bw, bh = 880, 114
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    gd = theme["gold"]
    draw.rounded_rectangle([4, 4, bw - 4, bh - 4], radius=28, fill=(5, 22, 30, 246), outline=(gd[0], gd[1], gd[2], 255), width=4)
    avail_w = bw - 90
    f_top = fit_font(draw, step_tag, avail_w, 27)
    f_bot = fit_font(draw, bot_text, avail_w, 33)
    b1 = draw.textbbox((0, 0), step_tag, font=f_top)
    b2 = draw.textbbox((0, 0), bot_text, font=f_bot)
    draw.text(((bw - (b1[2] - b1[0])) // 2, 17), step_tag, font=f_top, fill=(gd[0], gd[1], gd[2], 255))
    draw.text(((bw - (b2[2] - b2[0])) // 2, 55), bot_text, font=f_bot, fill=(255, 255, 255, 255))
    return ImageClip(np.array(img)).set_start(start_t).set_duration(duration).set_position(((W - bw) // 2, 88))


def make_punch_caption(line1, line2, start_t, duration, theme):
    canvas_w, canvas_h = 980, 210
    img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ac = theme["accent"]
    gd = theme["gold"]
    font1 = fit_font(draw, line1, canvas_w - 120, 33)
    font2 = fit_font(draw, line2, canvas_w - 120, 38)
    b1 = draw.textbbox((0, 0), line1, font=font1)
    b2 = draw.textbbox((0, 0), line2, font=font2)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
    w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
    box_w = min(canvas_w - 20, max(w1, w2) + 96)
    box_h = h1 + h2 + 52
    bx, by = (canvas_w - box_w) // 2, (canvas_h - box_h) // 2
    draw.rounded_rectangle([bx, by, bx + box_w, by + box_h], radius=26, fill=(4, 16, 22, 246), outline=(ac[0], ac[1], ac[2], 255), width=4)
    x1, y1 = (canvas_w - w1) // 2, by + 16
    draw.text((x1 + 2, y1 + 2), line1, font=font1, fill=(0, 0, 0, 255))
    draw.text((x1, y1), line1, font=font1, fill=(238, 250, 255, 255))
    x2, y2 = (canvas_w - w2) // 2, y1 + h1 + 12
    draw.text((x2 + 3, y2 + 3), line2, font=font2, fill=(0, 0, 0, 255))
    draw.text((x2, y2), line2, font=font2, fill=(gd[0], gd[1], gd[2], 255))
    return ImageClip(np.array(img)).set_start(start_t).set_duration(duration).set_position(((W - canvas_w) // 2, 1485))


def make_top_progress_bar(total_duration, theme):
    bar_h = 12
    ac = theme["accent"]
    gd = theme["gold"]
    def make_frame(t):
        frame = np.zeros((bar_h, W, 3), dtype=np.uint8)
        frame[:, :] = [8, 20, 28]
        fill_w = int(np.clip(t / total_duration, 0.0, 1.0) * W)
        if fill_w > 0:
            x_grad = np.linspace(0, 1, fill_w)
            frame[:, :fill_w, 0] = np.clip(ac[0] + x_grad * (gd[0] - ac[0]), 0, 255).astype(np.uint8)
            frame[:, :fill_w, 1] = np.clip(ac[1] + x_grad * (gd[1] - ac[1]), 0, 255).astype(np.uint8)
            frame[:, :fill_w, 2] = np.clip(ac[2] + x_grad * (gd[2] - ac[2]), 0, 255).astype(np.uint8)
        return frame
    return VideoClip(make_frame, duration=total_duration).set_fps(30).set_position((0, 0))


def build_smooth_fintech_bed(duration, vid_idx, work_dir, to_close):
    bed_wav = os.path.join(work_dir, "bg_pulse.wav")
    f1 = 146.83 + (vid_idx - 1) * 9.0
    f2 = f1 * 1.5
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-i", f"sine=frequency={f1:.2f}:sample_rate=44100:duration={duration}",
        "-f", "lavfi", "-i", f"sine=frequency={f2:.2f}:sample_rate=44100:duration={duration}",
        "-filter_complex",
        "[0:a]tremolo=f=1.5:d=0.35,lowpass=f=280,volume=0.07[a0];"
        "[1:a]tremolo=f=3.0:d=0.40,lowpass=f=360,volume=0.04[a1];"
        f"[a0][a1]amix=inputs=2:duration=first,afade=t=in:st=0:d=0.8,afade=t=out:st={duration - 2.3}:d=2.3",
        bed_wav
    ], check=True)
    clip = AudioFileClip(bed_wav).volumex(0.22)
    to_close.append(clip)
    return clip


def render_single_video(cfg, screen_path, crop_box, raw_dur, assets):
    vid = cfg["id"]
    print(f"\n🚀 Rendering Video #{vid}/5: {cfg['slug']} (Voice: {cfg['voice']})")
    work_dir = f"tmp_v{vid}"
    os.makedirs(work_dir, exist_ok=True)
    to_close = []

    try:
        raw_voice = generate_auto_voice(cfg["script"], cfg["voice"], work_dir)
        voice = humanize_voice_for_review(raw_voice, work_dir)
        to_close.append(voice)
        total_dur = max(44.0, round(voice.duration + 3.4, 2))

        theme = cfg["theme"]
        stage_pack = build_studio_base_and_mask(theme)
        base_rgb = stage_pack[0]

        broll_path = find_asset_file(cfg["broll"]) or find_asset_file("fp-broll-")
        broll_clip = prepare_broll_backdrop_reader(broll_path, total_dur, work_dir, to_close)

        intro_dur, outro_dur = 2.0, 2.6
        body_dur = total_dur - intro_dur - outro_dur
        d1, d2, d3, d4 = body_dur * 0.25, body_dur * 0.26, body_dur * 0.25, body_dur * 0.24
        durs = [d1, d2, d3, d4]
        offsets = [intro_dur, intro_dur + d1, intro_dur + d1 + d2, intro_dur + d1 + d2 + d3]

        c_intro = build_animated_stream_card(assets["intro"], assets["logo"], "intro", intro_dur, cfg["intro_l1"], cfg["intro_l2"], base_rgb, theme, work_dir, to_close)
        body_clips = []
        for idx, ((st_s, en_s, do_blur), seg_dur, off_t) in enumerate(zip(cfg["segments"], durs, offsets), start=1):
            body_clips.append(
                prepare_crystal_phone_clip(
                    screen_path, idx, st_s, en_s, do_blur, raw_dur, crop_box, seg_dur, off_t, broll_clip, stage_pack, work_dir, to_close
                )
            )
        c_outro = build_animated_stream_card(assets["outro"], assets["logo"], "outro", outro_dur, cfg["outro_l1"], cfg["outro_l2"], base_rgb, theme, work_dir, to_close)

        base_timeline = concatenate_videoclips([c_intro, *body_clips, c_outro], method="compose").set_duration(total_dur)
        layers = [base_timeline]

        if assets["logo"]:
            layers.append(ImageClip(assets["logo"]).resize(width=210).set_start(intro_dur).set_duration(body_dur).set_position((W - 255, 24)))

        t_s1 = intro_dur
        t_s2 = intro_dur + d1
        t_s3 = intro_dur + d1 + d2 + d3

        spin_pos = (38, 232) if vid % 2 == 1 else (W - 166, 232)
        claim_pos = (W - 238, 228) if vid % 2 == 1 else (30, 228)

        spin_clip = make_greenscreen_sticker(assets["spin"], 126, t_s1 + 0.3, 2.5, spin_pos, to_close)
        if spin_clip is not None:
            layers.append(spin_clip)

        claim_clip = make_greenscreen_sticker(assets["claim"], 210, t_s3 + 0.1, min(2.5, d4), claim_pos, to_close)
        if claim_clip is not None:
            layers.append(claim_clip)

        lp = load_alpha_webm_clip(assets["logo_pop"], "logopop", 210, 210, min(2.4, outro_dur), work_dir, to_close)
        if lp is not None:
            layers.append(lp.set_start(total_dur - outro_dur + 0.1).set_position(((W - 210) // 2, 1210)))

        h1, h2, h3 = cfg["headers"]
        layers.append(make_step_header(h1[0], h1[1], t_s1, d1, theme))
        layers.append(make_step_header(h2[0], h2[1], t_s2, d2 + d3, theme))
        layers.append(make_step_header(h3[0], h3[1], t_s3, d4, theme))

        cap_times = [(t_s1, d1), (t_s2, d2), (t_s2 + d2, d3), (t_s3, d4)]
        for (l1, l2), (st, dur) in zip(cfg["captions"], cap_times):
            layers.append(make_punch_caption(l1, l2, st, dur, theme))

        layers.append(make_top_progress_bar(total_dur, theme))
        final_video = CompositeVideoClip(layers, size=(W, H)).set_duration(total_dur)

        bed = build_smooth_fintech_bed(total_dur, vid, work_dir, to_close)
        audio_tracks = [voice.set_start(0.55).volumex(1.25), bed]

        if assets["sonic"]:
            a_in = AudioFileClip(assets["sonic"]).set_start(0.0).volumex(0.50)
            a_out = AudioFileClip(assets["sonic"]).set_start(max(0.0, total_dur - outro_dur)).volumex(0.42)
            audio_tracks.extend([a_in, a_out])
            to_close.extend([a_in, a_out])
        if assets["drop"]:
            a_drop = AudioFileClip(assets["drop"]).set_start(t_s2).volumex(0.45)
            audio_tracks.append(a_drop)
            to_close.append(a_drop)
        if assets["cascade"]:
            a_cas = AudioFileClip(assets["cascade"]).set_start(t_s3 + 0.15).volumex(0.62)
            audio_tracks.append(a_cas)
            to_close.append(a_cas)

        final_audio = CompositeAudioClip(audio_tracks).set_duration(total_dur)
        final_video = final_video.set_audio(final_audio)

        os.makedirs(OUTPUT_DIR, exist_ok=True)
        out_path = os.path.join(OUTPUT_DIR, f"{cfg['slug']}.mp4")
        final_video.write_videofile(
            out_path,
            fps=30,
            codec="libx264",
            audio_codec="aac",
            preset="fast",
            bitrate="12000k",
            threads=4,
            ffmpeg_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        )
        final_video.close()
        final_audio.close()
        print(f"✨ Done -> {out_path}")
    finally:
        for c in to_close:
            try:
                c.close()
            except Exception:
                pass
        shutil.rmtree(work_dir, ignore_errors=True)
        gc.collect()


def build_all_five():
    screen_path = get_screen_recording()
    crop_box, raw_dur = get_video_info(screen_path)
    print(f"📱 Loaded Original Video ({raw_dur:.1f}s) -> Slicing into 5 frame-accurate tutorials...")

    assets = {
        "intro": find_asset_file("fp-stream-intro-4s-alpha"),
        "outro": find_asset_file("fp-stream-outro-5s-alpha"),
        "logo": find_asset_file("fp-logo-full-on-dark"),
        "spin": find_asset_file("fp-edit-sticker-mark-spin"),
        "claim": find_asset_file("fp-edit-sticker-claim-pop"),
        "logo_pop": find_asset_file("fp-edit-sticker-logo-pop"),
        "sonic": find_asset_file("fp-audio-sonic-logo"),
        "drop": find_asset_file("fp-audio-sfx-coin-drop"),
        "cascade": find_asset_file("fp-audio-sfx-coin-drip-cascade"),
    }
    for cfg in VIDEO_CONFIGS:
        render_single_video(cfg, screen_path, crop_box, raw_dur, assets)
        time.sleep(1.5)
    print("\n🎉 All 5 unique tutorials are ready in outputs/")


if __name__ == "__main__":
    build_all_five()
