"""Generates the native English interactive page at public/en/index.html for isp-lab."""
import json
import pathlib
import re

EN_TECH_LD = json.dumps({
    '@context': 'https://schema.org',
    '@type': 'TechArticle',
    'headline': 'Camera ISP Pipeline & White Balance Interactive Lab | RAW to sRGB Step-by-Step',
    'description': 'Interactive browser lab to toggle all 6 Camera ISP stages (Linear RAW, Well-Capacity Clipping, AWB Gray-World / White-Patch / Shades-of-Gray, 3x3 CCM, S-Curve Tone Mapping, sRGB Gamma) with live RGB histogram and linear-inverse irreversibility RMSE.',
    'url': 'https://researchnote.org/isp-lab/en/',
    'inLanguage': 'en',
    'datePublished': '2026-12-23',
    'dateModified': '2026-12-23',
    'author': {'@type': 'Person', 'name': 'Hikaru Miyashita', 'url': 'https://researchnote.org/about/'},
    'about': [
        {'@type': 'Thing', 'name': 'Image Signal Processor'},
        {'@type': 'Thing', 'name': 'Automatic White Balance'},
        {'@type': 'Thing', 'name': 'Color Constancy'},
        {'@type': 'Thing', 'name': 'Computer Vision'},
    ],
}, ensure_ascii=False)

EN_FAQ_LD = json.dumps({
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    'mainEntity': [
        {
            '@type': 'Question',
            'name': 'Why does a white object turn magenta on a solid green background under Auto White Balance?',
            'acceptedAnswer': {
                '@type': 'Answer',
                'text': 'Gray-World AWB assumes the average RGB of the entire scene should be neutral gray. When green dominates the frame, the ISP misinterprets the scene as illuminated by green light, attenuates G, and boosts R and B globally—pulling truly white objects toward magenta.',
            },
        },
        {
            '@type': 'Question',
            'name': 'Why can you not reverse an AWB mistake by multiplying sRGB pixels by linear RGB gains?',
            'acceptedAnswer': {
                '@type': 'Answer',
                'text': 'AWB gains are applied in linear sensor space before the nonlinear S-curve tone mapping, gamma encoding (~1/2.2), and 8-bit saturation clipping. Because diagonal gain scaling does not commute with nonlinear mappings and clipped highlights permanently lose information, linear scaling in final sRGB cannot invert AWB errors.',
            },
        },
        {
            '@type': 'Question',
            'name': 'Which camera auto-settings should be disabled first in production computer vision pipelines?',
            'acceptedAnswer': {
                '@type': 'Answer',
                'text': 'In controlled industrial or fixed-camera setups, lock Auto White Balance (AWB), Auto Exposure (AE), Auto Gain Control (AGC), and aggressive sharpening first. For unconstrained outdoor/mobile cameras, combine calibration with polynomial WB augmentation (Afifi & Brown, ICCV 2019).',
            },
        },
    ],
}, ensure_ascii=False)


def build_en(pub: pathlib.Path, ja_html: str) -> str:
    # Extract shared <style> and the interactive <script> block cleanly from JA HTML
    style_m = re.search(r'<style>(.*?)</style>', ja_html, re.S)
    script_m = re.search(r'<script>\s*\(function\(\)\{(.*?)\}\)\(\);\s*</script>', ja_html, re.S)
    assert style_m and script_m, 'Failed to extract style/script from isp-lab'
    css = style_m.group(1)
    js = script_m.group(1)
    # Localize the few JS status strings to English
    js = (js
          .replace("白パッチ:", "White Patch:")
          .replace("'飽和率: '", "'Clipped: '")
          .replace("チェックを入れると、白パッチを (200,200,200) へ強制一致させる線形スケールを sRGB 出力に適用し、それでも残る非線形・クリップ残差 RMSE を計測します。",
                   "Check the box to apply an optimal linear RGB gain to the final sRGB output matching the white patch to (200,200,200), and measure the irreversible residual RMSE.")
          .replace("最適線形逆ゲイン適用中：", "Linear inverse gain applied: ")
          .replace("白パッチは一致させても、非線形トーンカーブ＋ガンマ＋飽和クリップのせいで全体 RMSE が ", "Even after forcing the white patch to match, nonlinear tone curve + gamma + clipping leaves residual RMSE = ")
          .replace(" 残ります（完全逆変換は不可能）。", " / 255 (exact linear inversion is impossible)."))

    en_html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Camera ISP Pipeline &amp; White Balance Interactive Lab | RAW to sRGB</title>
