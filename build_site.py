#!/usr/bin/env python3
"""Build script for Camera ISP Pipeline & White Balance Lab (https://researchnote.org/isp-lab/)."""
import json
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent
PUB = ROOT / 'public'
PUB.mkdir(parents=True, exist_ok=True)


def make_og_image(path: pathlib.Path):
    w, h = 1200, 630
    img = Image.new('RGB', (w, h), (15, 20, 32))
    d = ImageDraw.Draw(img)

    # Subtle grid
    for x in range(0, w, 60):
        d.line([(x, 0), (x, h)], fill=(26, 34, 52), width=1)
    for y in range(0, h, 60):
        d.line([(0, y), (w, y)], fill=(26, 34, 52), width=1)

    # Top accent bar
    d.rectangle([0, 0, w, 10], fill=(245, 158, 11))

    # Draw 6 ISP pipeline stage boxes across bottom half
    stages = [
        ('1. RAW', (59, 130, 246)),
        ('2. Clip', (16, 185, 129)),
        ('3. AWB', (245, 158, 11)),
        ('4. CCM', (139, 92, 246)),
        ('5. Tone', (236, 72, 153)),
        ('6. sRGB', (239, 68, 68)),
    ]
    font_paths = [
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    ]
    font_big = font_med = font_sm = None
    for fp in font_paths:
        if pathlib.Path(fp).exists():
            font_big = ImageFont.truetype(fp, 52)
            font_med = ImageFont.truetype(fp, 28)
            font_sm = ImageFont.truetype(fp, 22)
            break
    if font_big is None:
        font_big = font_med = font_sm = ImageFont.load_default()

    d.text((64, 56), 'RESEARCHNOTE.ORG / ISP-LAB', fill=(251, 191, 36), font=font_sm)
    d.text((64, 108), 'Camera ISP Pipeline &', fill=(248, 250, 252), font=font_big)
    d.text((64, 174), 'White Balance Interactive Lab', fill=(96, 165, 250), font=font_big)
    d.text((64, 254), 'RAW -> Clip -> AWB (Gray-World / White-Patch) -> CCM -> Tone Curve -> Gamma sRGB', fill=(203, 213, 225), font=font_sm)

    bx = 64
    by = 340
    bw = 160
    bh = 110
    gap = 22
    for idx, (label, col) in enumerate(stages):
        x0 = bx + idx * (bw + gap)
        d.rounded_rectangle([x0, by, x0 + bw, by + bh], radius=14, fill=(24, 32, 48), outline=col, width=3)
        d.rectangle([x0 + 14, by + 16, x0 + bw - 14, by + 26], fill=col)
        d.text((x0 + 18, by + 48), label, fill=(248, 250, 252), font=font_med)
        if idx < len(stages) - 1:
            ax = x0 + bw + 4
            ay = by + bh // 2
            d.line([(ax, ay), (ax + gap - 8, ay)], fill=(148, 163, 184), width=3)

    d.text((64, 515), 'Live RGB Histogram  |  White-Patch Drift Meter  |  Linear-Inverse Irreversibility Proof', fill=(148, 163, 184), font=font_sm)
    d.text((64, 558), 'Hikaru Miyashita  |  https://researchnote.org/isp-lab/', fill=(100, 116, 139), font=font_sm)
    img.save(path)


TECH_LD = json.dumps({
    '@context': 'https://schema.org',
    '@type': 'TechArticle',
    'headline': 'カメラ ISP パイプライン ＆ ホワイトバランス実験室｜RAW から sRGB まで 1 ステップずつ触って理解する',
    'description': 'センサー線形 RAW から飽和クリップ・AWB（Gray-World / White-Patch / Shades-of-Gray）・3×3 CCM・非線形トーンカーブ・sRGB ガンマ符号化までをブラウザ上で 1 段階ずつ ON/OFF 実験できるインタラクティブ ISP 実験室。',
    'url': 'https://researchnote.org/isp-lab/',
    'inLanguage': 'ja',
    'datePublished': '2026-12-22',
    'dateModified': '2026-12-22',
    'author': {
        '@type': 'Person',
        'name': 'Hikaru Miyashita',
        'alternateName': '宮下 晃',
        'url': 'https://researchnote.org/about/',
    },
    'about': [
        {'@type': 'Thing', 'name': 'Image Signal Processor'},
        {'@type': 'Thing', 'name': 'Automatic White Balance'},
        {'@type': 'Thing', 'name': 'Color Constancy'},
        {'@type': 'Thing', 'name': 'Computer Vision'},
    ],
}, ensure_ascii=False)

FAQ_LD = json.dumps({
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    'mainEntity': [
        {
            '@type': 'Question',
            'name': 'なぜ単色の背景（緑のテーブルなど）を撮ると、白い物体まで紫（マゼンタ）に色被りするのですか？',
            'acceptedAnswer': {
                '@type': 'Answer',
                'text': '多くのカメラの AWB が使う Gray-World 仮説は「画面全体の RGB 平均は無彩色（灰色）になるはず」と仮定します。背景の大部分が緑だと画面平均の G が大きくなり、ISP が「緑色の照明が当たっている」と誤認して全画素の G を下げ R・B を上げるため、もともと無彩色だった白い物体までマゼンタへ引っ張られます。',
            },
        },
        {
            '@type': 'Question',
            'name': '撮影後の sRGB 画像に線形スケーリング（RGB 係数掛け）をしても、AWB ミスを完全に戻せないのはなぜですか？',
            'acceptedAnswer': {
                '@type': 'Answer',
                'text': 'AWB ゲインは ISP 内部で非線形 S 字トーンカーブ・ガンマ符号化（約 1/2.2 乗）・8bit 飽和クリップの前に掛けられます。非線形写像と対角行列は可換でないうえ、255 クリップでハイライトの情報が物理的に欠落するため、最終 sRGB 上から線形スケーリングしても逆変換できません。',
            },
        },
        {
            '@type': 'Question',
            'name': '画像認識・物体検出の現場で最初に切るべきカメラ自動機能は何ですか？',
            'acceptedAnswer': {
                '@type': 'Answer',
                'text': '固定環境・検査・監視カメラでは Auto White Balance（AWB）、Auto Exposure（AE）、Auto Gain（AGC）、過度な輪郭強調（Sharpness）の 4 つを真っ先に手動固定すべきです。固定できない屋外・携帯カメラ環境では、Afifi & Brown（ICCV 2019）の 3×9 多項式 WB 拡張やカラーチェッカー基準較正を併用します。',
            },
        },
    ],
}, ensure_ascii=False)

