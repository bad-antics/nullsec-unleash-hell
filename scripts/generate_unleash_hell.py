#!/usr/bin/env python3
"""
NullSec Unleash Hell - Flipper Zero Theme Pack Generator
Creates a complete hellfire/demon-themed animation asset pack
for Flipper Zero with boot, idle, and level-up animations.

Author: bad-antics / NullSec
License: MIT
"""

from PIL import Image, ImageDraw, ImageFont
import os
import math
import random
import struct

WIDTH, HEIGHT = 128, 64

def get_font(size=10):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except:
            continue
    return ImageFont.load_default()


# ── Pixel Art Helpers ──────────────────────────────────────────────────

def draw_fire(draw, frame, y_base=50, intensity=1.0):
    """Draw animated fire along the bottom of the screen."""
    random.seed(42)
    cols = []
    for x in range(0, WIDTH, 2):
        base_h = random.randint(8, 18)
        h = int(base_h * intensity)
        offset = int(4 * math.sin((x + frame * 6) * 0.15))
        flicker = random.randint(-2, 2) if frame % 2 == 0 else random.randint(-1, 3)
        col_h = max(3, h + offset + flicker)
        cols.append((x, col_h))
    for x, h in cols:
        for dy in range(h):
            y = y_base - dy
            if 0 <= y < HEIGHT:
                w = 2 if dy < h * 0.6 else 1
                draw.rectangle([x, y, x + w, y], fill=1)
    # Embers / sparks
    random.seed(frame * 7)
    for _ in range(int(6 * intensity)):
        ex = random.randint(0, WIDTH - 1)
        ey = random.randint(max(0, y_base - 25), y_base - 10)
        if random.random() > 0.4:
            draw.point((ex, ey), fill=1)


def draw_demon_skull(draw, cx, cy, size=1, frame=0):
    """Draw a demon skull with horns."""
    skull_art = [
        "    █       █    ",
        "   ██       ██   ",
        "  ███ █████ ███  ",
        " ████████████████",
        "████ █████ █ ████",
        "████  ███  █ ████",
        " ████████████████",
        "  ██ █ █ █ █ ██  ",
        "   ████████████  ",
        "    ██████████   ",
    ]
    py = cy
    for row in skull_art:
        px = cx
        for c in row:
            if c == '█':
                draw.rectangle([px, py, px + size, py + size], fill=1)
            px += size + (1 if size > 1 else 0)
        py += size + (1 if size > 1 else 0)


def draw_pentagram(draw, cx, cy, radius, frame=0, spin=True):
    """Draw a spinning pentagram."""
    angle_offset = (frame * 15) if spin else 0
    points = []
    for i in range(5):
        angle = math.radians(angle_offset + i * 72 - 90)
        x = cx + int(radius * math.cos(angle))
        y = cy + int(radius * math.sin(angle))
        points.append((x, y))
    # Draw star lines (connect every other point)
    order = [0, 2, 4, 1, 3, 0]
    for i in range(len(order) - 1):
        draw.line([points[order[i]], points[order[i + 1]]], fill=1, width=1)
    # Outer circle
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=1)


def draw_chains(draw, frame):
    """Draw animated chains on left/right edges."""
    chain_link = [
        " ██ ",
        "█  █",
        "█  █",
        " ██ ",
    ]
    for side_x in [2, WIDTH - 8]:
        offset = (frame * 3) % 8
        for link_y in range(-8, HEIGHT + 8, 8):
            py = link_y + offset
            for row_i, row in enumerate(chain_link):
                for col_i, c in enumerate(row):
                    if c == '█':
                        yy = py + row_i
                        xx = side_x + col_i
                        if 0 <= yy < HEIGHT and 0 <= xx < WIDTH:
                            draw.point((xx, yy), fill=1)


def draw_lightning(draw, x_start, frame):
    """Draw a jagged lightning bolt."""
    random.seed(frame * 13 + x_start)
    x = x_start
    y = 0
    for _ in range(12):
        x2 = x + random.randint(-6, 6)
        y2 = y + random.randint(3, 7)
        if y2 >= HEIGHT:
            break
        draw.line([(x, y), (x2, y2)], fill=1, width=1)
        x, y = x2, y2