<meta name="description" content="Toggle all 6 Camera ISP stages (Linear RAW, Clipping, AWB Gray-World/White-Patch/Shades-of-Gray, 3x3 CCM, Tone Curve, sRGB Gamma) in your browser with live RGB histogram and linear-inverse irreversibility RMSE.">
<link rel="canonical" href="https://researchnote.org/isp-lab/en/">
<link rel="alternate" hreflang="ja" href="https://researchnote.org/isp-lab/">
<link rel="alternate" hreflang="en" href="https://researchnote.org/isp-lab/en/">
<link rel="alternate" hreflang="x-default" href="https://researchnote.org/isp-lab/">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Research Note">
<meta property="og:title" content="Camera ISP Pipeline &amp; White Balance Interactive Lab | RAW to sRGB">
<meta property="og:description" content="Interactive 6-stage Camera ISP simulator: watch Gray-World AWB fail on monochromatic backgrounds and prove why linear sRGB rescaling cannot invert AWB errors.">
<meta property="og:url" content="https://researchnote.org/isp-lab/en/">
<meta property="og:image" content="https://researchnote.org/isp-lab/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous" onload="renderMathInElement(document.body,{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'\\\\(',right:'\\\\)',display:false}}],throwOnError:false}});"></script>
<script type="application/ld+json">{EN_TECH_LD}</script>
<script type="application/ld+json">{EN_FAQ_LD}</script>
<style>{css}</style>
</head>
<body>
<header class="hero">
  <div class="wrap">
    <p class="eyebrow">INTERACTIVE COMPUTER VISION &amp; CAMERA PHYSICS LAB</p>
    <h1>Camera ISP Pipeline &amp; White Balance Lab</h1>
    <p class="lead">Deep vision models rarely see physical light (linear RAW). They see 8-bit sRGB baked through <strong>Sensor Clipping → Auto White Balance (AWB) → 3×3 Color Correction Matrix → Nonlinear Tone Curve → sRGB Gamma</strong>. Toggle every stage live in your browser to see why monochromatic backgrounds break Gray-World AWB and why post-hoc linear RGB scaling cannot undo it.</p>
    <div class="pills">
      <span>100% Client-Side (No Upload)</span>
      <span>6 Toggleable ISP Stages</span>
      <span>Gray-World / White-Patch / Shades-of-Gray</span>
      <span>Live RGB Histogram &amp; Irreversibility RMSE</span>
    </div>
    <div class="hero-links">
      <a class="btn primary" href="#lab">Launch Interactive Lab ↓</a>
      <a class="btn" href="#math">6-Stage Equations</a>
      <a class="btn" href="#irreversible">Irreversibility Proof</a>
      <a class="btn" href="../">日本語版 →</a>
    </div>
  </div>
</header>

