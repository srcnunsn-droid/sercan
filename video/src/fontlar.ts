import "@fontsource/anton/latin-400.css";
import "@fontsource/anton/latin-ext-400.css";
import "@fontsource-variable/archivo/wght.css";
import { useEffect, useState } from "react";
import { cancelRender, continueRender, delayRender } from "remotion";

export const ANTON = "Anton";
export const ARCHIVO = "Archivo Variable";

// Türkçe harfler ayrı bir font dosyasında (latin-ext) olduğu için örnek metinde
// geçmeleri gerekiyor; yoksa ş, ğ, İ yedek fontla çizilir.
const ORNEK = "0123456789 abcçdefgğhıijklmnoöprsştuüvyz ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ";

export const useFontlar = () => {
  const [hazir, setHazir] = useState(false);
  const [bekle] = useState(() => delayRender("Fontlar yükleniyor"));

  useEffect(() => {
    Promise.all([
      document.fonts.load(`400 100px "${ANTON}"`, ORNEK),
      document.fonts.load(`700 100px "${ARCHIVO}"`, ORNEK),
    ])
      .then(() => {
        setHazir(true);
        continueRender(bekle);
      })
      .catch((hata) => cancelRender(hata));
  }, [bekle]);

  return hazir;
};
