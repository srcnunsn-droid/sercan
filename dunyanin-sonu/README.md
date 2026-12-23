# Dünyanın Sonu

37 saniyelik kısa film: `dunyanin-sonu.mp4` (1920x1080, 24 fps, sesli).

| Plan | Sahne | Araç |
|---|---|---|
| 1 | Asteroit Dünya'ya yaklaşıyor | Blender (Cycles) |
| 2 | Kentin üstünde ateş topu | Blender |
| 3 | Uzaydan çarpma anı | Three.js |
| 4 | Tsunami kenti yutuyor | Blender |
| 5 | Gezegen parçalanıyor | Three.js |
| 6 | Enkaz, sönen ışıklar, başlık | Blender |

## Yeniden üretmek

```bash
pip install bpy numpy scipy pillow
```
```bash
python blender/shots.py --shot 1 --out renders/s1 --scale 0.667 --spp 8
```
```bash
npm install && node threejs/render.js --shot 3 --out renders/s3
```
```bash
python post/kurgu.py renders dunyanin-sonu.mp4
```

Blender planları 1, 2, 4, 6; Three.js planları 3, 5. `kurgu.py` altı planın `renders/s1` ... `renders/s6` içinde olmasını bekler ve sesi `post/ses.py` ile üretir. ffmpeg, Playwright/Chromium ve Inter yazı tipi gerekir.

Dünya dokuları NASA Blue Marble / Black Marble kaynaklıdır (`three-globe` paketinden). Ses tamamen kodla sentezlenmiştir.
