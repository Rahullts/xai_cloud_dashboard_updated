import os
import shutil
from PIL import Image

OUT_DIR = r"C:\Users\rahul\.gemini\antigravity\scratch\xai_cloud_dashboard_updated\Zeroth_Review_Final_Deliverables"
ASSETS_DIR = os.path.join(OUT_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

# 1. Authentic Karunya logos (copied directly from extracted user documents)
banner_src = r"C:\Users\rahul\.gemini\antigravity\brain\e7e13116-7a4a-4bcc-ba31-f03cd597e129\scratch\extracted_logos\prep_fp_p1_img0_x5.jpeg"
banner_high_src = r"C:\Users\rahul\.gemini\antigravity\brain\e7e13116-7a4a-4bcc-ba31-f03cd597e129\scratch\extracted_logos\logbook_p1_img1_x10.png"
emblem_src = r"C:\Users\rahul\.gemini\antigravity\brain\e7e13116-7a4a-4bcc-ba31-f03cd597e129\scratch\extracted_logos\docx_image1.png"

for name, src in [
    ("karunya_banner_naac_app.png", banner_src),
    ("karunya_banner_logbook.png", banner_high_src),
    ("karunya_wordmark.png", emblem_src),
]:
    img = Image.open(src)
    dst = os.path.join(ASSETS_DIR, name)
    img.save(dst, "PNG")
    print(f"{name}: {img.size} mode={img.mode}")

# Crop clean square emblem crest from the ultra-high-res logbook banner (top-left crest only, unmodified artwork)
lb = Image.open(banner_high_src)
w, h = lb.size
# Cleanly exclude the red "K" letter on the right
crest = lb.crop((0, 0, int(w * 0.170), h))
crest.save(os.path.join(ASSETS_DIR, "karunya_crest.png"), "PNG")
print("karunya_crest.png:", crest.size)

# 2. Host-verified live Render dashboard screenshots
shot_overview = r"C:\Users\rahul\.gemini\antigravity\brain\e7e13116-7a4a-4bcc-ba31-f03cd597e129\browser_evidence\5cb7716c-b6a3-4f18-b58c-0e5487f37d84\final_step_12.png"
shot_temporal = r"C:\Users\rahul\.gemini\antigravity\brain\e7e13116-7a4a-4bcc-ba31-f03cd597e129\browser_evidence\5cb7716c-b6a3-4f18-b58c-0e5487f37d84\final_step_53.png"
shot_xai = r"C:\Users\rahul\.gemini\antigravity\brain\e7e13116-7a4a-4bcc-ba31-f03cd597e129\browser_evidence\5cb7716c-b6a3-4f18-b58c-0e5487f37d84\final_step_38.png"
shot_verify = r"C:\Users\rahul\.gemini\antigravity\brain\e7e13116-7a4a-4bcc-ba31-f03cd597e129\browser_evidence\7b427d6e-9237-4411-830c-c46f46f97470\final_step_21.png"

# Save clean full captures AND readable content-focused crops so every metric is legible
for label, src, crop_box in [
    ("dash_overview_full.png", shot_overview, None),
    ("dash_overview_panel.png", shot_overview, (0.0, 0.0, 1.0, 0.910)),
    ("dash_temporal_prediction.png", shot_temporal, (0.165, 0.055, 0.995, 0.96)),
    ("dash_xai_rootcause.png", shot_xai, (0.165, 0.055, 0.995, 0.86)),
    ("dash_healing_verification.png", shot_verify, (0.181, 0.055, 0.995, 0.98)),
    ("dash_verify_panel.png", shot_verify, (0.181, 0.055, 0.995, 0.77)),
]:
    im = Image.open(src)
    if crop_box is not None:
        iw, ih = im.size
        im_out = im.crop((
            int(iw * crop_box[0]),
            int(ih * crop_box[1]),
            int(iw * crop_box[2]),
            int(ih * crop_box[3]),
        ))
    else:
        im_out = im
    dst = os.path.join(ASSETS_DIR, label)
    im_out.save(dst, "PNG")
    print(f"{label}: src={im.size} -> saved={im_out.size}")

# 3. Light-background verified experimental benchmark figures
fig_base = r"C:\Users\rahul\.gemini\antigravity\brain\e7e13116-7a4a-4bcc-ba31-f03cd597e129"
for fig in [
    "fig4_model_comparison_light.png",
    "fig5_scenario_performance_light.png",
    "fig6_xai_contributions_light.png",
    "fig7_verification_light.png",
]:
    src = os.path.join(fig_base, fig)
    dst = os.path.join(ASSETS_DIR, fig)
    shutil.copy2(src, dst)
    im = Image.open(dst)
    print(f"{fig}: {im.size}")

print("ALL ASSETS PREPARED.")
