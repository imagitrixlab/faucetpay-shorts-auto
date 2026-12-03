import asyncio
import gc
import os
import random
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
PHONE_Y = 224

# ব্যাচ ৩ (ভিডিও ১১–১৫): ক্রস-সেকশন রিমিক্স, ৫টি নতুন ভয়েস, স্লো ডায়নামিক মোশন, নতুন থিম ও ১০০% প্রাইভেসি সেফটি
VIDEO_CONFIGS = [
    {
        "id": 11,
        "slug": "11_faucetpay_beginner_daily_roadmap",
        "zoom": 1.08,
        "segments": [
            (1.0, 8.5, False),
            (10.0, 18.5, False),
            (22.5, 31.0, False),
            (128.5, 137.0, False),
        ],
        "voice": "en-CA-LiamNeural",
        "broll": "fp-broll-ui-balance",
        "theme": {"bg_top": (12, 24, 18), "bg_bot": (22, 50, 38), "glow": (18, 48, 36), "accent": (70, 245, 190), "gold": (255, 220, 75)},
        "intro_l1": "FAUCETPAY BEGINNER ROADMAP",
        "intro_l2": "MY SIMPLE 3-STEP DAILY ROUTINE",
        "outro_l1": "START YOUR FAUCETPAY ROUTINE",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "If you just opened a FaucetPay account and feel overwhelmed by all the tabs, here is the simple three-step routine I actually follow. "
            "FaucetPay is a crypto micro-wallet that bundles twenty-plus coins and hundreds of verified partner sites in one place. "
            "First, start on the Earn Hub so you can see the main options—Faucets, Paid-to-Click, and Crypto Staking—without getting lost. "
            "Second, jump into the Faucet Directory and filter by your favorite coin instead of clicking random links. "
            "Third, finish on the Wallet screen to verify your micro-rewards landed cleanly in your balance. "
            "If you want to try this setup, my official link is in the description."
        ),
        "headers": [
            ("STEP 1 OF 3 • START ON EARN HUB", "OVERVIEW OF CORE MICRO-EARN TOOLS"),
            ("STEP 2 OF 3 • FILTER THE DIRECTORY", "PICK ONE COIN & VERIFIED PARTNERS"),
            ("STEP 3 OF 3 • CHECK YOUR WALLET", "CONFIRM INSTANT BALANCE CREDITS"),
        ],
        "captions": [
            ("STEP 1: KEEP YOUR ROUTINE SIMPLE", "ONE MICRO-WALLET FOR 20+ COINS"),
            ("EXPLORE EARN TAB OPTIONS FIRST", "FAUCETS, PTC ADS & STAKING HUB"),
            ("STEP 2: FILTER BY YOUR COIN", "SKIP RANDOM UNVERIFIED LINKS"),
            ("STEP 3: TRACK LIVE CREDITS!", "ALL BALANCES IN ONE DASHBOARD"),
        ],
    },
    {
        "id": 12,
        "slug": "12_crypto_staking_options_walkthrough",
        "zoom": 1.09,
        "segments": [
            (9.5, 15.6, False),
            (103.5, 109.8, False),
            (15.6, 19.4, False),
            (129.0, 136.0, False),
        ],
        "voice": "en-AU-NatashaNeural",
        "broll": "fp-broll-ui-swap",
        "theme": {"bg_top": (24, 12, 34), "bg_bot": (48, 22, 66), "glow": (42, 18, 60), "accent": (235, 115, 255), "gold": (255, 225, 85)},
        "intro_l1": "FAUCETPAY STAKING WALKTHROUGH",
        "intro_l2": "POOLED, NATIVE & LIQUIDITY TABS",
        "outro_l1": "EXPLORE FAUCETPAY STAKING HUB",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "Most people only know FaucetPay for small faucet claims, so they completely miss the Flagship Crypto Staking section inside the Earn tab. "
            "Here is how I navigate it inside my FaucetPay micro-wallet. "
            "First, tap Earn and open Crypto Staking right at the top to view the live staking overview and current rates. "
            "Second, compare the three product categories shown—Pooled, Native, and Liquidity—so you understand how each option works before locking any coins. "
            "Third, head back to your Wallet tab to check which supported coins you already hold before deciding anything. "
            "Always read the terms carefully, and check my official link in the description to explore it."
        ),
        "headers": [
            ("STEP 1 OF 3 • OPEN STAKING TAB", "TAP EARN → CRYPTO STAKING"),
            ("STEP 2 OF 3 • COMPARE 3 OPTIONS", "POOLED • NATIVE • LIQUIDITY"),
            ("STEP 3 OF 3 • CHECK WALLET COINS", "VERIFY HOLDINGS BEFORE STAKING"),
        ],
        "captions": [
            ("STEP 1: BUILT-IN STAKING SECTION", "RIGHT INSIDE THE EARN MENU"),
            ("CHECK LIVE OVERVIEW & RATES", "TRANSPARENT TERMS SHOWN UPFRONT"),
            ("STEP 2: THREE STAKING CATEGORIES", "POOLED, NATIVE & LIQUIDITY POOLS"),
            ("STEP 3: REVIEW YOUR WALLET!", "CHECK SUPPORTED COINS FIRST"),
        ],
    },
    {
        "id": 13,
        "slug": "13_faucet_7day_payout_volume_filter",
        "zoom": 1.10,
        "segments": [
            (25.5, 34.0, False),
            (35.0, 43.5, False),
            (43.5, 51.5, False),
            (51.5, 57.8, False),
        ],
        "voice": "en-US-GuyNeural",
        "broll": "fp-broll-ui-claim",
        "theme": {"bg_top": (10, 18, 34), "bg_bot": (18, 38, 70), "glow": (14, 42, 66), "accent": (65, 205, 255), "gold": (255, 210, 65)},
        "intro_l1": "7-DAY PAYOUT VOLUME CHECK",
        "intro_l2": "SPOT REAL PAYING FAUCETS FAST",
        "outro_l1": "FILTER ACTIVE FAUCETS NOW",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "A flashy faucet claim button means nothing if the site is not actually paying users this week. "
            "That is why I always check two real numbers inside the FaucetPay micro-wallet directory before opening any site. "
            "First, filter the Faucet Directory by your target coin, like Litecoin here, so every listing matches your wallet. "
            "Second, look closely at the seven-day total paid and users paid counts—those numbers prove real payouts are flowing right now. "
            "Third, pair strong seven-day volume with an eighty-seven to one hundred percent green health score before clicking Claim. "
            "You can test this filter using my official link in the description."
        ),
        "headers": [
            ("STEP 1 OF 3 • PICK TARGET COIN", "FILTER PUBLIC DIRECTORY BY LTC"),
            ("STEP 2 OF 3 • CHECK 7-DAY VOLUME", "VERIFY REAL PAYOUTS & USERS PAID"),
            ("STEP 3 OF 3 • MATCH GREEN HEALTH", "COMBINE HIGH VOLUME + 87–100%"),
        ],
        "captions": [
            ("STEP 1: FILTER BY PAYING COIN", "MATCHES YOUR MICRO-WALLET"),
            ("STEP 2: CHECK 7-DAY TOTAL PAID", "PROVES ACTIVE WEEKLY PAYOUTS"),
            ("LOOK AT ACTIVE USERS PAID", "REAL COMMUNITY VERIFICATION"),
            ("STEP 3: PICK HIGH HEALTH & CLAIM!", "SKIP EMPTY LOW-VOLUME SITES"),
        ],
    },
    {
        "id": 14,
        "slug": "14_one_confirmation_micro_deposit_guide",
        "zoom": 1.07,
        "segments": [
            (128.5, 132.5, False),
            (114.8, 118.2, True),
            (118.2, 121.4, True),
            (121.4, 124.5, True),
        ],
        "voice": "en-CA-ClaraNeural",
        "broll": "fp-broll-ui-swap",
        "theme": {"bg_top": (28, 14, 10), "bg_bot": (54, 28, 18), "glow": (52, 26, 14), "accent": (255, 155, 75), "gold": (125, 245, 200)},
        "intro_l1": "1-CONFIRMATION DEPOSIT CHECK",
        "intro_l2": "HOW MICRO-DEPOSITS SETTLE SAFELY",
        "outro_l1": "CHECK DEPOSIT SPECS ON FAUCETPAY",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "Normal crypto exchanges often block tiny transfers with high minimums, which is why I check deposit specs inside FaucetPay before moving small balances. "
            "FaucetPay is a micro-wallet designed specifically to handle micro-amounts cleanly. "
            "First, go to your Wallet tab and tap Deposit next to your chosen coin, like Litecoin. "
            "Second, always read the yellow warning box—send strictly on the native LTC blockchain so your transfer never gets lost. "
            "Third, verify the bottom rules: Litecoin accepts a tiny zero point zero zero zero zero zero one LTC minimum with just one confirmation and zero platform deposit fee. "
            "Check my official link in the description to get started."
        ),
        "headers": [
            ("STEP 1 OF 3 • OPEN COIN DEPOSIT", "WALLET TAB → TAP DEPOSIT"),
            ("STEP 2 OF 3 • MATCH EXACT CHAIN", "NATIVE LTC BLOCKCHAIN ONLY"),
            ("STEP 3 OF 3 • CHECK MICRO LIMITS", "0.000001 LTC • 1 CONFIRMATION"),
        ],
        "captions": [
            ("STEP 1: BUILT FOR MICRO-BALANCES", "LOW MINIMUMS VS BIG EXCHANGES"),
            ("STEP 2: READ THE YELLOW WARNING", "NEVER SEND ON WRONG NETWORKS"),
            ("FAST 1-CONFIRMATION SETTLEMENT", "NO LONG WAITING TIMES"),
            ("STEP 3: 0 PLATFORM DEPOSIT FEE!", "VERIFY ALL SPECS UPFRONT"),
        ],
    },
    {
        "id": 15,
        "slug": "15_combine_small_rewards_via_coin_swap",
        "zoom": 1.08,
        "segments": [
            (68.0, 76.5, False),
            (132.5, 141.5, False),
            (150.0, 160.5, False),
            (160.5, 170.5, False),
        ],
        "voice": "en-GB-ThomasNeural",
        "broll": "fp-broll-ui-balance",
        "theme": {"bg_top": (8, 22, 26), "bg_bot": (16, 46, 52), "glow": (12, 46, 50), "accent": (85, 240, 235), "gold": (255, 220, 70)},
        "intro_l1": "CONSOLIDATE TINY BALANCES",
        "intro_l2": "EARN USDT → SWAP TO ONE COIN",
        "outro_l1": "TRY FAUCETPAY COIN SWAP",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "When you collect tiny rewards across Paid-to-Click ads and multiple faucets, your balance ends up scattered across several coins. "
            "Here is how I consolidate everything into one coin inside FaucetPay's micro-wallet without paying external exchange gas fees. "
            "First, collect small USDT or faucet credits that settle directly into your Wallet dashboard. "
            "Second, open the built-in Swap tab to convert coins like USDT straight into Litecoin against internal liquidity, checking the live rate upfront. "
            "Third, scroll down to Recent Swaps where every completed conversion is logged transparently with exact amounts. "
            "Try it yourself using my official link in the description."
        ),
        "headers": [
            ("STEP 1 OF 3 • COLLECT MICRO-REWARDS", "USDT & FAUCETS LAND IN ONE WALLET"),
            ("STEP 2 OF 3 • USE BUILT-IN SWAP", "CONVERT USDT → LTC INTERNALLY"),
            ("STEP 3 OF 3 • AUDIT SWAP LEDGER", "EVERY CONVERSION LOGGED LIVE"),
        ],
        "captions": [
            ("STEP 1: STOP SCATTERED BALANCES", "ALL MICRO-REWARDS IN ONE PLACE"),
            ("CHECK LIVE COIN ROWS FIRST", "SPOT SMALL BALANCES TO COMBINE"),
            ("STEP 2: INSTANT INTERNAL SWAP", "NO EXTERNAL EXCHANGE GAS FEES"),
            ("STEP 3: TRANSPARENT SWAP LOG!", "TRACK EVERY USDT → LTC RECORD"),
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

    dist_center = np.sqrt(((x_grid - W * 0.5) / 520.0) ** 2 + ((y_grid - H * 0.44) / 600.0) ** 2)
    glow = np.exp(-dist_center ** 2)
    bg[:, :, 0] += glow * g_r
    bg[:, :, 1] += glow * g_g
    bg[:, :, 2] += glow * g_b
    base_rgb = np.clip(bg, 0, 255).astype(np.uint8)

    bezel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(bezel)
    draw.rounded_rectangle(
        [PHONE_X - 18, PHONE_Y - 16, PHONE_X + PHONE_W + 18, PHONE_Y + PHONE_H + 20],
        radius=48, fill=(2, 10, 14, 218)
    )
    draw.rounded_rectangle(
        [PHONE_X - 8, PHONE_Y - 8, PHONE_X + PHONE_W + 8, PHONE_Y + PHONE_H + 8],
        radius=40, outline=(ac_r, ac_g, ac_b, 245), width=5
    )
    bezel_np = np.array(bezel)
    bezel_rgb = bezel_np[:, :, :3].astype(np.float32)
    bezel_alpha = (bezel_np[:, :, 3:4].astype(np.float32)) / 255.0

    mask_img = Image.new("L", (PHONE_W, PHONE_H), 0)
    ImageDraw.Draw(mask_img).rounded_rectangle([0, 0, PHONE_W - 1, PHONE_H - 1], radius=34, fill=255)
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
    """Generates natural sentence-by-sentence neural voice with micro speed/pitch variation and breathing pauses."""
    final_raw = os.path.join(work_dir, "tts_raw.wav")
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', script_text.strip()) if s.strip()]

    try:
        import edge_tts

        async def _gen_chunk(text, out_mp3, rate_str, pitch_str):
            comm = edge_tts.Communicate(text, voice_name, rate=rate_str, pitch=pitch_str)
            await comm.save(out_mp3)

        chunk_files = []
        rng = random.Random(hash(voice_name) & 0xFFFFFFFF)

        for idx, sent in enumerate(sentences):
            c_mp3 = os.path.join(work_dir, f"chunk_{idx}.mp3")
            c_wav = os.path.join(work_dir, f"chunk_{idx}.wav")
            rate_val = rng.choice(["-3%", "-1%", "+0%", "+2%", "+3%"])
            pitch_val = rng.choice(["-2Hz", "-1Hz", "+0Hz", "+1Hz", "+2Hz"])

            for attempt in range(3):
                try:
                    asyncio.run(_gen_chunk(sent, c_mp3, rate_val, pitch_val))
                    if os.path.exists(c_mp3) and os.path.getsize(c_mp3) > 1000:
                        break
                except Exception as exc:
                    print(f"⚠️ edge-tts chunk {idx} attempt {attempt + 1} failed: {exc}")
                    time.sleep(1.5)

            pad_ms = rng.randint(150, 260)
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error", "-i", c_mp3,
                "-ac", "2", "-ar", "44100",
                "-af", f"silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,apad=pad_dur={pad_ms / 1000.0:.3f}",
                c_wav
            ], check=True)
            chunk_files.append(c_wav)

        list_file = os.path.join(work_dir, "chunks.txt")
        with open(list_file, "w", encoding="utf-8") as f:
            for cf in chunk_files:
                f.write(f"file '{os.path.abspath(cf)}'\n")

        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", list_file,
            "-c:a", "pcm_s16le", final_raw
        ], check=True)

        if os.path.exists(final_raw) and os.path.getsize(final_raw) > 10000:
            print(f"🎙️ Generated Natural Home-Style Voice ({voice_name}, {len(sentences)} chunks)")
            return final_raw
    except Exception as exc:
        print(f"⚠️ edge-tts chunked issue: {exc}")

    print("🎙️ Falling back to gTTS...")
    from gtts import gTTS
    fallback_mp3 = os.path.join(work_dir, "tts_fallback.mp3")
    gTTS(text=script_text, lang="en", slow=False).save(fallback_mp3)
    return fallback_mp3


