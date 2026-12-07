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

# আপনার নতুন 110 MB (1 min 54 sec) ভিডিওটির Google Drive লিংক:
GDRIVE_SCREEN_LINK = "https://drive.google.com/file/d/1wB0moDKxJ7_u1XS6AKQzSj945UEWUfi3/view?usp=sharing"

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

# ব্যাচ ৪ (ভিডিও ১৬–২০): ০.৫ সেকেন্ড প্রিসিশনে ফ্রেম-ভেরিফায়েড ক্লিন কাট (জিমেইল পপ-আপ, কল ব্যাজ, লোডিং বক্স ও ফুটার ১০০% বাদ)
VIDEO_CONFIGS = [
    {
        "id": 16,
        "slug": "16_faucetpay_reward_points_powerups",
        "zoom": 1.04,
        "segments": [
            (88.2, 90.0, False),
            (90.0, 91.6, False),
            (91.6, 93.6, False),
            (93.6, 95.0, False),
        ],
        "voice": "en-US-SteffanNeural",
        "broll": "fp-broll-ui-claim",
        "theme": {"bg_top": (12, 16, 36), "bg_bot": (24, 34, 72), "glow": (22, 36, 68), "accent": (95, 195, 255), "gold": (255, 215, 70)},
        "intro_l1": "FAUCETPAY REWARD POINTS (RP)",
        "intro_l2": "DAILY STREAKS, BTC REDEEM & POWER-UPS",
        "outro_l1": "START STACKING DAILY RP NOW",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "Most users completely overlook the Reward Points page inside FaucetPay, even though it credits points automatically every single day you sign in. "
            "FaucetPay is a crypto micro-wallet where ten Reward Points equal one Bitcoin satoshi. "
            "First, your daily login streak grows by one point every consecutive day up to one hundred points daily, without even clicking a claim button. "
            "Second, you can convert your entire RP balance straight into Bitcoin at a fixed rate once you hit the minimum. "
            "Third, if you use Paid-to-Click, Offerwalls, or referrals, check the Power-up Shop to spend RP on twenty-four-hour earning boosts from ten percent all the way up. "
            "Check my official link in the description to explore it."
        ),
        "headers": [
            ("STEP 1 OF 3 • AUTO DAILY STREAK", "SIGN IN DAILY • 10 RP = 1 SATOSHI"),
            ("STEP 2 OF 3 • REDEEM TO BITCOIN", "FIXED-RATE CONVERSION IN ONE TAP"),
            ("STEP 3 OF 3 • 24H POWER-UP SHOP", "BOOST PTC, OFFERWALLS & REFERRALS"),
        ],
        "captions": [
            ("STEP 1: FREE DAILY LOGIN POINTS", "AUTO-CREDITED EVERY SIGN-IN"),
            ("STEP 2: REDEEM RP FOR BITCOIN", "CLEAR FIXED SATOSHI RATE"),
            ("24H PTC & OFFERWALL BOOSTS", "+10% UP TO +1000% POWER-UPS"),
            ("STEP 3: BOOST DAILY RP & REFERRALS!", "PICK ONE ACTIVE POWER-UP AT A TIME"),
        ],
    },
    {
        "id": 17,
        "slug": "17_affiliate_program_marketing_kit",
        "zoom": 1.04,
        "segments": [
            (12.8, 17.0, False),
            (17.0, 21.4, False),
            (21.4, 25.8, False),
            (29.6, 32.2, False),
        ],
        "voice": "en-US-AriaNeural",
        "broll": "fp-broll-ui-balance",
        "theme": {"bg_top": (10, 26, 24), "bg_bot": (18, 52, 48), "glow": (14, 48, 44), "accent": (75, 245, 200), "gold": (255, 220, 80)},
        "intro_l1": "FAUCETPAY AFFILIATE HUB",
        "intro_l2": "MARKETING KIT & MULTI-COIN COMMISSIONS",
        "outro_l1": "EXPLORE THE AFFILIATE DASHBOARD",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "If you already share crypto tools with friends or followers, FaucetPay has a built-in Affiliate dashboard that tracks everything automatically. "
            "Inside this crypto micro-wallet, over nine hundred twenty-seven thousand dollars in referral payouts have already settled across the network. "
            "First, grab your default invitation link or create custom tracking links to see which channel performs best. "
            "Second, open the built-in Marketing Kit—it gives you ready-to-post banners, social posts, and motion ads in fifteen languages with your code already embedded. "
            "Third, check the Recent Commissions feed to see live payouts settling in USDT, PEPE, Feyorra, and Bitcoin that you can redeem anytime. "
            "My official link is down in the description."
        ),
        "headers": [
            ("STEP 1 OF 3 • GRAB REFERRAL LINK", "CUSTOM TRACKING LINKS BY CHANNEL"),
            ("STEP 2 OF 3 • BUILT-IN MARKETING KIT", "BANNERS & VIDEO ADS IN 15 LANGUAGES"),
            ("STEP 3 OF 3 • LIVE COMMISSION FEED", "REDEEM MULTI-COIN REWARDS ANYTIME"),
        ],
        "captions": [
            ("STEP 1: SHARE YOUR UNIQUE LINK", "EARN ACROSS FAUCETS, PTC & MORE"),
            ("STEP 2: READY-MADE MARKETING KIT", "HTML5 BANNERS & MOTION ADS"),
            ("OVER $927,000+ PAID NETWORK-WIDE", "LIVE RUNNING PAYOUT COUNTER"),
            ("STEP 3: TRACK LIVE COMMISSIONS!", "SETTLES IN USDT, PEPE, FEY & BTC"),
        ],
    },
    {
        "id": 18,
        "slug": "18_feyorra_staking_lp_pools_guide",
        "zoom": 1.05,
        "segments": [
            (103.3, 104.9, False),
            (37.5, 39.5, False),
            (39.5, 41.8, False),
            (41.8, 43.7, False),
        ],
        "voice": "en-GB-RyanNeural",
        "broll": "fp-broll-ui-swap",
        "theme": {"bg_top": (26, 12, 34), "bg_bot": (50, 20, 68), "glow": (44, 18, 62), "accent": (215, 120, 255), "gold": (255, 215, 75)},
        "intro_l1": "FAUCETPAY STAKING & LP POOLS",
        "intro_l2": "FEYORRA POOLED VS FLEXIBLE DEFI LP",
        "outro_l1": "CHECK LIVE STAKING POOLS NOW",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "If you hold Feyorra or small crypto balances on FaucetPay, you can check live staking and liquidity pools without leaving your micro-wallet. "
            "Here is how I review the options inside the Stake tab before committing anything. "
            "First, check the top dashboard to monitor your total staked assets, daily profit, and thirty-day returns all in one place. "
            "Second, use the filter pills to compare Pooled, Native, and Liquidity products, or sort strictly by Flexible versus Fixed lockups. "
            "Third, inspect each card's specs—like Feyorra Pooled showing twenty-four point three six percent APR with a fifty-five-day lockup and one FEY minimum, or flexible BNB and TON liquidity pairs. "
            "Explore it using my official link in the description."
        ),
        "headers": [
            ("STEP 1 OF 3 • STAKING OVERVIEW", "TRACK DAILY & 30-DAY PROFIT LIVE"),
            ("STEP 2 OF 3 • FILTER POOL TYPES", "POOLED • NATIVE • FLEXIBLE LP"),
            ("STEP 3 OF 3 • CHECK LOCKUP & APR", "1 FEY MIN POOLED OR FLEXIBLE LP"),
        ],
        "captions": [
            ("STEP 1: ALL STAKING IN ONE WALLET", "NO EXTERNAL DEFI WALLET SETUP"),
            ("STEP 2: FILTER FIXED VS FLEXIBLE", "MATCH YOUR OWN LOCKUP COMFORT"),
            ("FEYORRA POOLED: 1 FEY MINIMUM", "CHECK LIVE APR & POOL FILL %"),
            ("STEP 3: COMPARE BNB & TON LP!", "FLEXIBLE LIQUIDITY OPTIONS LIVE"),
        ],
    },
    {
        "id": 19,
        "slug": "19_offerwall_usdp_to_usdt_guide",
        "zoom": 1.05,
        "segments": [
            (103.5, 105.0, False),
            (105.0, 106.5, False),
            (107.0, 107.8, False),
            (107.8, 108.6, False),
        ],
        "voice": "en-US-MichelleNeural",
        "broll": "fp-broll-ui-claim",
        "theme": {"bg_top": (28, 12, 16), "bg_bot": (56, 22, 32), "glow": (52, 20, 28), "accent": (255, 105, 125), "gold": (255, 220, 80)},
        "intro_l1": "FAUCETPAY OFFERWALL EXPLAINED",
        "intro_l2": "HOW USDP CONVERTS TO USDT IN 1 TAP",
        "outro_l1": "BROWSE VETTED OFFERWALLS NOW",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "If small faucet clicks feel too slow, FaucetPay also includes a dedicated Offerwall tab with surveys, app tasks, and mobile games inside its micro-wallet. "
            "Here is how the USDP payout system actually works so there is zero confusion. "
            "First, open the Earn menu and tap Offerwall to access vetted partner providers like TimeWall, Monlix, and CPX Research right inside one tab. "
            "Second, completed tasks credit your account in USDP, where one hundred USDP equals exactly one USDT. "
            "Third, once you collect at least one USDP, tap Convert all to USDT and it moves straight into your main wallet balance with full history logged. "
            "Try it using my official link in the description."
        ),
        "headers": [
            ("STEP 1 OF 3 • OPEN OFFERWALL TAB", "TIMEWALL • MONLIX • CPX RESEARCH"),
            ("STEP 2 OF 3 • UNDERSTAND USDP", "100 USDP = 1.00 USDT FIXED RATE"),
            ("STEP 3 OF 3 • CONVERT TO USDT", "1-TAP TRANSFER FROM 1 USDP MIN"),
        ],
        "captions": [
            ("STEP 1: HIGHER-PAYING TASK HUB", "SURVEYS, SIGN-UPS & MOBILE GAMES"),
            ("VETTED PARTNER PROVIDERS", "TIMEWALL, MONLIX & CPX RESEARCH"),
            ("STEP 2: SIMPLE USDP MATH", "100 USDP = EXACTLY 1 USDT"),
            ("STEP 3: 1-TAP CONVERT TO USDT!", "CREDITS STRAIGHT TO MAIN WALLET"),
        ],
    },
    {
        "id": 20,
        "slug": "20_launch_crypto_faucet_and_airdrops",
        "zoom": 1.04,
        "segments": [
            (0.4, 4.0, False),
            (4.8, 8.0, False),
            (50.2, 56.2, False),
            (72.0, 77.5, False),
        ],
        "voice": "en-US-RogerNeural",
        "broll": "fp-broll-ui-balance",
        "theme": {"bg_top": (12, 22, 14), "bg_bot": (24, 46, 26), "glow": (20, 44, 24), "accent": (140, 250, 95), "gold": (255, 220, 75)},
        "intro_l1": "3 HIDDEN FAUCETPAY TOOLS",
        "intro_l2": "CREATOR HUB, $5 FAUCET BUILDER & AIRDROPS",
        "outro_l1": "EXPLORE ALL FAUCETPAY FEATURES",
        "outro_l2": "OFFICIAL LINK IN DESCRIPTION ↓",
        "script": (
            "Most beginners think FaucetPay is just a basic wallet for tiny claims, but there are three extra tools inside the dashboard worth knowing about. "
            "First, under Content Creator, you can post honest tutorials about FaucetPay with your personal tag—every submission gets scored from zero to one hundred and pays directly in USDT. "
            "Second, on the main Dashboard, their new Faucet-as-a-Service tool lets anyone launch a hosted crypto faucet for five dollars a month with built-in anti-fraud and zero coding. "
            "Third, check the Airdrops tab to track FEY token drops allocated based on your platform activity and Fey Utility level. "
            "Check out all of these using my official link in the description."
        ),
        "headers": [
            ("TOOL 1 OF 3 • CONTENT CREATOR", "SCORED 0–100 • PAID IN USDT"),
            ("TOOL 2 OF 3 • $5/MO FAUCET BUILDER", "NO-CODE HOSTED FAUCET + ANTI-FRAUD"),
            ("TOOL 3 OF 3 • FEY AIRDROPS TAB", "TRACK ACTIVITY & UTILITY DROPS"),
        ],
        "captions": [
            ("1.43M+ ACTIVE MICRO-WALLETS", "WAY MORE THAN JUST FAUCET CLAIMS"),
            ("TOOL 1: GET PAID TO CREATE", "SCORED 0–100 WITH CREATOR TAG"),
            ("TOOL 2: LAUNCH YOUR OWN FAUCET", "$5/MONTH HOSTED WITH ZERO CODING"),
            ("TOOL 3: CHECK FEY AIRDROPS!", "TOKEN DROPS TIED TO UTILITY LEVEL"),
        ],
    },
]


