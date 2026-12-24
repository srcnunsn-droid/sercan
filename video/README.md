# Kodla video (Remotion)

Videolar bu klasörde React koduyla yazılır, MP4 olarak çıkar.

## Komutlar

```
npm install       # ilk seferde bir kez
npm run studio    # tarayıcıda canlı önizleme
npm run render    # out/sayi-vurgu.mp4 dosyasını üretir
```

Node.js gerekir. FFmpeg'i ayrıca kurmaya gerek yok, Remotion kendi içinde getirir.

## Videoyu değiştirmek

Yazılar, sayılar ve renkler `src/Root.tsx` içindeki `varsayilan` bölümünde.
Vurgu ekleyip çıkarınca videonun süresi kendiliğinden değişir.

| Dosya | İçinde ne var |
|---|---|
| `src/Root.tsx` | Metin, renk, boyut (1080x1920, 30 fps) |
| `src/SayiVurgu.tsx` | Sahneler ve hareketler |
| `src/fontlar.ts` | Fontlar (Anton, Archivo) |

`node_modules/` ve `out/` repoya kaydedilmez.