<main class="wrap">
<section id="lab">
  <h2><span class="no">01</span>Interactive 6-Stage Camera ISP Simulator</h2>
  <p>Left: <strong>Ideal Ground-Truth Rendering</strong>. Right: <strong>Current ISP Output</strong>. Select <strong>Solid Green Table</strong> and set Stage 3 AWB to <code>Gray-World</code> — watch the neutral white card instantly shift to magenta.</p>

  <div class="lab-shell">
    <div class="scene-bar">
      <strong style="font-size:13.5px">Scene:</strong>
      <button type="button" class="btn sm on" data-scene="green">Solid Green Table (AWB Failure)</button>
      <button type="button" class="btn sm" data-scene="checker">24-Patch ColorChecker</button>
      <button type="button" class="btn sm" data-scene="mixed">Tungsten + Sky Mixed Light</button>
      <label class="drop-zone" for="imgUpload">Upload / Drop Your Image</label>
      <input id="imgUpload" type="file" accept="image/*" style="display:none">
      <button type="button" class="btn sm" id="btnReset">Reset Defaults</button>
    </div>

    <div class="lab-grid">
      <div>
        <div class="canvas-row">
          <div class="canvas-box">
            <canvas id="cvRef" width="320" height="220"></canvas>
            <div class="cap"><span>Reference (Ideal WB + Standard ISP)</span><span id="refPatchTxt">White Patch: —</span></div>
          </div>
          <div class="canvas-box">
            <canvas id="cvOut" width="320" height="220"></canvas>
            <div class="cap"><span>Current ISP Output</span><span id="outPatchTxt">White Patch: —</span></div>
          </div>
        </div>

        <div class="hist-box">
          <canvas id="cvHist" width="640" height="110"></canvas>
          <div class="cap" style="background:#111827;color:#cbd5e1;border-top-color:#1f2937">
            <span>Live RGB Histogram (Right Wall = 255 Saturation Clip)</span>
            <span id="clipRateTxt">Clipped: 0.0%</span>
          </div>
        </div>

        <div class="metrics">
          <div class="m-box"><span class="k">White Patch RGB</span><span class="v" id="mWhiteRgb">—</span></div>
          <div class="m-box"><span class="k">Applied AWB Gains (gR, gG, gB)</span><span class="v" id="mGains">—</span></div>
          <div class="m-box"><span class="k">White Angular Error Δθ</span><span class="v" id="mAngle">—</span></div>
          <div class="m-box"><span class="k">Global RMSE vs Reference</span><span class="v" id="mRmse">—</span></div>
        </div>

        <div class="inv-box">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
            <strong>Experiment: Can Linear RGB Scaling on sRGB Undo an AWB Error?</strong>
            <label style="cursor:pointer;font-weight:700"><input type="checkbox" id="chkLinearInv"> Apply optimal linear sRGB gain &amp; check residual</label>
          </div>
          <p class="note" id="invStatus" style="margin:6px 0 0">Check the box to apply an optimal linear RGB gain to the final sRGB output matching the white patch to (200,200,200), and measure the irreversible residual RMSE.</p>
        </div>
      </div>

      <div>
        <div class="stage">
          <div class="stage-hd"><label><input type="checkbox" id="st1" checked> Stage 1: Linear Sensor RAW</label><span class="badge" style="background:#2563eb">Physics</span></div>
          <div class="ctrl"><span class="lbl">Illuminant (K)</span><input type="range" id="kelvin" min="2500" max="9500" step="100" value="5500"><span class="val" id="vKelvin">5500K</span></div>
          <div class="ctrl"><span class="lbl">Exposure (EV)</span><input type="range" id="ev" min="-2.0" max="2.5" step="0.1" value="0"><span class="val" id="vEv">+0.0</span></div>
          <div class="ctrl"><span class="lbl">Sensor Noise</span><input type="range" id="noise" min="0" max="0.06" step="0.002" value="0.005"><span class="val" id="vNoise">0.005</span></div>
        </div>

        <div class="stage">
          <div class="stage-hd"><label><input type="checkbox" id="st2" checked> Stage 2: Well-Capacity Clip</label><span class="badge" style="background:#059669">Irreversible</span></div>
          <div class="ctrl"><span class="lbl">Ceiling</span><input type="range" id="well" min="0.45" max="1.0" step="0.05" value="1.0"><span class="val" id="vWell">1.00</span></div>
        </div>

        <div class="stage">
          <div class="stage-hd"><label><input type="checkbox" id="st3" checked> Stage 3: Auto White Balance</label><span class="badge" style="background:#d97706">Color Constancy</span></div>
          <div class="ctrl"><span class="lbl">Algorithm</span>
            <select id="awbMode">
              <option value="grayworld" selected>Gray-World (Global Mean)</option>
              <option value="whitepatch">White-Patch (Max RGB)</option>
              <option value="shades">Shades-of-Gray (L6 Minkowski)</option>
              <option value="ideal">Ideal Illuminant Inverse (Oracle)</option>
              <option value="manual">Manual Gains (Below)</option>
            </select>
          </div>
          <div class="ctrl" id="rowManR" style="display:none"><span class="lbl">Manual gR</span><input type="range" id="manR" min="0.5" max="2.2" step="0.05" value="1.35"><span class="val" id="vManR">1.35</span></div>
          <div class="ctrl" id="rowManB" style="display:none"><span class="lbl">Manual gB</span><input type="range" id="manB" min="0.5" max="2.2" step="0.05" value="0.75"><span class="val" id="vManB">0.75</span></div>
        </div>

        <div class="stage">
          <div class="stage-hd"><label><input type="checkbox" id="st4" checked> Stage 4: 3×3 Color Matrix (CCM)</label><span class="badge" style="background:#7c3aed">Color Space</span></div>
          <div class="ctrl"><span class="lbl">Saturation</span><input type="range" id="sat" min="0.4" max="1.8" step="0.05" value="1.10"><span class="val" id="vSat">1.10×</span></div>
        </div>

        <div class="stage">
          <div class="stage-hd"><label><input type="checkbox" id="st5" checked> Stage 5: Nonlinear S-Curve Tone</label><span class="badge" style="background:#db2777">Nonlinear</span></div>
          <div class="ctrl"><span class="lbl">Contrast</span><input type="range" id="tone" min="0" max="1.0" step="0.05" value="0.55"><span class="val" id="vTone">0.55</span></div>
        </div>

        <div class="stage">
          <div class="stage-hd"><label><input type="checkbox" id="st6" checked> Stage 6: sRGB Gamma + 8-bit</label><span class="badge" style="background:#dc2626">Nonlinear</span></div>
          <p class="note" style="margin:0">Applies IEC 61966-2-1 transfer function (\\(\\approx x^{{1/2.2}}\\)) and quantizes to <code>[0, 255]</code>.</p>
        </div>
      </div>
    </div>
  </div>