def draw_hellgate(draw, frame):
    """Draw an animated hell gate / portal."""
    cx, cy = 64, 30
    for r in range(25, 5, -4):
        wobble = int(2 * math.sin(frame * 0.5 + r * 0.3))
        draw.ellipse([cx - r + wobble, cy - r // 2, cx + r + wobble, cy + r // 2], outline=1)
    # Inner glow pulses
    inner_r = 6 + int(3 * math.sin(frame * 0.8))
    draw.ellipse([cx - inner_r, cy - inner_r // 2, cx + inner_r, cy + inner_r // 2], fill=1)


# ── Animation Sequences ───────────────────────────────────────────────

def create_boot_sequence():
    """Unleash Hell boot animation - hellfire rises, portal opens."""
    frames = []
    font = get_font(10)
    font_sm = get_font(8)
    font_xs = get_font(6)

    # Phase 1: Darkness with creeping fire (0-3)
    for i in range(4):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)
        draw_fire(draw, i, y_base=63, intensity=0.3 + i * 0.2)
        if i >= 2:
            draw.text((30, 20), "AWAKEN...", font=font_sm, fill=1)
        frames.append(img)

    # Phase 2: Hell gate opens (4-8)
    for i in range(5):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)
        draw_fire(draw, i + 4, y_base=63, intensity=0.8)
        draw_hellgate(draw, i)
        draw.text((15, 2), "GATEWAY OPENING", font=font_xs, fill=1)
        pct = 20 + i * 20
        # Progress bar
        draw.rectangle([20, 55, 108, 61], outline=1)
        draw.rectangle([22, 57, 22 + int(84 * pct / 100), 59], fill=1)
        frames.append(img)

    # Phase 3: Demon skull reveal (9-12)
    for i in range(4):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)
        draw_fire(draw, i + 9, y_base=63, intensity=1.0)
        if i >= 1:
            draw_demon_skull(draw, 40, 5, size=2, frame=i)
        if i >= 2:
            draw_chains(draw, i)
        frames.append(img)

    # Phase 4: UNLEASH HELL title (13-17)
    for i in range(5):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)
        draw_fire(draw, i + 13, y_base=63, intensity=1.0)
        draw_chains(draw, i + 13)

        if i < 2:
            # Glitch lines
            random.seed(i * 99)
            for _ in range(8 - i * 3):
                gy = random.randint(0, HEIGHT - 1)
                draw.line([(0, gy), (WIDTH, gy)], fill=1)

        # Title
        draw.rectangle([10, 15, 118, 42], fill=0)
        draw.rectangle([10, 15, 118, 42], outline=1)
        draw.rectangle([12, 17, 116, 40], outline=1)
        draw.text((14, 18), "UNLEASH HELL", font=font, fill=1)
        draw.text((25, 30), "NULLSEC v1.0", font=font_sm, fill=1)

        if i >= 3:
            draw.text((35, 48), "[ ARMED ]", font=font_sm, fill=1)

        frames.append(img)

    return frames


def create_hellfire_idle():
    """L1: Idle animation with rising hellfire."""
    frames = []
    font_sm = get_font(8)
    for i in range(8):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)
        draw_fire(draw, i, y_base=63, intensity=0.7 + 0.1 * math.sin(i))
        draw.rectangle([20, 10, 108, 30], fill=0)
        draw.text((28, 12), "NULLSEC", font=get_font(12), fill=1)
        draw.text((22, 24), "Unleash Hell", font=font_sm, fill=1 if i % 3 != 0 else 0)
        frames.append(img)
    return frames


def create_demon_idle():
    """L1: Demon skull breathing animation."""
    frames = []
    font_sm = get_font(8)
    for i in range(6):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)
        draw_demon_skull(draw, 38, 2 + (i % 2), size=2, frame=i)
        draw_fire(draw, i, y_base=63, intensity=0.5)
        draw.text((32, 50), "WATCHING", font=font_sm, fill=1 if i % 2 == 0 else 0)
        frames.append(img)
    return frames


