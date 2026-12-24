import { fitText } from "@remotion/layout-utils";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  Sequence,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ANTON, ARCHIVO, useFontlar } from "./fontlar";

export type Vurgu = {
  sayi: number;
  etiket: string;
  zemin: string;
  yazi: string;
};

export type SayiVurguProps = {
  vurgular: Vurgu[];
  kapanis: string[];
  kapanisZemin: string;
  kapanisYazi: string;
};

export const VURGU_SURESI = 34;
export const KAPANIS_SURESI = 48;
const GECIS = 10;
const BUYUME = 1.05;

const KENAR = 90;
// Instagram, TikTok ve Shorts arayüzü üstte ve altta bu alanları kapatır.
const UST_BOSLUK = 280;
const ALT_BOSLUK = 420;

const sinirla = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// Her sahne alttan yukarı kayarak bir öncekinin üstünü örter.
const Panel: React.FC<{
  zemin: string;
  ilk: boolean;
  children: React.ReactNode;
}> = ({ zemin, ilk, children }) => {
  const kare = useCurrentFrame();
  const y = ilk
    ? 0
    : interpolate(kare, [0, GECIS], [100, 0], {
        ...sinirla,
        easing: Easing.bezier(0.7, 0, 0.15, 1),
      });
  return (
    <AbsoluteFill style={{ backgroundColor: zemin, transform: `translateY(${y}%)` }}>
      {children}
    </AbsoluteFill>
  );
};

const VurguSahnesi: React.FC<{ vurgu: Vurgu; ilk: boolean }> = ({ vurgu, ilk }) => {
  const kare = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const baslangic = ilk ? 0 : 4;

  const metin = String(vurgu.sayi);
  const boyut = Math.min(
    1000,
    fitText({
      text: metin,
      withinWidth: (width - KENAR * 2) / BUYUME,
      fontFamily: ANTON,
      fontWeight: 400,
    }).fontSize,
  );
  const sayilan = Math.round(
    interpolate(kare, [baslangic, baslangic + 16], [0, vurgu.sayi], {
      ...sinirla,
      easing: Easing.out(Easing.cubic),
    }),
  );
  const giris = spring({ frame: kare - baslangic, fps, config: { damping: 16, stiffness: 170 } });
  const etiketGiris = spring({
    frame: kare - baslangic - 6,
    fps,
    config: { damping: 18, stiffness: 180 },
  });
  const buyume = interpolate(kare, [0, VURGU_SURESI + GECIS], [1, BUYUME]);

  return (
    <AbsoluteFill
      style={{
        color: vurgu.yazi,
        padding: `${UST_BOSLUK}px ${KENAR}px ${ALT_BOSLUK}px`,
        justifyContent: "flex-end",
      }}
    >
      <div style={{ transform: `scale(${buyume})`, transformOrigin: "left bottom" }}>
        <div
          style={{
            fontFamily: ANTON,
            fontSize: boyut,
            lineHeight: 1.12,
            fontVariantNumeric: "tabular-nums",
            whiteSpace: "nowrap",
            transform: `translateY(${(1 - giris) * 260}px) scaleY(${0.7 + giris * 0.3})`,
            transformOrigin: "left bottom",
          }}
        >
          {sayilan}
        </div>
        <div style={{ overflow: "hidden", paddingBottom: 24 }}>
          <div
            style={{
              fontFamily: ARCHIVO,
              fontWeight: 700,
              fontSize: 150,
              letterSpacing: "-0.03em",
              lineHeight: 1.1,
              transform: `translateY(${(1 - etiketGiris) * 120}%)`,
            }}
          >
            {vurgu.etiket}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const KapanisSahnesi: React.FC<{ satirlar: string[]; yazi: string }> = ({ satirlar, yazi }) => {
  const kare = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const boyut = Math.min(
    420,
    ...satirlar.map(
      (s) =>
        fitText({ text: s, withinWidth: width - KENAR * 2, fontFamily: ANTON, fontWeight: 400 })
          .fontSize,
    ),
  );

  return (
    <AbsoluteFill
      style={{
        color: yazi,
        padding: `${UST_BOSLUK}px ${KENAR}px ${ALT_BOSLUK}px`,
        justifyContent: "center",
      }}
    >
      {satirlar.map((satir, i) => {
        const giris = spring({
          frame: kare - 6 - i * 5,
          fps,
          config: { damping: 17, stiffness: 160 },
        });
        return (
          // Alt boşluk ç, ş, ğ kuyruklarının maskede kesilmemesi için; eksi kenar
          // boşluğu satır aralığını sabit tutar.
          <div
            key={i}
            style={{ overflow: "hidden", paddingBottom: boyut * 0.2, marginBottom: boyut * -0.2 }}
          >
            <div
              style={{
                fontFamily: ANTON,
                fontSize: boyut,
                lineHeight: 1.4,
                whiteSpace: "nowrap",
                transform: `translateY(${(1 - giris) * 125}%)`,
              }}
            >
              {satir}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

export const sureHesapla = (vurguSayisi: number) => vurguSayisi * VURGU_SURESI + KAPANIS_SURESI;

export const SayiVurgu: React.FC<SayiVurguProps> = ({
  vurgular,
  kapanis,
  kapanisZemin,
  kapanisYazi,
}) => {
  const fontlarHazir = useFontlar();
  if (!fontlarHazir) {
    return null;
  }

  return (
    <AbsoluteFill style={{ backgroundColor: kapanisZemin }}>
      {vurgular.map((vurgu, i) => (
        <Sequence
          key={i}
          name={`${vurgu.sayi} ${vurgu.etiket}`}
          from={i * VURGU_SURESI}
          durationInFrames={VURGU_SURESI + GECIS}
        >
          <Panel zemin={vurgu.zemin} ilk={i === 0}>
            <VurguSahnesi vurgu={vurgu} ilk={i === 0} />
          </Panel>
        </Sequence>
      ))}
      <Sequence name="Kapanış" from={vurgular.length * VURGU_SURESI}>
        <Panel zemin={kapanisZemin} ilk={vurgular.length === 0}>
          <KapanisSahnesi satirlar={kapanis} yazi={kapanisYazi} />
        </Panel>
      </Sequence>
    </AbsoluteFill>
  );
};