HTML_TEMPLATE = r'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>カメラ ISP パイプライン ＆ ホワイトバランス実験室｜RAW から sRGB まで触って理解する</title>
<meta name="description" content="センサー線形 RAW から飽和クリップ・AWB（Gray-World / White-Patch / Shades-of-Gray）・3×3 CCM・非線形トーンカーブ・sRGB ガンマまでを 1 ステップずつ ON/OFF できるブラウザ完結 ISP 実験室。単色背景での AWB 誤爆や線形逆変換の不可逆性をリアルタイム数値と RGB ヒストグラムで検証。">
<link rel="canonical" href="https://researchnote.org/isp-lab/">
<link rel="alternate" hreflang="ja" href="https://researchnote.org/isp-lab/">
<link rel="alternate" hreflang="en" href="https://researchnote.org/isp-lab/en/">
<link rel="alternate" hreflang="x-default" href="https://researchnote.org/isp-lab/">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Research Note">
<meta property="og:title" content="カメラ ISP パイプライン ＆ ホワイトバランス実験室｜RAW から sRGB まで触って理解する">
<meta property="og:description" content="RAW → クリップ → AWB → 3×3 CCM → 非線形トーンカーブ → ガンマ sRGB を 1 ステップずつ触って検証できるインタラクティブ実験室。手元の画像ドロップにも対応。">
<meta property="og:url" content="https://researchnote.org/isp-lab/">
<meta property="og:image" content="https://researchnote.org/isp-lab/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous" onload="renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'\\(',right:'\\)',display:false}],throwOnError:false});"></script>
<script type="application/ld+json">__TECH_LD__</script>
<script type="application/ld+json">__FAQ_LD__</script>
<style>
:root{
  color-scheme:light;
  --bg:#f4f3ef; --paper:#ffffff; --ink:#1d1d1b; --sub:#5a5852; --line:#dcd9d0;
  --hero:#101624; --acc:#2563eb; --acc-soft:#e6effd; --warm:#d97706; --teal:#0f766e; --red:#dc2626; --purple:#7c3aed;
}
@media (prefers-color-scheme:dark){
  :root{
    color-scheme:dark;
    --bg:#101217; --paper:#181b22; --ink:#ecebe7; --sub:#a3a8b3; --line:#2c313d;
    --hero:#0a0e18; --acc:#60a5fa; --acc-soft:#1b2942; --warm:#fbbf24; --teal:#2dd4bf; --red:#f87171; --purple:#a78bfa;
  }
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Hiragino Sans","Noto Sans JP","Yu Gothic",system-ui,sans-serif;line-height:1.8;font-size:16px}
a{color:var(--acc)}
code,pre{font-family:"SFMono-Regular",Menlo,Consolas,monospace}
:not(pre)>code{background:var(--acc-soft);padding:1px 6px;border-radius:4px;font-size:.88em}
.wrap{max-width:1060px;margin:0 auto;padding:0 20px}
header.hero{background:var(--hero);color:#f3f4f6;padding:44px 0 38px;border-bottom:4px solid var(--warm)}
.eyebrow{font-size:12.5px;letter-spacing:.11em;color:#fbbf24;margin:0 0 8px;text-transform:uppercase;font-weight:700}
.hero h1{font-size:clamp(24px,4.5vw,38px);line-height:1.3;margin:0 0 12px}
.hero .lead{font-size:15.5px;max-width:54em;margin:0 0 18px;color:#cbd5e1}
.pills{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}
.pills span{font-size:12.5px;padding:3px 10px;border-radius:999px;background:#1e293b;border:1px solid #334155;color:#e2e8f0}
.hero-links{display:flex;flex-wrap:wrap;gap:10px}
.btn{display:inline-block;padding:8px 16px;border-radius:999px;font-size:13.5px;font-weight:700;text-decoration:none;border:1px solid #475569;color:#f3f4f6;cursor:pointer;background:transparent}
.btn.primary{background:var(--acc);border-color:var(--acc);color:#fff}
.btn.sm{padding:6px 12px;font-size:12.5px;color:var(--ink);border-color:var(--line);background:var(--paper)}
.btn.sm.on{background:var(--acc);border-color:var(--acc);color:#fff}
main{padding:16px 0 64px}
section{margin:46px 0}
h2{font-size:22px;line-height:1.4;margin:0 0 14px;padding-top:10px;border-top:3px solid var(--ink)}
h2 .no{color:var(--acc);margin-right:.4em}
h3{font-size:17.5px;margin:0 0 8px}
p{margin:0 0 .9em}
.card{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:14px 0}
.lab-shell{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:18px;box-shadow:0 6px 24px rgba(15,23,42,.06)}
.scene-bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:14px;padding-bottom:12px;border-bottom:1px solid var(--line)}
.lab-grid{display:grid;grid-template-columns:1.15fr .85fr;gap:18px;align-items:start}
@media (max-width:860px){.lab-grid{grid-template-columns:1fr}}
.canvas-box{position:relative;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#090d16}
.canvas-box canvas{display:block;width:100%;height:auto}
.canvas-row{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px}
@media (max-width:560px){.canvas-row{grid-template-columns:1fr}}
.cap{font-size:12px;color:var(--sub);padding:5px 10px;background:rgba(0,0,0,.04);border-top:1px solid var(--line);display:flex;justify-content:space-between;gap:8px}
.hist-box{border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#0d111a;margin-top:10px}
.hist-box canvas{display:block;width:100%;height:110px}
.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin-top:10px}
.m-box{background:var(--bg);border:1px solid var(--line);border-radius:9px;padding:10px 12px}
.m-box .k{font-size:11.5px;color:var(--sub);display:block}
.m-box .v{font-size:15.5px;font-weight:700;font-variant-numeric:tabular-nums}
.swatch{display:inline-block;width:14px;height:14px;border-radius:3px;border:1px solid rgba(128,128,128,.5);vertical-align:-2px;margin-right:5px}
.stage{border:1px solid var(--line);border-radius:10px;padding:11px 13px;margin-bottom:9px;background:var(--bg)}
.stage-hd{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px}
.stage-hd label{font-weight:700;font-size:14px;display:flex;align-items:center;gap:7px;cursor:pointer}
.badge{font-size:11px;padding:1px 7px;border-radius:999px;font-weight:700;color:#fff}
.ctrl{display:flex;align-items:center;gap:10px;font-size:13px;margin:5px 0}
.ctrl span.lbl{min-width:96px;color:var(--sub)}
.ctrl input[type=range]{flex:1;accent-color:var(--acc)}
.ctrl select{flex:1;padding:5px 8px;border-radius:6px;border:1px solid var(--line);background:var(--paper);color:var(--ink);font-size:13px}
.ctrl .val{min-width:58px;text-align:right;font-variant-numeric:tabular-nums;font-weight:700}
.inv-box{margin-top:10px;padding:12px 14px;border-radius:10px;border:1px dashed var(--warm);background:rgba(217,119,6,.07);font-size:13.5px}
.drop-zone{border:1.5px dashed var(--acc);border-radius:8px;padding:6px 12px;font-size:12.5px;cursor:pointer;background:var(--acc-soft);color:var(--ink);font-weight:700}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:14px}
table{width:100%;border-collapse:collapse;font-size:14px;margin:12px 0;background:var(--paper)}
th,td{border:1px solid var(--line);padding:9px 11px;text-align:left;vertical-align:top}
th{background:var(--bg);font-weight:700}
.formula-card{background:var(--paper);border-left:4px solid var(--acc);border-top:1px solid var(--line);border-right:1px solid var(--line);border-bottom:1px solid var(--line);border-radius:0 10px 10px 0;padding:14px 18px;margin:14px 0;overflow-x:auto}
.warn-box{background:rgba(220,38,38,.07);border-left:4px solid var(--red);padding:13px 16px;border-radius:0 10px 10px 0;margin:14px 0}
.tip-box{background:rgba(15,118,110,.08);border-left:4px solid var(--teal);padding:13px 16px;border-radius:0 10px 10px 0;margin:14px 0}
.pipe-flow{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:12px 0;font-size:13px;font-weight:700}
.pipe-node{padding:5px 10px;border-radius:8px;border:1px solid var(--line);background:var(--paper)}
details{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:10px 0}
summary{font-weight:700;cursor:pointer}
.note{font-size:13.5px;color:var(--sub)}
/* スマホで横にはみ出さない */
.lab-grid>*,.calc-grid>*{min-width:0}.mathbox,.katex-display{position:relative}code{overflow-wrap:anywhere}pre code{overflow-wrap:normal}@media(max-width:640px){table{display:block;overflow-x:auto}.ctrl{flex-wrap:wrap}.ctrl select,.ctrl input[type=range]{min-width:0}}
</style>
</head>
<body>
<header class="hero">
  <div class="wrap">
    <p class="eyebrow">INTERACTIVE COMPUTER VISION &amp; CAMERA PHYSICS LAB</p>
    <h1>カメラ ISP パイプライン ＆ ホワイトバランス実験室</h1>
    <p class="lead">画像認識モデルが見ているのは「物理的な光（RAW）」ではなく、カメラ内部の ISP が <strong>飽和クリップ → AWB → 3×3 CCM → 非線形トーンカーブ → ガンマ符号化</strong> を通して焼き込んだ sRGB 画像です。6 段階すべてをブラウザ上で 1 ステップずつ ON/OFF して、なぜ単色背景で白い物体が紫に転ぶのか、なぜ後から線形補正で戻せないのかを実測できます。</p>
    <div class="pills">
      <span>ブラウザ完結（画像送信ゼロ）</span>
      <span>6 ステージ個別 ON/OFF</span>
      <span>Gray-World / White-Patch / Shades-of-Gray</span>
      <span>ライブ RGB ヒストグラム ＆ 線形逆変換誤差</span>
    </div>
    <div class="hero-links">
      <a class="btn primary" href="#lab">実験室を触る ↓</a>
      <a class="btn" href="#math">6 ステージの数式</a>
      <a class="btn" href="#irreversible">線形補正で戻せない証明</a>
      <a class="btn" href="https://researchnote.org/wb-fool-dl/">関連：Afifi &amp; Brown (ICCV 2019) 解説 →</a>
      <a class="btn" href="en/">English Version →</a>
    </div>
  </div>
</header>

<main class="wrap">

<section id="lab">
  <h2><span class="no">01</span>インタラクティブ ISP パイプライン実験室</h2>
  <p>左が<strong>「理想現像（基準 Ground Truth）」</strong>、右が<strong>「現在の ISP パイプライン出力」</strong>です。まずは <strong>「緑一色のテーブル」</strong> を選んだ状態で Stage 3 の AWB を <code>Gray-World</code> に切り替えてみてください。白いカードが一瞬でマゼンタ（紫）へ引きずられる現象をそのまま観測できます。</p>

  <div class="lab-shell">
    <div class="scene-bar">
      <strong style="font-size:13.5px">シーン選択：</strong>
      <button type="button" class="btn sm on" data-scene="green">緑一色のテーブル（AWB 誤爆デモ）</button>
      <button type="button" class="btn sm" data-scene="checker">カラーチェッカー 24色</button>
      <button type="button" class="btn sm" data-scene="mixed">電球色×青空 混合光源</button>
      <label class="drop-zone" for="imgUpload">自分の画像をドロップ / 選択</label>
      <input id="imgUpload" type="file" accept="image/*" style="display:none">
      <button type="button" class="btn sm" id="btnReset">初期設定に戻す</button>
    </div>

    <div class="lab-grid">
      <div>
        <div class="canvas-row">
          <div class="canvas-box">
            <canvas id="cvRef" width="320" height="220"></canvas>
            <div class="cap"><span>基準（理想 WB ＋ 標準 ISP）</span><span id="refPatchTxt">白パッチ: —</span></div>
          </div>
          <div class="canvas-box">
            <canvas id="cvOut" width="320" height="220"></canvas>
            <div class="cap"><span>現在の ISP 出力</span><span id="outPatchTxt">白パッチ: —</span></div>
          </div>
        </div>

        <div class="hist-box">
          <canvas id="cvHist" width="640" height="110"></canvas>
          <div class="cap" style="background:#111827;color:#cbd5e1;border-top-color:#1f2937">
            <span>ライブ RGB ヒストグラム（右端の壁＝255 飽和クリップ）</span>
            <span id="clipRateTxt">飽和率: 0.0%</span>
          </div>
        </div>

        <div class="metrics">
          <div class="m-box">
            <span class="k">白基準パッチの RGB</span>
            <span class="v" id="mWhiteRgb">—</span>
          </div>
          <div class="m-box">
            <span class="k">適用 AWB ゲイン (gR, gG, gB)</span>
            <span class="v" id="mGains">—</span>
          </div>
          <div class="m-box">
            <span class="k">白基準の角度誤差 Δθ</span>
            <span class="v" id="mAngle">—</span>
          </div>
          <div class="m-box">
            <span class="k">基準との全体 RMSE</span>
            <span class="v" id="mRmse">—</span>
          </div>
        </div>

        <div class="inv-box">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
            <strong>実験：sRGB 出力に「後から線形ゲイン補正」を掛けて元に戻るか？</strong>
            <label style="cursor:pointer;font-weight:700"><input type="checkbox" id="chkLinearInv"> 出力へ最適線形ゲインを適用して確認</label>
          </div>
          <p class="note" id="invStatus" style="margin:6px 0 0">チェックを入れると、白パッチを (200,200,200) へ強制一致させる線形スケールを sRGB 出力に適用し、それでも残る非線形・クリップ残差 RMSE を計測します。</p>
        </div>
      </div>

      <div>
        <div class="stage">
          <div class="stage-hd">
            <label><input type="checkbox" id="st1" checked> Stage 1：物理光源 ＆ 露出（線形 RAW）</label>
            <span class="badge" style="background:#2563eb">Linear</span>
          </div>
          <div class="ctrl"><span class="lbl">照明の色温度</span><input type="range" id="kelvin" min="2500" max="9000" step="100" value="5500"><span class="val" id="vKelvin">5500 K</span></div>
          <div class="ctrl"><span class="lbl">露出補正 (EV)</span><input type="range" id="ev" min="-1.5" max="1.8" step="0.1" value="0.0"><span class="val" id="vEv">+0.0 EV</span></div>
        </div>

        <div class="stage">
          <div class="stage-hd">
            <label><input type="checkbox" id="st2" checked> Stage 2：センサー飽和クリップ ＆ ノイズ</label>
            <span class="badge" style="background:#0f766e">Non-linear</span>
          </div>
          <div class="ctrl"><span class="lbl">センサーノイズ</span><input type="range" id="noise" min="0" max="0.08" step="0.005" value="0.005"><span class="val" id="vNoise">0.5%</span></div>
          <div class="ctrl"><span class="lbl">井戸飽和上限</span><input type="range" id="well" min="0.55" max="1.2" step="0.05" value="1.0"><span class="val" id="vWell">1.00</span></div>
        </div>

        <div class="stage">
          <div class="stage-hd">
            <label><input type="checkbox" id="st3" checked> Stage 3：AWB（オートホワイトバランス）</label>
            <span class="badge" style="background:#d97706">Diagonal</span>
          </div>
          <div class="ctrl">
            <span class="lbl">アルゴリズム</span>
            <select id="awbMode">
              <option value="grayworld" selected>Gray-World（全画素平均＝無彩色と仮定）</option>
              <option value="ideal">理想 WB（既知の光源で完全補正）</option>
              <option value="whitepatch">White-Patch / Max-RGB（最大値＝白と仮定）</option>
              <option value="shades">Shades-of-Gray（Minkowski p=6）</option>
              <option value="manual">手動ゲイン（AWB ミスを直接作る）</option>
            </select>
          </div>
          <div class="ctrl" id="rowManR" style="display:none"><span class="lbl">手動 gR</span><input type="range" id="manR" min="0.5" max="2.2" step="0.05" value="1.35"><span class="val" id="vManR">1.35</span></div>
          <div class="ctrl" id="rowManB" style="display:none"><span class="lbl">手動 gB</span><input type="range" id="manB" min="0.5" max="2.2" step="0.05" value="0.75"><span class="val" id="vManB">0.75</span></div>
        </div>

        <div class="stage">
          <div class="stage-hd">
            <label><input type="checkbox" id="st4" checked> Stage 4：3×3 CCM（色空間変換行列）</label>
            <span class="badge" style="background:#7c3aed">3×3 Matrix</span>
          </div>
          <div class="ctrl"><span class="lbl">彩度・色強調</span><input type="range" id="sat" min="0.6" max="1.6" step="0.05" value="1.10"><span class="val" id="vSat">1.10×</span></div>
        </div>

        <div class="stage">
          <div class="stage-hd">
            <label><input type="checkbox" id="st5" checked> Stage 5：非線形 S 字トーンカーブ</label>
            <span class="badge" style="background:#db2777">Non-linear</span>
          </div>
          <div class="ctrl"><span class="lbl">S字コントラスト</span><input type="range" id="tone" min="0" max="1.0" step="0.05" value="0.55"><span class="val" id="vTone">0.55</span></div>
        </div>

        <div class="stage">
          <div class="stage-hd">
            <label><input type="checkbox" id="st6" checked> Stage 6：sRGB ガンマ（1/2.2）＆ 8bit クリップ</label>
            <span class="badge" style="background:#dc2626">sRGB Out</span>
          </div>
          <p class="note" style="margin:2px 0 0">OFF にすると線形出力（暗い RAW 調）のまま表示します。</p>
        </div>
      </div>
    </div>
  </div>
</section>

<section id="math">
  <h2><span class="no">02</span>カメラ ISP 6 ステージの物理と数式</h2>
  <div class="pipe-flow">
    <span class="pipe-node">光スペクトル × 反射率</span> →
    <span class="pipe-node">1. センサー線形 RAW</span> →
    <span class="pipe-node">2. 飽和クリップ</span> →
    <span class="pipe-node">3. AWB 対角ゲイン</span> →
    <span class="pipe-node">4. 3×3 CCM</span> →
    <span class="pipe-node">5. S字トーンカーブ</span> →
    <span class="pipe-node">6. ガンマ ＆ 8bit 出力</span>
  </div>

  <div class="formula-card">
    <h3>Stage 1：センサーに届く線形 RAW 信号</h3>
    <p>物体の分光反射率 \(R(\lambda)\) に照明スペクトル \(L(\lambda)\) が掛かり、CMOS センサーのカラーフィルタ感度 \(S_c(\lambda)\) で積分されます。狭帯域近似（フォン・クリース近似）では、各画素のセンサー値 \(\mathbf{x}_{\text{raw}}\) は真の反射色 \(\mathbf{r}\) と照明色 \(\mathbf{L}=(L_R,L_G,L_B)^\top\) の要素積で書けます。</p>
    $$\mathbf{x}_{\text{raw}}(p) = \mathrm{clip}_{[0, W]}\!\Big(2^{\text{EV}}\cdot \mathrm{diag}(L_R, L_G, L_B)\,\mathbf{r}(p) + \boldsymbol{\epsilon}(p)\Big)$$
    <p class="note">※露出過多で井戸容量 \(W\)（例：12-bit の 4095）を超えると、その瞬間にチャンネル比が壊れて白飛びします。</p>
  </div>

  <div class="formula-card">
    <h3>Stage 3：AWB アルゴリズム 3 種の数式比較</h3>
    <p>カメラは照明 \(\mathbf{L}\) を直接知らないため、画像だけから推定照明 \(\hat{\mathbf{L}}\) を当てて逆ゲイン \(g_c = \mu / \hat{L}_c\) を全画素に掛けます。</p>
    $$\mathbf{x}_{\text{wb}}(p) = \mathrm{diag}(g_R, g_G, g_B)\,\mathbf{x}_{\text{raw}}(p)$$
    <table>
      <thead><tr><th>手法</th><th>照明の推定式 \(\hat{L}_c\)</th><th>得意なシーン</th><th>崩壊する典型シーン</th></tr></thead>
      <tbody>
        <tr>
          <td><strong>Gray-World</strong></td>
          <td>\(\hat{L}_c = \frac{1}{|\Omega|}\sum_{p\in\Omega} x_c(p)\)</td>
          <td>色が均等に混ざった自然風景</td>
          <td><strong>緑のテーブル・青い空・芝生・単色壁</strong>（背景色の補色へ画面全体が転ぶ）</td>
        </tr>
        <tr>
          <td><strong>White-Patch (Max-RGB)</strong></td>
          <td>\(\hat{L}_c = \max_{p\in\Omega} x_c(p)\)</td>
          <td>画面内に鏡面反射や純白物体がある場面</td>
          <td>センサー飽和・色付きネオン・白い物体が存在しないシーン</td>
        </tr>
        <tr>
          <td><strong>Shades-of-Gray (\(L_p\))</strong></td>
          <td>\(\hat{L}_c = \left(\frac{1}{|\Omega|}\sum_{p\in\Omega} x_c(p)^p\right)^{1/p}\)</td>
          <td>\(p=1\)（Gray-World）と \(p=\infty\)（White-Patch）の中間（通常 \(p=6\)）</td>
          <td>背景が広範囲かつ高輝度な単色面だと依然として引きずられる</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="formula-card">
    <h3>Stage 4〜6：3×3 CCM・非線形トーンカーブ・sRGB ガンマ</h3>
    <p>センサー固有の RGB から標準線形 sRGB へ変換する \(3\times 3\) 色変換行列 \(M_{\text{ccm}}\) を掛け、見た目を良くする S 字トーンカーブ \(T(\cdot)\) と sRGB ガンマ符号化 \(\Gamma(\cdot)\) を通します。</p>
    $$\mathbf{y}_{\text{sRGB}}(p) = \mathrm{round}\!\Big(255\cdot \mathrm{clip}_{[0,1]}\!\big(\Gamma\!\left(T\!\left(\mathrm{clip}_{[0,1]}(M_{\text{ccm}}\,\mathbf{x}_{\text{wb}}(p))\right)\right)\big)\Big)$$
    $$\Gamma(u) = \begin{cases} 12.92\,u & (u \le 0.0031308) \\ 1.055\,u^{1/2.4} - 0.055 & (u > 0.0031308) \end{cases}$$
  </div>
</section>

<section id="irreversible">
  <h2><span class="no">03</span>なぜ「sRGB の後から線形ゲイン補正」しても戻せないのか？</h2>
  <div class="warn-box">
    <p><strong>核心：非線形写像 \(f = \Gamma \circ T\) と対角行列 \(D = \mathrm{diag}(g_R,g_G,g_B)\) は可換ではない。</strong></p>
    $$f(D_{\text{wrong}}\,\mathbf{x}) \neq D_{\text{post}}\,f(D_{\text{true}}\,\mathbf{x})$$
  </div>
  <div class="grid2">
    <div class="card">
      <h3>理由 1：S 字カーブの傾きが輝度帯で違う</h3>
      <p>AWB が誤って R を 1.4 倍にすると、中間調の画素が S 字トーンカーブの「肩（高輝度側の寝た領域）」へ押し込まれます。後から sRGB 値に \(1/1.4\) を掛けても、肩で圧縮されたコントラストは戻らず、暗部・中間調・ハイライトで別々の色ズレが残ります。</p>
    </div>
    <div class="card">
      <h3>理由 2：CCM のチャンネル混合と負値クリップ</h3>
      <p>\(M_{\text{ccm}}\) は R・G・B を互いに足し引きするため、AWB ミスで肥大したチャンネルが別チャンネルを押し下げ、\(0\) 未満になった瞬間にクリップで情報が消滅します。</p>
    </div>
    <div class="card">
      <h3>理由 3：8-bit の 255 飽和壁（不可逆）</h3>
      <p>実験室のヒストグラム右端に張り付いた画素（255）は、元の値が 1.05 だったのか 1.80 だったのか区別不能になります。これを線形スケールで割り戻すと、本来白かったハイライトがピンクやシアンに濁ります。</p>
    </div>
    <div class="card">
      <h3>実験室での確認方法</h3>
      <p>上の実験室で <strong>「緑一色のテーブル」＋「Gray-World」＋「EV +0.6」</strong> にし、<strong>「出力へ最適線形ゲインを適用して確認」</strong> にチェックを入れてみてください。白パッチだけは (200,200,200) に戻っても、画像全体の RMSE と有彩色の色相ズレが消えないことが数値で実証されます。</p>
    </div>
  </div>
</section>

<section id="checklist">
  <h2><span class="no">04</span>画像認識・CV エンジニアのための実務チェックリスト</h2>
  <div class="tip-box">
    <strong>単色背景（緑マット・青シート・白壁・金属検査台など）で色分類や物体検出が暴れるときの対策順序</strong>
  </div>
  <table>
    <thead><tr><th>優先度</th><th>対策</th><th>具体的な設定・実装</th></tr></thead>
    <tbody>
      <tr><td><strong>1. 最優先（固定カメラ）</strong></td><td>カメラの自動制御 4 種を切る</td><td>UVC / V4L2 / OpenCV で <code>CAP_PROP_AUTO_WB=0</code>、<code>AUTO_EXPOSURE=1(Manual)</code>、<code>AUTOFOCUS=0</code>、<code>GAIN</code> 固定。照明の色温度を固定値で指定。</td></tr>
      <tr><td><strong>2. 準固定環境</strong></td><td>画面端の無彩色リファレンス較正</td><td>画角の隅に 18% グレー／白基準パッチを常設し、前処理でその領域の RGB から色温度ドリフトを監視・補正。</td></tr>
      <tr><td><strong>3. 撮影条件が制御不能な環境</strong></td><td>非線形 WB データ拡張で学習</td><td>PyTorch の単純な ColorJitter（線形 RGB/HSV）ではなく、<strong>Afifi &amp; Brown（ICCV 2019）の 3×9 多項式カーネル WB 拡張</strong>で実 ISP 誤差を学習時に再現（→ <a href="https://researchnote.org/wb-fool-dl/">詳細解説ページ</a>）。</td></tr>
      <tr><td><strong>4. 悪天候・低照度</strong></td><td>気象・ノイズ耐性ベンチマーク評価</td><td>クリーン精度だけでなく <strong>COCO-C / Cityscapes-C</strong> 相当のノイズ・霧・露出ズレ劣化セットで <code>rPC</code> を必ず測る（→ <a href="https://researchnote.org/winter-detection/">Winter is Coming 解説</a>）。</td></tr>
    </tbody>
  </table>
</section>

<section id="faq">
  <h2><span class="no">05</span>よくある質問</h2>
  <details><summary>自分の写真を読み込んだ場合、サーバーにアップロードされますか？</summary><p>いいえ。<code>FileReader</code> と HTML5 Canvas を使って 100% お使いのブラウザ内メモリだけで計算します。外部サーバーへ画像が送信されることは一切ありません。</p></details>
  <details><summary>なぜ「白い物体」が最初から (200, 200, 200) なのに補正が必要になるのですか？</summary><p>白い物体自体は白色光下で (200, 200, 200) でも、AWB は「個別の物体」ではなく「画面全体の画素分布」を見て照明色を推定するため、周囲が緑一色だと画面全体に強い逆補正（G 減衰・R/B 増幅）が掛かり、無関係な白い物体まで巻き込まれてマゼンタへ歪みます。</p></details>
  <details><summary>カメラから直接 RAW（12bit/16bit Bayer）を DNN に入れれば解決しますか？</summary><p>固定カメラ＋独自学習が可能なら RAW 入力は非常に有効ですが、既存の事前学習モデル（ImageNet / COCO 学習済み）は sRGB 分布を前提としているため、実務では「固定 WB の安定 ISP 出力」か「非線形 WB 拡張を施した sRGB 学習」のどちらかが現実解になります。</p></details>
</section>

</main>

<script>
(function(){
  const W = 320, H = 220;
  const cvRef = document.getElementById('cvRef');
  const cvOut = document.getElementById('cvOut');
  const cvHist = document.getElementById('cvHist');
  const ctxRef = cvRef.getContext('2d');
  const ctxOut = cvOut.getContext('2d');
  const ctxHist = cvHist.getContext('2d');

  // Linear reflectance buffer [W*H*3] in [0,1]
  let sceneBuf = new Float32Array(W * H * 3);
  let whitePatchRect = {x: 130, y: 78, w: 60, h: 64};
  let curScene = 'green';
  let noiseSeed = new Float32Array(W * H * 3);
  for (let i = 0; i < noiseSeed.length; i++) {
    // Box-Muller deterministic Gaussian
    const u1 = Math.max(1e-6, Math.random());
    const u2 = Math.random();
    noiseSeed[i] = Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2);
  }

  function srgbToLin(v) {
    return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
  }
  function linToSrgb(v) {
    v = Math.max(0, Math.min(1, v));
    return v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055;
  }

  // Approximate Planckian locus illuminant RGB (normalized so G=1.0 at 5500K)
  function kelvinToRGB(k) {
    const t = k / 100;
    let r, g, b;
    if (t <= 66) {
      r = 255;
      g = 99.4708025861 * Math.log(t) - 161.1195681661;
      b = t <= 19 ? 0 : 138.5177312231 * Math.log(t - 10) - 305.0447927307;
    } else {
      r = 329.698727446 * Math.pow(t - 60, -0.1332047592);
      g = 288.1221695283 * Math.pow(t - 60, -0.0755148492);
      b = 255;
    }
    r = srgbToLin(Math.max(0, Math.min(255, r)) / 255);
    g = srgbToLin(Math.max(0, Math.min(255, g)) / 255);
    b = srgbToLin(Math.max(0, Math.min(255, b)) / 255);
    const norm = Math.max(1e-4, g);
    return [r / norm, g / norm, b / norm];
  }

  function buildScene(name) {
    curScene = name;
    const off = document.createElement('canvas');
    off.width = W; off.height = H;
    const c = off.getContext('2d');

    if (name === 'green') {
      // Vivid green matte felt background (~75% of area)
      const grad = c.createRadialGradient(160, 110, 20, 160, 110, 210);
      grad.addColorStop(0, '#168a4b');
      grad.addColorStop(1, '#0c5c32');
      c.fillStyle = grad;
      c.fillRect(0, 0, W, H);
      // Subtle table border lines
      c.strokeStyle = 'rgba(255,255,255,0.18)';
      c.lineWidth = 2;
      c.strokeRect(18, 16, W - 36, H - 32);

      // Neutral white reference card in center-left (true reflectance ~0.78 -> ~200 sRGB)
      c.fillStyle = '#cfcfcf';
      c.fillRect(92, 66, 68, 92);
      c.strokeStyle = '#666';
      c.lineWidth = 1.5;
      c.strokeRect(92, 66, 68, 92);
      // Red diamond symbol on white card
      c.fillStyle = '#cc2222';
      c.beginPath();
      c.moveTo(126, 86); c.lineTo(142, 112); c.lineTo(126, 138); c.lineTo(110, 112); c.closePath();
      c.fill();

      // Pure white patch card next to it (for exact measurement)
      c.fillStyle = '#d4d4d4';
      c.fillRect(172, 66, 62, 92);
      c.fillStyle = '#1f2937';
      c.font = 'bold 12px sans-serif';
      c.fillText('WHITE', 182, 148);
      // Skin-tone & neutral chips at bottom
      c.fillStyle = '#c89b7b';
      c.fillRect(34, 152, 42, 34);
      c.fillStyle = '#2563eb';
      c.fillRect(248, 152, 42, 34);
      whitePatchRect = {x: 180, y: 74, w: 46, h: 52};
    } else if (name === 'checker') {
      c.fillStyle = '#222428';
      c.fillRect(0, 0, W, H);
      const colors = [
        '#735244','#c29682','#627a9d','#576c43','#8580b1','#67bdaa',
        '#d67e2c','#505ba6','#c15a63','#5e3c6c','#9dbc40','#e0a32e',
        '#383d96','#469449','#af363c','#e7c71f','#bb5695','#0885a1',
        '#f3f3f2','#c8c8c8','#a0a0a0','#7a7a79','#555555','#343434'
      ];
      const cols = 6, rows = 4, pad = 12, gap = 6;
      const pw = (W - pad * 2 - gap * (cols - 1)) / cols;
      const ph = (H - pad * 2 - gap * (rows - 1)) / rows;
      colors.forEach((col, i) => {
        const r = Math.floor(i / cols), cl = i % cols;
        c.fillStyle = col;
        c.fillRect(pad + cl * (pw + gap), pad + r * (ph + gap), pw, ph);
      });
      // Patch #19 (#f3f3f2) or #20 (#c8c8c8) as white patch
      whitePatchRect = {x: Math.round(pad + pw + gap + 6), y: Math.round(pad + 3 * (ph + gap) + 6), w: Math.round(pw - 12), h: Math.round(ph - 12)};
    } else if (name === 'mixed') {
      // Left side warm indoor lamp wall, right side cool window daylight
      const g1 = c.createLinearGradient(0, 0, W, 0);
      g1.addColorStop(0, '#c78a4e');
      g1.addColorStop(0.5, '#a89f96');
      g1.addColorStop(1, '#5d8ec9');
      c.fillStyle = g1;
      c.fillRect(0, 0, W, H);
      // Table surface
      c.fillStyle = '#5c4636';
      c.fillRect(0, 145, W, 75);
      // Neutral gray/white mug & sheet in center
      c.fillStyle = '#d4d4d4';
      c.fillRect(118, 56, 84, 96);
      c.fillStyle = '#dc2626';
      c.beginPath(); c.arc(72, 132, 24, 0, Math.PI * 2); c.fill();
      c.fillStyle = '#16a34a';
      c.beginPath(); c.arc(248, 132, 24, 0, Math.PI * 2); c.fill();
      whitePatchRect = {x: 132, y: 70, w: 56, h: 66};
    }

    const id = c.getImageData(0, 0, W, H).data;
    for (let i = 0, j = 0; i < id.length; i += 4, j += 3) {
      sceneBuf[j] = srgbToLin(id[i] / 255);
      sceneBuf[j + 1] = srgbToLin(id[i + 1] / 255);
      sceneBuf[j + 2] = srgbToLin(id[i + 2] / 255);
    }
    render();
  }

  function loadUserImage(file) {
    const reader = new FileReader();
    reader.onload = ev => {
      const img = new Image();
      img.onload = () => {
        const off = document.createElement('canvas');
        off.width = W; off.height = H;
        const c = off.getContext('2d');
        c.fillStyle = '#111';
        c.fillRect(0, 0, W, H);
        const scale = Math.min(W / img.width, H / img.height);
        const dw = img.width * scale, dh = img.height * scale;
        c.drawImage(img, (W - dw) / 2, (H - dh) / 2, dw, dh);
        const id = c.getImageData(0, 0, W, H).data;
        for (let i = 0, j = 0; i < id.length; i += 4, j += 3) {
          sceneBuf[j] = srgbToLin(id[i] / 255);
          sceneBuf[j + 1] = srgbToLin(id[i + 1] / 255);
          sceneBuf[j + 2] = srgbToLin(id[i + 2] / 255);
        }
        // Center sample box
        whitePatchRect = {x: Math.round(W * 0.42), y: Math.round(H * 0.42), w: Math.round(W * 0.16), h: Math.round(H * 0.16)};
        document.querySelectorAll('[data-scene]').forEach(b => b.classList.remove('on'));
        render();
      };
      img.src = ev.target.result;
    };
    reader.readAsDataURL(file);
  }

  function filmicTone(x, strength) {
    if (strength <= 0) return x;
    // ACES-like smooth S-curve blended by strength
    const a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;
    const mapped = Math.max(0, Math.min(1, (x * (a * x + b)) / (x * (c * x + d) + e)));
    return x * (1 - strength) + mapped * strength;
  }

  function runPipeline(opts) {
    const N = W * H;
    const buf = new Float32Array(N * 3);
    const ill = opts.st1 ? kelvinToRGB(opts.kelvin) : [1, 1, 1];
    const expScale = opts.st1 ? Math.pow(2, opts.ev) : 1.0;

    // Stage 1 + 2: Illuminant, exposure, noise, full-well clip
    for (let i = 0; i < N * 3; i += 3) {
      let r = sceneBuf[i] * ill[0] * expScale;
      let g = sceneBuf[i + 1] * ill[1] * expScale;
      let b = sceneBuf[i + 2] * ill[2] * expScale;
      if (opts.st2) {
        r += noiseSeed[i] * opts.noise;
        g += noiseSeed[i + 1] * opts.noise;
        b += noiseSeed[i + 2] * opts.noise;
        r = Math.max(0, Math.min(opts.well, r));
        g = Math.max(0, Math.min(opts.well, g));
        b = Math.max(0, Math.min(opts.well, b));
      } else {
        r = Math.max(0, r); g = Math.max(0, g); b = Math.max(0, b);
      }
      buf[i] = r; buf[i + 1] = g; buf[i + 2] = b;
    }

    // Stage 3: AWB gain estimation
    let gains = [1, 1, 1];
    if (opts.st3) {
      if (opts.awbMode === 'ideal') {
        gains = [1 / ill[0], 1 / ill[1], 1 / ill[2]];
      } else if (opts.awbMode === 'grayworld') {
        let sr = 0, sg = 0, sb = 0;
        for (let i = 0; i < N * 3; i += 3) { sr += buf[i]; sg += buf[i + 1]; sb += buf[i + 2]; }
        const mr = Math.max(1e-4, sr / N), mg = Math.max(1e-4, sg / N), mb = Math.max(1e-4, sb / N);
        const avg = (mr + mg + mb) / 3;
        gains = [avg / mr, avg / mg, avg / mb];
      } else if (opts.awbMode === 'whitepatch') {
        let mr = 1e-4, mg = 1e-4, mb = 1e-4;
        for (let i = 0; i < N * 3; i += 3) {
          if (buf[i] > mr) mr = buf[i];
          if (buf[i + 1] > mg) mg = buf[i + 1];
          if (buf[i + 2] > mb) mb = buf[i + 2];
        }
        const m = (mr + mg + mb) / 3;
        gains = [m / mr, m / mg, m / mb];
      } else if (opts.awbMode === 'shades') {
        const p = 6;
        let sr = 0, sg = 0, sb = 0;
        for (let i = 0; i < N * 3; i += 3) {
          sr += Math.pow(buf[i], p);
          sg += Math.pow(buf[i + 1], p);
          sb += Math.pow(buf[i + 2], p);
        }
        const er = Math.max(1e-4, Math.pow(sr / N, 1 / p));
        const eg = Math.max(1e-4, Math.pow(sg / N, 1 / p));
        const eb = Math.max(1e-4, Math.pow(sb / N, 1 / p));
        const avg = (er + eg + eb) / 3;
        gains = [avg / er, avg / eg, avg / eb];
      } else if (opts.awbMode === 'manual') {
        gains = [opts.manR, 1.0, opts.manB];
      }
    }

    // Stage 4: 3x3 CCM (saturation matrix around Rec.709 luminance)
    const s = opts.st4 ? opts.sat : 1.0;
    const lr = 0.2126, lg = 0.7152, lb = 0.0722;
    const m00 = lr + (1 - lr) * s, m01 = lg * (1 - s), m02 = lb * (1 - s);
    const m10 = lr * (1 - s), m11 = lg + (1 - lg) * s, m12 = lb * (1 - s);
    const m20 = lr * (1 - s), m21 = lg * (1 - s), m22 = lb + (1 - lb) * s;

    const out = new Uint8ClampedArray(N * 4);
    let clipped = 0;
    for (let i = 0, k = 0; i < N * 3; i += 3, k += 4) {
      let r = buf[i] * gains[0];
      let g = buf[i + 1] * gains[1];
      let b = buf[i + 2] * gains[2];

      if (opts.st4) {
        const rr = Math.max(0, m00 * r + m01 * g + m02 * b);
        const gg = Math.max(0, m10 * r + m11 * g + m12 * b);
        const bb = Math.max(0, m20 * r + m21 * g + m22 * b);
        r = rr; g = gg; b = bb;
      }
      if (opts.st5) {
        r = filmicTone(r, opts.tone);
        g = filmicTone(g, opts.tone);
        b = filmicTone(b, opts.tone);
      }
      if (opts.st6) {
        if (r >= 0.995 || g >= 0.995 || b >= 0.995) clipped++;
        r = linToSrgb(r);
        g = linToSrgb(g);
        b = linToSrgb(b);
      } else {
        if (r >= 0.995 || g >= 0.995 || b >= 0.995) clipped++;
        r = Math.max(0, Math.min(1, r));
        g = Math.max(0, Math.min(1, g));
        b = Math.max(0, Math.min(1, b));
      }
      out[k] = Math.round(r * 255);
      out[k + 1] = Math.round(g * 255);
      out[k + 2] = Math.round(b * 255);
      out[k + 3] = 255;
    }
    return {data: out, gains, clipPct: (clipped / N) * 100};
  }

  function samplePatch(rgba, rect) {
    let sr = 0, sg = 0, sb = 0, cnt = 0;
    for (let y = rect.y; y < rect.y + rect.h; y++) {
      for (let x = rect.x; x < rect.x + rect.w; x++) {
        const idx = (y * W + x) * 4;
        sr += rgba[idx]; sg += rgba[idx + 1]; sb += rgba[idx + 2]; cnt++;
      }
    }
    return [sr / cnt, sg / cnt, sb / cnt];
  }

  function angularErrorDeg(a, b) {
    const dot = a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
    const na = Math.hypot(a[0], a[1], a[2]);
    const nb = Math.hypot(b[0], b[1], b[2]);
    if (na < 1e-6 || nb < 1e-6) return 0;
    const c = Math.max(-1, Math.min(1, dot / (na * nb)));
    return Math.acos(c) * 180 / Math.PI;
  }

  function computeRmse(a, b) {
    let s = 0;
    const n = (a.length / 4) * 3;
    for (let i = 0; i < a.length; i += 4) {
      const dr = a[i] - b[i], dg = a[i + 1] - b[i + 1], db = a[i + 2] - b[i + 2];
      s += dr * dr + dg * dg + db * db;
    }
    return Math.sqrt(s / n);
  }

  function drawHistogram(rgba) {
    const binsR = new Uint32Array(64), binsG = new Uint32Array(64), binsB = new Uint32Array(64);
    for (let i = 0; i < rgba.length; i += 4) {
      binsR[rgba[i] >> 2]++;
      binsG[rgba[i + 1] >> 2]++;
      binsB[rgba[i + 2] >> 2]++;
    }
    let mx = 1;
    for (let i = 0; i < 64; i++) mx = Math.max(mx, binsR[i], binsG[i], binsB[i]);
    const cw = cvHist.width, ch = cvHist.height;
    ctxHist.fillStyle = '#0d111a';
    ctxHist.fillRect(0, 0, cw, ch);
    ctxHist.strokeStyle = 'rgba(255,255,255,0.08)';
    for (let g = 1; g < 4; g++) {
      ctxHist.beginPath(); ctxHist.moveTo(0, ch * g / 4); ctxHist.lineTo(cw, ch * g / 4); ctxHist.stroke();
    }
    const drawCurve = (bins, stroke, fill) => {
      ctxHist.beginPath();
      ctxHist.moveTo(0, ch);
      for (let i = 0; i < 64; i++) {
        const x = (i / 63) * cw;
        const y = ch - (bins[i] / mx) * (ch - 10);
        ctxHist.lineTo(x, y);
      }
      ctxHist.lineTo(cw, ch);
      ctxHist.closePath();
      ctxHist.fillStyle = fill;
      ctxHist.fill();
      ctxHist.strokeStyle = stroke;
      ctxHist.lineWidth = 1.8;
      ctxHist.stroke();
    };
    drawCurve(binsR, '#f87171', 'rgba(248,113,113,0.22)');
    drawCurve(binsG, '#4ade80', 'rgba(74,222,128,0.22)');
    drawCurve(binsB, '#60a5fa', 'rgba(96,165,250,0.22)');
  }

  function render() {
    const opts = {
      st1: document.getElementById('st1').checked,
      st2: document.getElementById('st2').checked,
      st3: document.getElementById('st3').checked,
      st4: document.getElementById('st4').checked,
      st5: document.getElementById('st5').checked,
      st6: document.getElementById('st6').checked,
      kelvin: +document.getElementById('kelvin').value,
      ev: +document.getElementById('ev').value,
      noise: +document.getElementById('noise').value,
      well: +document.getElementById('well').value,
      awbMode: document.getElementById('awbMode').value,
      manR: +document.getElementById('manR').value,
      manB: +document.getElementById('manB').value,
      sat: +document.getElementById('sat').value,
      tone: +document.getElementById('tone').value,
    };

    document.getElementById('vKelvin').textContent = opts.kelvin + ' K';
    document.getElementById('vEv').textContent = (opts.ev >= 0 ? '+' : '') + opts.ev.toFixed(1) + ' EV';
    document.getElementById('vNoise').textContent = (opts.noise * 100).toFixed(1) + '%';
    document.getElementById('vWell').textContent = opts.well.toFixed(2);
    document.getElementById('vManR').textContent = opts.manR.toFixed(2);
    document.getElementById('vManB').textContent = opts.manB.toFixed(2);
    document.getElementById('vSat').textContent = opts.sat.toFixed(2) + '×';
    document.getElementById('vTone').textContent = opts.tone.toFixed(2);
    const isMan = opts.awbMode === 'manual';
    document.getElementById('rowManR').style.display = isMan ? 'flex' : 'none';
    document.getElementById('rowManB').style.display = isMan ? 'flex' : 'none';

    // Reference: ideal WB + clean ISP (5500K, 0EV, ideal WB, same sat/tone/gamma)
    const refRes = runPipeline({
      st1: true, st2: false, st3: true, st4: opts.st4, st5: opts.st5, st6: true,
      kelvin: 5500, ev: 0, noise: 0, well: 1.0, awbMode: 'ideal', manR: 1, manB: 1, sat: opts.sat, tone: opts.tone,
    });
    const outRes = runPipeline(opts);

    const refW = samplePatch(refRes.data, whitePatchRect);
    let dispData = outRes.data;
    const rawOutW = samplePatch(outRes.data, whitePatchRect);
    const rawRmse = computeRmse(refRes.data, outRes.data);

    const applyInv = document.getElementById('chkLinearInv').checked;
    if (applyInv) {
      const inv = new Uint8ClampedArray(outRes.data.length);
      const kr = refW[0] / Math.max(1, rawOutW[0]);
      const kg = refW[1] / Math.max(1, rawOutW[1]);
      const kb = refW[2] / Math.max(1, rawOutW[2]);
      for (let i = 0; i < inv.length; i += 4) {
        inv[i] = Math.min(255, Math.round(outRes.data[i] * kr));
        inv[i + 1] = Math.min(255, Math.round(outRes.data[i + 1] * kg));
        inv[i + 2] = Math.min(255, Math.round(outRes.data[i + 2] * kb));
        inv[i + 3] = 255;
      }
      dispData = inv;
      const postRmse = computeRmse(refRes.data, dispData);
      document.getElementById('invStatus').innerHTML =
        `sRGB 線形逆スケール (<code>×${kr.toFixed(2)}, ×${kg.toFixed(2)}, ×${kb.toFixed(2)}</code>) を適用中：補正前 RMSE <strong>${rawRmse.toFixed(1)}</strong> → 補正後 残差 RMSE <strong>${postRmse.toFixed(1)}</strong>（非線形トーンカーブ・ガンマ・255 飽和クリップのためゼロに戻らない）`;
    } else {
      document.getElementById('invStatus').textContent =
        'チェックを入れると、白パッチを基準値へ強制一致させる線形スケールを sRGB 出力に適用し、それでも残る非線形・クリップ残差 RMSE を計測します。';
    }

    const outW = samplePatch(dispData, whitePatchRect);
    ctxRef.putImageData(new ImageData(refRes.data, W, H), 0, 0);
    ctxOut.putImageData(new ImageData(dispData, W, H), 0, 0);

    // Draw dashed measurement box on both canvases
    [ctxRef, ctxOut].forEach(ctx => {
      ctx.strokeStyle = 'rgba(251,191,36,0.9)';
      ctx.lineWidth = 1.5;
      ctx.setLineDash([4, 3]);
      ctx.strokeRect(whitePatchRect.x, whitePatchRect.y, whitePatchRect.w, whitePatchRect.h);
      ctx.setLineDash([]);
    });

    drawHistogram(dispData);

    const fmtRgb = v => `(${Math.round(v[0])}, ${Math.round(v[1])}, ${Math.round(v[2])})`;
    const sw = v => `<span class="swatch" style="background:rgb(${Math.round(v[0])},${Math.round(v[1])},${Math.round(v[2])})"></span>`;
    document.getElementById('refPatchTxt').textContent = '白パッチ: ' + fmtRgb(refW);
    document.getElementById('outPatchTxt').textContent = '白パッチ: ' + fmtRgb(outW);
    document.getElementById('mWhiteRgb').innerHTML = sw(outW) + fmtRgb(outW);
    document.getElementById('mGains').textContent = `(${outRes.gains[0].toFixed(2)}, ${outRes.gains[1].toFixed(2)}, ${outRes.gains[2].toFixed(2)})`;
    document.getElementById('mAngle').textContent = angularErrorDeg(refW, outW).toFixed(2) + '°';
    document.getElementById('mRmse').textContent = computeRmse(refRes.data, dispData).toFixed(1) + ' / 255';
    document.getElementById('clipRateTxt').textContent = '飽和率: ' + outRes.clipPct.toFixed(1) + '%';
  }

  document.querySelectorAll('[data-scene]').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('[data-scene]').forEach(b => b.classList.remove('on'));
      btn.classList.add('on');
      buildScene(btn.dataset.scene);
    });
  });

  document.getElementById('imgUpload').addEventListener('change', e => {
    if (e.target.files && e.target.files[0]) loadUserImage(e.target.files[0]);
  });

  document.getElementById('btnReset').addEventListener('click', () => {
    ['st1','st2','st3','st4','st5','st6'].forEach(id => document.getElementById(id).checked = true);
    document.getElementById('kelvin').value = 5500;
    document.getElementById('ev').value = 0;
    document.getElementById('noise').value = 0.005;
    document.getElementById('well').value = 1.0;
    document.getElementById('awbMode').value = 'grayworld';
    document.getElementById('sat').value = 1.10;
    document.getElementById('tone').value = 0.55;
    document.getElementById('chkLinearInv').checked = false;
    document.querySelectorAll('[data-scene]').forEach(b => b.classList.toggle('on', b.dataset.scene === 'green'));
    buildScene('green');
  });

  document.querySelectorAll('input, select').forEach(el => {
    if (el.id !== 'imgUpload') el.addEventListener('input', render);
    if (el.id !== 'imgUpload') el.addEventListener('change', render);
  });

  buildScene('green');
})();
</script>
<script async src="https://unei-dash.web.app/contact.js" data-site="isp-lab"></script>
<script async src="https://unei-dash.web.app/pv.js" data-site="isp-lab"></script>
</body>
</html>
'''


def main():
    make_og_image(PUB / 'og.png')
    html_out = HTML_TEMPLATE.replace('__TECH_LD__', TECH_LD).replace('__FAQ_LD__', FAQ_LD)
    (PUB / 'index.html').write_text(html_out, encoding='utf-8')
    import en_page
    en_out = en_page.build_en(PUB, html_out)
    print(f'Built isp-lab: {PUB / "index.html"} ({len(html_out)} bytes) + en/ ({len(en_out)} bytes) + og.png')


if __name__ == '__main__':
    main()