def create_inferno_scan():
    """L1: Scanning with fire radar."""
    frames = []
    font = get_font(7)
    for i in range(8):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)

        # Fire radar
        cx, cy = 30, 32
        for r in [24, 16, 8]:
            draw.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=1)
        angle = math.radians(i * 45)
        draw.line([(cx, cy), (cx + int(24 * math.cos(angle)), cy + int(24 * math.sin(angle)))], fill=1, width=2)

        # Targets as fire dots
        random.seed(42)
        for _ in range(3):
            tx = cx + random.randint(-20, 20)
            ty = cy + random.randint(-20, 20)
            if i > 2:
                draw.rectangle([tx - 1, ty - 1, tx + 1, ty + 1], fill=1)

        # Info panel
        draw.rectangle([62, 4, 126, 60], outline=1)
        draw.text((65, 6), "HELL SCAN", font=font, fill=1)
        draw.line([(62, 16), (126, 16)], fill=1)
        draw.text((65, 20), f"SOULS: {i * 3}", font=font, fill=1)
        draw.text((65, 32), f"FREQ: 666", font=font, fill=1)
        draw.text((65, 44), "BURNING" if i % 2 == 0 else "ACTIVE", font=font, fill=1)

        draw_fire(draw, i, y_base=63, intensity=0.3)
        frames.append(img)
    return frames


def create_chaos_matrix():
    """L1: Chaotic matrix rain with hellfire."""
    frames = []
    font_xs = get_font(6)
    chars = "0166610DEADBEEF666HELL"
    for i in range(8):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)

        # Custom infernal matrix rain
        random.seed(42)
        for col in range(0, WIDTH, 7):
            for row in range(0, HEIGHT - 15, 7):
                y_pos = (row + i * 5 + col) % (HEIGHT - 10)
                if random.random() > 0.5:
                    c = chars[(col + row + i) % len(chars)]
                    draw.text((col, y_pos), c, font=font_xs, fill=1)

        # Overlay title
        draw.rectangle([20, 24, 108, 40], fill=0)
        draw.rectangle([20, 24, 108, 40], outline=1)
        draw.text((22, 26), "UNLEASH HELL", font=get_font(10), fill=1)

        draw_fire(draw, i, y_base=63, intensity=0.4)
        frames.append(img)
    return frames


def create_hellcode():
    """L2: Coding in the underworld."""
    frames = []
    font = get_font(6)

    code_lines = [
        "#!/bin/hell",
        "import demons",
        "def unleash():",
        "  gate.open()",
        "  fire.rise()",
        "  souls.reap()",
        "  return chaos",
        "# 666 NULLSEC",
    ]

    for i in range(8):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)

        # Terminal chrome
        draw.rectangle([0, 0, 127, 9], fill=1)
        draw.text((2, 1), "HELL TERMINAL", font=font, fill=0)

        # Code lines typing in
        y = 12
        for j, line in enumerate(code_lines):
            if j <= i:
                visible = line[:min(len(line), (i - j + 1) * 4)]
                draw.text((3, y), visible, font=font, fill=1)
            y += 7

        # Cursor blink
        if i % 2 == 0:
            cur_line = min(i, len(code_lines) - 1)
            visible_len = min(len(code_lines[cur_line]), (1) * 4)
            draw.rectangle([3 + visible_len * 4, 12 + cur_line * 7, 7 + visible_len * 4, 12 + cur_line * 7 + 6], fill=1)

        draw_fire(draw, i, y_base=63, intensity=0.3)
        frames.append(img)
    return frames


def create_damnation():
    """L2: PWNED / Damnation celebration."""
    frames = []
    font_lg = get_font(14)
    font_sm = get_font(8)

    for i in range(8):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)

        draw_fire(draw, i, y_base=63, intensity=1.0)
        draw_chains(draw, i)

        # Flashing border
        if i % 2 == 0:
            draw.rectangle([0, 0, 127, 63], outline=1)
            draw.rectangle([2, 2, 125, 61], outline=1)

        # DAMNED text
        draw.rectangle([15, 12, 113, 38], fill=0)
        draw.text((20, 12), "DAMNED!", font=font_lg, fill=1)
        draw.text((25, 30), "soul captured", font=font_sm, fill=1)

        # Sparks
        random.seed(i * 31)
        for _ in range(8):
            sx = random.randint(10, 118)
            sy = random.randint(2, 48)
            draw.point((sx, sy), fill=1)
            draw.point((sx + 1, sy), fill=1)

        frames.append(img)
    return frames


def create_dark_lord():
    """L3: Dark lord / max level elite animation."""
    frames = []
    font = get_font(10)
    font_sm = get_font(8)

    for i in range(8):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)

        draw_fire(draw, i, y_base=63, intensity=1.0)
        draw_chains(draw, i)

        # Pentagram
        draw_pentagram(draw, 64, 28, 20, frame=i, spin=True)

        # Title above
        draw.rectangle([20, 0, 108, 11], fill=0)
        draw.text((22, 1), "DARK LORD", font=font, fill=1)

        # Subtitle below
        draw.text((18, 48), "NULLSEC ELITE", font=font_sm, fill=1 if i % 3 != 0 else 0)

        frames.append(img)
    return frames


