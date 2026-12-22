# Camera ISP Pipeline & White Balance Interactive Lab (`isp-lab`)

- Live: https://researchnote.org/isp-lab/
- Build: `python3 build_site.py`

Interactive browser-only Camera ISP pipeline & White Balance lab:
1. Physical illuminant (2500K–9000K) & EV exposure (Linear RAW)
2. Sensor Gaussian noise & full-well saturation clipping
3. Automatic White Balance (Gray-World / White-Patch / Shades-of-Gray / Ideal / Manual)
4. 3×3 Color Correction Matrix (CCM)
5. Filmic S-curve non-linear tone mapping
6. sRGB gamma (IEC 61966-2-1) & 8-bit quantization

Includes live RGB histogram, white-reference drift & angular error meter, user image upload (100% client-side), and linear-inverse irreversibility residual RMSE proof.