def humanize_voice_for_review(voice_path, work_dir):
    """Simulates a real smartphone/lavalier mic recording inside a quiet home room."""
    raw_wav = os.path.join(work_dir, "voice_clean.wav")
    human_wav = os.path.join(work_dir, "voice_human.wav")

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", voice_path,
        "-vn", "-ac", "2", "-ar", "44100",
        "-af", (
            "highpass=f=85,lowpass=f=9600,"
            "equalizer=f=180:t=q:w=1.2:g=2.4,"
            "equalizer=f=650:t=q:w=1.5:g=-1.2,"
            "equalizer=f=3100:t=q:w=1.3:g=1.4,"
            "aecho=0.85:0.85:14|29:0.11|0.06,"
            "acompressor=threshold=-22dB:ratio=1.7:attack=18:release=220,alimiter=limit=0.94"
        ),
        raw_wav
    ], check=True)

    probe = AudioFileClip(raw_wav)
    dur = probe.duration
    probe.close()

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", raw_wav,
        "-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.0085:duration={dur + 0.2}",
        "-filter_complex",
        f"[0:a]afade=t=out:st={max(0.5, dur - 0.25)}:d=0.25[v];"
        f"[1:a]highpass=f=60,lowpass=f=900[room];"
        f"[v][room]amix=inputs=2:duration=first:weights=1 0.30",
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
        "-vf", f"fps=30,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=24:4,eq=brightness=-0.26:saturation=0.65",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-an",
        broll_bg_path
    ], check=True)
    clip = VideoFileClip(broll_bg_path).without_audio().set_fps(30)
    to_close.append(clip)
    return clip