def create_apocalypse():
    """L3: Apocalypse - lightning + fire + chaos."""
    frames = []
    font = get_font(10)
    font_sm = get_font(8)

    for i in range(8):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)

        # Lightning bolts
        if i % 2 == 0:
            draw_lightning(draw, 20, i)
            draw_lightning(draw, 100, i + 3)

        draw_fire(draw, i, y_base=63, intensity=1.0)

        # Demon skull centered
        draw_demon_skull(draw, 42, 8, size=2, frame=i)

        # Bottom text
        draw.rectangle([15, 46, 113, 58], fill=0)
        draw.text((17, 47), "APOCALYPSE", font=font, fill=1)

        frames.append(img)
    return frames


def create_hellgate_idle():
    """Bonus: Hell gate portal animation."""
    frames = []
    font_sm = get_font(8)

    for i in range(8):
        img = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(img)

        draw_hellgate(draw, i)
        draw_fire(draw, i, y_base=63, intensity=0.6)

        draw.text((35, 2), "GATEWAY", font=font_sm, fill=1)
        draw.text((30, 54), "[ OPEN ]" if i % 2 == 0 else "[ HELL ]", font=font_sm, fill=1)

        frames.append(img)
    return frames


# ── Flipper BM Export ──────────────────────────────────────────────────