</section>

<section id="math">
  <h2><span class="no">02</span>The 6 ISP Stages in Exact Equations</h2>
  <div class="formula-card">
    <h3>End-to-End Camera Rendering Pipeline</h3>
    $$\\mathbf{{I}}_{{\\text{{sRGB}}}} = \\mathrm{{quant}}_{{8\\text{{bit}}}}\\Big(\\gamma\\big(\\mathcal{{T}}\\big(\\mathbf{{M}}_{{\\text{{CCM}}}}\\,\\mathbf{{D}}_{{\\text{{AWB}}}}\\,\\mathrm{{clip}}_{{[0,W]}}(\\mathbf{{I}}_{{\\text{{RAW}}}})\\big)\\big)\\Big)$$
    <p class="note">Gray-World AWB computes diagonal gains from the global mean \\(\\bar{{c}} = \\frac{{1}}{{N}}\\sum_i I_{{c,i}}\\): \\(g_c = \\frac{{\\bar{{R}}+\\bar{{G}}+\\bar{{B}}}}{{3\\,\\bar{{c}}}}\\). On a green table where \\(\\bar{{G}} \\gg \\bar{{R}},\\bar{{B}}\\), \\(g_G < 1\\) and \\(g_R, g_B > 1\\) shift every neutral pixel toward magenta.</p>
  </div>
</section>

<section id="irreversible">
  <h2><span class="no">03</span>Why Post-Hoc Linear Scaling Cannot Invert AWB Errors</h2>
  <div class="warn-box">
    <h3>Non-Commutativity + Highlight Information Loss</h3>
    $$\\mathbf{{D}}_{{\\text{{fix}}}}\\,\\gamma\\big(\\mathcal{{T}}(\\mathbf{{D}}_{{\\text{{bad}}}}\\,\\mathbf{{x}})\\big) \\;\\neq\\; \\gamma\\big(\\mathcal{{T}}(\\mathbf{{D}}_{{\\text{{true}}}}\\,\\mathbf{{x}})\\big)$$
    <p style="margin:6px 0 0">Because diagonal gain matrices do not commute with the S-curve \\(\\mathcal{{T}}\\) or gamma \\(\\gamma\\), and because sensor/8-bit clipping permanently destroys clipped highlight ratios, fixing WB errors in final sRGB requires nonlinear polynomial mapping (e.g., Afifi &amp; Brown, ICCV 2019 3×9 polynomial color mapping) or locking AWB at capture time.</p>
  </div>
</section>
</main>
<script>
(() => {{{js}}})();
</script>
<script async src="https://unei-dash.web.app/contact.js" data-site="isp-lab"></script>
<script async src="https://unei-dash.web.app/pv.js" data-site="isp-lab"></script>
</body>
</html>'''
    en_dir = pub / 'en'
    en_dir.mkdir(parents=True, exist_ok=True)
    (en_dir / 'index.html').write_text(en_html, encoding='utf-8')
    return en_html