def prepare_crystal_phone_clip(screen_path, seg_idx, start_t, end_t, blur_deposit, zoom_factor, raw_dur, crop_box, target_dur, stage_offset_t, broll_clip, stage_pack, work_dir, to_close):
    base_rgb, bezel_rgb, bezel_alpha, screen_alpha = stage_pack
    safe_start = min(max(0.0, start_t), max(0.0, raw_dur - 1.5))
    safe_end = min(max(safe_start + 1.0, end_t), raw_dur - 0.05)
    src_dur = max(1.0, safe_end - safe_start)
    pts_factor = min(2.2, max(0.65, target_dur / src_dur))

    x1, y1, x2, y2 = crop_box
    base_cw = max(2, (x2 - x1) // 2 * 2)
    base_ch = max(2, (y2 - y1) // 2 * 2)

    zf = max(1.0, float(zoom_factor))
    cw = max(2, int(base_cw / zf) // 2 * 2)
    ch = max(2, int(base_ch / zf) // 2 * 2)
    zx = x1 + (base_cw - cw) // 2
    zy = y1 + (base_ch - ch) // 2

    seg_file = os.path.join(work_dir, f"seg_{seg_idx}.mp4")
    vf = (
        f"setpts={pts_factor:.6f}*PTS,fps=30,"
        f"crop={cw}:{ch}:{zx}:{zy},"
        f"scale={PHONE_W}:{PHONE_H}:flags=lanczos,"
        f"unsharp=3:3:0.58:3:3:0.0,eq=contrast=1.05:brightness=0.015:saturation=1.04"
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

        if blur_deposit:
            # ডিপোজিট স্ক্রিনে জুম ফিক্সড রেখে QR ও LTC অ্যাড্রেসে ১০০% ফ্রস্টেড ব্লার
            screen = screen.copy()
            by1, by2 = int(PHONE_H * 0.30), int(PHONE_H * 0.52)
            bx1, bx2 = int(PHONE_W * 0.06), int(PHONE_W * 0.94)
            patch = screen[by1:by2, bx1:bx2]
            small = cv2.resize(patch, (16, 8), interpolation=cv2.INTER_AREA)
            frosted = cv2.resize(small, (bx2 - bx1, by2 - by1), interpolation=cv2.INTER_LINEAR)
            screen[by1:by2, bx1:bx2] = cv2.GaussianBlur(frosted, (45, 45), 0)
        else:
            # স্লো ডায়নামিক কেন-বার্নস জুম-ইন মোশন (আগের ব্যাচ থেকে সম্পূর্ণ ইউনিক ভিজ্যুয়াল সিগনেচার)
            progress = np.clip(t / max(0.1, target_dur), 0.0, 1.0)
            dyn_z = 1.0 + 0.035 * progress
            nw = int(PHONE_W / dyn_z)
            nh = int(PHONE_H / dyn_z)
            ox = (PHONE_W - nw) // 2
            oy = (PHONE_H - nh) // 2
            screen = cv2.resize(screen[oy:oy + nh, ox:ox + nw], (PHONE_W, PHONE_H), interpolation=cv2.INTER_LINEAR)

        canvas_f = base_rgb.astype(np.float32)
        if broll_clip is not None:
            bt = min(stage_offset_t + t, max(0.0, broll_clip.duration - 0.05))
            bframe = broll_clip.get_frame(bt).astype(np.float32)
            canvas_f = canvas_f * 0.82 + bframe * 0.18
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

    pill_w, pill_h = 910, 130
    p_img = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(p_img)
    ac = theme["accent"]
    gd = theme["gold"]
    draw.rounded_rectangle([4, 4, pill_w - 4, pill_h - 4], radius=34, fill=(4, 18, 24, 242), outline=(ac[0], ac[1], ac[2], 255), width=4)
    f1 = fit_font(draw, l1, pill_w - 70, 36)
    f2 = fit_font(draw, l2, pill_w - 70, 30)
    b1 = draw.textbbox((0, 0), l1, font=f1)
    b2 = draw.textbbox((0, 0), l2, font=f2)
    draw.text(((pill_w - (b1[2] - b1[0])) // 2, 20), l1, font=f1, fill=(255, 255, 255, 255))
    draw.text(((pill_w - (b2[2] - b2[0])) // 2, 72), l2, font=f2, fill=(gd[0], gd[1], gd[2], 255))
    card_layers.append(ImageClip(np.array(p_img)).set_duration(duration).set_position(((W - pill_w) // 2, 1455)))
    return CompositeVideoClip(card_layers, size=(W, H)).set_duration(duration).set_fps(30)


def make_step_header(step_tag, bot_text, start_t, duration, theme):
    bw, bh = 890, 114
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ac = theme["accent"]
    gd = theme["gold"]
    draw.rounded_rectangle([4, 4, bw - 4, bh - 4], radius=32, fill=(5, 22, 30, 248), outline=(ac[0], ac[1], ac[2], 255), width=4)
    avail_w = bw - 90
    f_top = fit_font(draw, step_tag, avail_w, 27)
    f_bot = fit_font(draw, bot_text, avail_w, 33)
    b1 = draw.textbbox((0, 0), step_tag, font=f_top)
    b2 = draw.textbbox((0, 0), bot_text, font=f_bot)
    draw.text(((bw - (b1[2] - b1[0])) // 2, 17), step_tag, font=f_top, fill=(gd[0], gd[1], gd[2], 255))
    draw.text(((bw - (b2[2] - b2[0])) // 2, 55), bot_text, font=f_bot, fill=(255, 255, 255, 255))
    return ImageClip(np.array(img)).set_start(start_t).set_duration(duration).set_position(((W - bw) // 2, 90))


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
    draw.rounded_rectangle([bx, by, bx + box_w, by + box_h], radius=30, fill=(4, 16, 22, 248), outline=(gd[0], gd[1], gd[2], 255), width=4)
    x1, y1 = (canvas_w - w1) // 2, by + 16
    draw.text((x1 + 2, y1 + 2), line1, font=font1, fill=(0, 0, 0, 255))
    draw.text((x1, y1), line1, font=font1, fill=(238, 250, 255, 255))
    x2, y2 = (canvas_w - w2) // 2, y1 + h1 + 12
    draw.text((x2 + 3, y2 + 3), line2, font=font2, fill=(0, 0, 0, 255))
    draw.text((x2, y2), line2, font=font2, fill=(ac[0], ac[1], ac[2], 255))
    return ImageClip(np.array(img)).set_start(start_t).set_duration(duration).set_position(((W - canvas_w) // 2, 1490))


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
            frame[:, :fill_w, 0] = np.clip(gd[0] + x_grad * (ac[0] - gd[0]), 0, 255).astype(np.uint8)
            frame[:, :fill_w, 1] = np.clip(gd[1] + x_grad * (ac[1] - gd[1]), 0, 255).astype(np.uint8)
            frame[:, :fill_w, 2] = np.clip(gd[2] + x_grad * (ac[2] - gd[2]), 0, 255).astype(np.uint8)
        return frame
    return VideoClip(make_frame, duration=total_duration).set_fps(30).set_position((0, 0))


def build_smooth_fintech_bed(duration, vid_idx, work_dir, to_close):
    bed_wav = os.path.join(work_dir, "bg_pulse.wav")
    f1 = 123.47 + (vid_idx - 10) * 12.5
    f2 = f1 * 1.5
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-i", f"sine=frequency={f1:.2f}:sample_rate=44100:duration={duration}",
        "-f", "lavfi", "-i", f"sine=frequency={f2:.2f}:sample_rate=44100:duration={duration}",
        "-filter_complex",
        "[0:a]tremolo=f=1.7:d=0.35,lowpass=f=280,volume=0.07[a0];"
        "[1:a]tremolo=f=3.4:d=0.40,lowpass=f=360,volume=0.04[a1];"
        f"[a0][a1]amix=inputs=2:duration=first,afade=t=in:st=0:d=0.8,afade=t=out:st={duration - 2.3}:d=2.3",
        bed_wav
    ], check=True)
    clip = AudioFileClip(bed_wav).volumex(0.14)
    to_close.append(clip)
    return clip


def render_single_video(cfg, screen_path, crop_box, raw_dur, assets):
    vid = cfg["id"]
    print(f"\n🚀 Rendering Batch-3 Video #{vid}: {cfg['slug']} (Voice: {cfg['voice']}, Zoom: {cfg['zoom']}x)")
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
                    screen_path, idx, st_s, en_s, do_blur, cfg["zoom"], raw_dur, crop_box, seg_dur, off_t, broll_clip, stage_pack, work_dir, to_close
                )
            )
        c_outro = build_animated_stream_card(assets["outro"], assets["logo"], "outro", outro_dur, cfg["outro_l1"], cfg["outro_l2"], base_rgb, theme, work_dir, to_close)

        base_timeline = concatenate_videoclips([c_intro, *body_clips, c_outro], method="compose").set_duration(total_dur)
        layers = [base_timeline]

        if assets["logo"]:
            layers.append(ImageClip(assets["logo"]).resize(width=210).set_start(intro_dur).set_duration(body_dur).set_position((45, 24)))

        t_s1 = intro_dur
        t_s2 = intro_dur + d1
        t_s3 = intro_dur + d1 + d2 + d3

        spin_pos = (38, 240) if vid % 2 == 1 else (W - 166, 240)
        claim_pos = (W - 238, 236) if vid % 2 == 1 else (30, 236)

        spin_clip = make_greenscreen_sticker(assets["spin"], 126, t_s1 + 0.4, 2.4, spin_pos, to_close)
        if spin_clip is not None:
            layers.append(spin_clip)

        claim_clip = make_greenscreen_sticker(assets["claim"], 210, t_s3 + 0.15, min(2.4, d4), claim_pos, to_close)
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


def build_batch_three():
    screen_path = get_screen_recording()
    crop_box, raw_dur = get_video_info(screen_path)
    print(f"📱 Loaded Original Video ({raw_dur:.1f}s) -> Rendering Batch 3 (Videos 11–15)...")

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
    print("\n🎉 Batch 3 (Videos 11–15) complete in outputs/")


if __name__ == "__main__":
    build_batch_three()