def image_to_bm(img):
    """Convert a 1-bit PIL image to Flipper .bm format.

    Flipper BM format: each row is packed LSB-first into bytes,
    128 pixels wide = 16 bytes per row, 64 rows = 1024 bytes.
    Actually Flipper uses a column-major XBM-like format.
    We'll use the standard row-major 1-bit packing that the
    asset_packer expects.
    """
    pixels = list(img.getdata())
    bm = bytearray()
    for row in range(HEIGHT):
        for col_byte in range(WIDTH // 8):
            byte = 0
            for bit in range(8):
                idx = row * WIDTH + col_byte * 8 + bit
                if pixels[idx]:
                    byte |= (1 << bit)  # LSB first like XBM
            bm.append(byte)
    return bytes(bm)


def save_animation(frames, name, base_dir, frame_rate=2, duration=None):
    """Save animation in Flipper-compatible format."""
    anim_dir = os.path.join(base_dir, name)
    os.makedirs(anim_dir, exist_ok=True)

    for i, frame in enumerate(frames):
        # Save .bm
        bm_data = image_to_bm(frame)
        with open(os.path.join(anim_dir, f"frame_{i}.bm"), 'wb') as f:
            f.write(bm_data)
        # Also save preview PNGs
        frame.save(os.path.join(anim_dir, f"frame_{i}.png"))

    if duration is None:
        duration = len(frames) * 500

    meta = f"""Filetype: Flipper Animation
Version: 1

Width: 128
Height: 64

Passive frames: {len(frames)}
Active frames: 0
Frames order: {' '.join(str(i) for i in range(len(frames)))}
Active cycles: 1
Frame rate: {frame_rate}
Duration: {duration}
Active cooldown: 0

Bubble slots: 0
"""
    with open(os.path.join(anim_dir, "meta.txt"), 'w') as f:
        f.write(meta)

    print(f"  ✓ {name} ({len(frames)} frames)")


# ── Main ───────────────────────────────────────────────────────────────

def main():
    base_dir = "/home/antics/nullsec-unleash-hell/asset_pack/NullSec_Unleash_Hell/Anims"
    preview_dir = "/home/antics/nullsec-unleash-hell/previews"
    os.makedirs(base_dir, exist_ok=True)
    os.makedirs(preview_dir, exist_ok=True)

    print()
    print("╔════════════════════════════════════════════╗")
    print("║  🔥 NullSec Unleash Hell Theme Generator  ║")
    print("╚════════════════════════════════════════════╝")
    print()

    # ── Boot Animation ──
    print("[*] Creating boot sequence...")
    boot = create_boot_sequence()
    save_animation(boot, "NullSec_UnleashHell_Boot_128x64", base_dir, frame_rate=3, duration=6000)

    # ── Level 1 Animations ──
    print("[*] Creating Level 1 animations...")
    animations_l1 = {
        "L1_UnleashHell_Hellfire_128x64": create_hellfire_idle,
        "L1_UnleashHell_Demon_128x64": create_demon_idle,
        "L1_UnleashHell_InfernoScan_128x64": create_inferno_scan,
        "L1_UnleashHell_ChaosMatrix_128x64": create_chaos_matrix,
    }
    for name, func in animations_l1.items():
        save_animation(func(), name, base_dir)

    # ── Level 2 Animations ──
    print("[*] Creating Level 2 animations...")
    animations_l2 = {
        "L2_UnleashHell_HellCode_128x64": create_hellcode,
        "L2_UnleashHell_Damnation_128x64": create_damnation,
    }
    for name, func in animations_l2.items():
        save_animation(func(), name, base_dir)

    # ── Level 3 Animations ──
    print("[*] Creating Level 3 animations...")
    animations_l3 = {
        "L3_UnleashHell_DarkLord_128x64": create_dark_lord,
        "L3_UnleashHell_Apocalypse_128x64": create_apocalypse,
    }
    for name, func in animations_l3.items():
        save_animation(func(), name, base_dir)

    # ── Bonus ──
    print("[*] Creating bonus animations...")
    save_animation(create_hellgate_idle(), "NullSec_UnleashHell_Hellgate_128x64", base_dir)

    # ── Manifest ──
    print("[*] Writing manifest...")
    manifest = """Filetype: Flipper Animation Manifest
Version: 1

# NullSec Unleash Hell Theme Pack
# https://github.com/bad-antics/nullsec-unleash-hell
# Author: bad-antics

Name: L1_UnleashHell_Hellfire_128x64
Min level: 1
Max level: 10
Weight: 8

Name: L1_UnleashHell_Demon_128x64
Min level: 1
Max level: 10
Weight: 8

Name: L1_UnleashHell_InfernoScan_128x64
Min level: 1
Max level: 10
Weight: 7

Name: L1_UnleashHell_ChaosMatrix_128x64
Min level: 1
Max level: 10
Weight: 7

Name: L2_UnleashHell_HellCode_128x64
Min level: 11
Max level: 20
Weight: 8

Name: L2_UnleashHell_Damnation_128x64
Min level: 11
Max level: 20
Weight: 8

Name: L3_UnleashHell_DarkLord_128x64
Min level: 21
Max level: 30
Weight: 8

Name: L3_UnleashHell_Apocalypse_128x64
Min level: 21
Max level: 30
Weight: 8
"""
    with open(os.path.join(base_dir, "manifest.txt"), 'w') as f:
        f.write(manifest)

    # ── Pack descriptor ──
    pack_txt = """Filetype: Flipper Asset Pack
Version: 1

# NullSec Unleash Hell Theme Pack
# https://github.com/bad-antics/nullsec-unleash-hell

Name: NullSec_Unleash_Hell
Author: bad-antics
Version: 1.0.0
"""
    pack_dir = os.path.dirname(base_dir)
    with open(os.path.join(pack_dir, "pack.txt"), 'w') as f:
        f.write(pack_txt)

    # ── Preview GIF for each animation ──
    print("[*] Generating preview GIFs...")
    for anim_name in sorted(os.listdir(base_dir)):
        anim_path = os.path.join(base_dir, anim_name)
        if not os.path.isdir(anim_path):
            continue
        png_frames = []
        i = 0
        while True:
            png_path = os.path.join(anim_path, f"frame_{i}.png")
            if not os.path.exists(png_path):
                break
            png_frames.append(Image.open(png_path))
            i += 1
        if png_frames:
            gif_path = os.path.join(preview_dir, f"{anim_name}.gif")
            png_frames[0].save(
                gif_path,
                save_all=True,
                append_images=png_frames[1:],
                duration=500,
                loop=0,
            )
            print(f"  ✓ {anim_name}.gif")

    # ── Summary ──
    total_anims = len([d for d in os.listdir(base_dir) if os.path.isdir(os.path.join(base_dir, d))])
    total_frames = sum(
        len([f for f in os.listdir(os.path.join(base_dir, d)) if f.endswith('.bm')])
        for d in os.listdir(base_dir) if os.path.isdir(os.path.join(base_dir, d))
    )
    print()
    print(f"🔥 UNLEASH HELL theme pack generated!")
    print(f"   Animations: {total_anims}")
    print(f"   Total frames: {total_frames}")
    print(f"   Output: {pack_dir}")
    print()


if __name__ == "__main__":
    main()