def get_screen_recording():
    """Downloads the 110MB (1m 54s) screen recording cleanly from Google Drive."""
    link = GDRIVE_SCREEN_LINK.strip()
    if (not link.startswith("http")) or ("PASTE_YOUR" in link):
        raise RuntimeError("❌ Invalid GDRIVE_SCREEN_LINK!")

    print("☁️ Downloading 110MB screen recording from Google Drive...")
    out_file = "screen_record_v2.mp4"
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
    raw_dur = (frame_count / fps) if (fps > 0 and frame_count > 0) else 114.8
    if not ret:
        return (0, 117, 1080, 2223), raw_dur
    fh, fw, _ = frame.shape
    if fh > fw:
        # ওপরের স্ট্যাটাস বার (সবুজ কল টাইমার, ঘড়ি, লাল ডট) ও নিচের নেভিগেশন বার ১০০% ক্রপ
        y1 = int(fh * 0.050)
        y2 = int(fh * 0.950)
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
    safe_start = min(max(0.0, start_t), max(0.0, raw_dur - 1.0))
    safe_end = min(max(safe_start + 0.7, end_t), raw_dur - 0.05)
    src_dur = max(0.7, safe_end - safe_start)
    pts_factor = min(13.0, max(0.65, target_dur / src_dur))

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
        f"unsharp=3:3:0.55:3:3:0.0,eq=contrast=1.04:brightness=0.015:saturation=1.04"
    )
    # -an নিশ্চিত করে যে আসল ভিডিওর ফোনের কলের কোনো অডিও ফাইনাল ক্লিপে থাকবে না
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

        progress = np.clip(t / max(0.1, target_dur), 0.0, 1.0)
        dyn_z = 1.0 + 0.03 * progress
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
    f1 = 118.0 + (vid_idx - 15) * 13.0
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
    print(f"\n🚀 Rendering Batch-4 Video #{vid}: {cfg['slug']} (Voice: {cfg['voice']})")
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
            layers.append(ImageClip(assets["logo"]).resize(width=210).set_start(intro_dur).set_duration(body_dur).set_position((W - 255, 24)))

        t_s1 = intro_dur
        t_s2 = intro_dur + d1
        t_s3 = intro_dur + d1 + d2 + d3

        spin_pos = (38, 240) if vid % 2 == 0 else (W - 166, 240)
        claim_pos = (W - 238, 236) if vid % 2 == 0 else (30, 236)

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


def build_batch_four():
    screen_path = get_screen_recording()
    crop_box, raw_dur = get_video_info(screen_path)
    print(f"📱 Loaded 110MB Video ({raw_dur:.1f}s) -> Rendering Batch 4 (Videos 16–20)...")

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
    print("\n🎉 Batch 4 (Videos 16–20) complete in outputs/")


if __name__ == "__main__":
    build_batch_four()
