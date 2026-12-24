import { Composition } from "remotion";
import { SayiVurgu, type SayiVurguProps, sureHesapla } from "./SayiVurgu";

// Videodaki bütün yazı ve renkler burada. Vurgu ekleyip çıkarınca süre
// kendiliğinden değişir.
const varsayilan: SayiVurguProps = {
  vurgular: [
    { sayi: 150, etiket: "kare", zemin: "#FF4A26", yazi: "#1B0A3C" },
    { sayi: 5, etiket: "saniye", zemin: "#FFC61A", yazi: "#1B0A3C" },
    { sayi: 0, etiket: "kamera", zemin: "#12B886", yazi: "#1B0A3C" },
  ],
  kapanis: ["Bu videoyu", "kod çizdi."],
  kapanisZemin: "#1B0A3C",
  kapanisYazi: "#FFC61A",
};

export const Root: React.FC = () => (
  <Composition
    id="SayiVurgu"
    component={SayiVurgu}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={sureHesapla(varsayilan.vurgular.length)}
    defaultProps={varsayilan}
    calculateMetadata={({ props }) => ({
      durationInFrames: sureHesapla(props.vurgular.length),
    })}
  />
);
