import { existsSync } from "node:fs";
import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setCrf(18);
Config.setColorSpace("bt709");
Config.setOverwriteOutput(true);

// Bulut ortamında hazır gelen tarayıcıyı kullan. Bu yol yoksa (kendi
// bilgisayarın gibi) Remotion ihtiyacı olan tarayıcıyı kendisi indirir.
const bulutTarayicisi = "/opt/pw-browsers/chromium_headless_shell";
if (existsSync(bulutTarayicisi)) {
  Config.setBrowserExecutable(bulutTarayicisi);
  Config.setConcurrency("100%");
}
