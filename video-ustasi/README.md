<p align="center"><img src="docs/social-preview.jpg" width="640" alt="Video Ustasi"></p>

# ۋىدىيو ئۇستىسى — Video Ustasi

Çevrimdışı çalışan Uygurca video ve ses stüdyosu: çok şeritli kurgu, müzik dalgası videoları, vokal ayırma, ses değiştirici,
tasarım stüdyosu (isim, ikon, logo), Uygurca yazı tipi kütüphanesi, belge tarayıcı ve PDF araçları. Hesap yok, sınır yok, internet gerekmez.

## Klasörler

| Yol | Ne işe yarar |
|---|---|
| `web/` | Uygulamanın kendisi (`index.html`, kütüphaneler, yazı tipleri). **Uygulamayı değiştirmek için burayı düzenle.** |
| `icons/` | Uygulama ikonu (`ic_launcher_art.png` 432 px uyarlanabilir, `ic_launcher.png` 192 px) |
| `base/app-base.apk` | Hazır Android kabuğu (WebView, dosya seçici, kaydetme/paylaşma köprüleri) |
| `tools/repack.py` | Kabuğu `web/` ve `icons/` ile yeniden paketler |
| `.github/workflows/build-apk.yml` | APK'yı derleyip imzalar |
| `.github/workflows/create-signing-key.yml` | Kalıcı imza anahtarını bir kez oluşturur |

## APK'yı GitHub'da derleme

1. GitHub'da yeni bir depo aç (**Private** önerilir) ve bu dosyaları yükle.
   `.github` klasörü gizli olduğundan telefonda: **Add file → Create new file**, ad kısmına `.github/workflows/build-apk.yml` yaz ve içeriği yapıştır; aynısını `create-signing-key.yml` için yap.
2. **Actions → Create signing key (run once) → Run workflow**. Bir parola ve takma ad yaz. İş bitince sayfanın altındaki **signing-key-KEEP-SAFE** dosyasını indir.
3. **Settings → Secrets and variables → Actions → New repository secret** ile şunları ekle:
   `KEYSTORE_BASE64` (indirdiğin `KEYSTORE_BASE64.txt` içindeki uzun metin), `KEYSTORE_PASSWORD` (yazdığın parola), `KEY_ALIAS` (takma ad).
   Anahtar dosyasını (`release.jks`) güvenli bir yere yedekle; kaybedersen uygulamayı eski sürümün üstüne güncelleyemezsin.
4. **Actions → Build APK → Run workflow**. Bitince **video-ustasi-apk** adlı dosyayı indir; içinde `video-ustasi.apk` var.
   `v1.0.0` gibi bir etiket (tag) oluşturursan APK ayrıca **Releases** sayfasına da konur.

Her derleme sürüm kodunu kendiliğinden artırır (`100 + çalıştırma numarası`).

> **İlk kurulumda:** telefondaki eski sürüm farklı bir anahtarla imzalandığı için önce eskisini kaldırman gerekir (kayıtlı projeler silinir).
> Anahtar tanımlamadan çalıştırırsan APK geçici bir anahtarla imzalanır: denemek için yeterli, ama güncelleme olarak kurulamaz.

## Bilgisayarda yerel derleme

```bash
python3 tools/repack.py --base base/app-base.apk --web web --icons icons --out build/unsigned.apk --version-code 101
$ANDROID_HOME/build-tools/<sürüm>/zipalign -p -f 4 build/unsigned.apk build/aligned.apk
$ANDROID_HOME/build-tools/<sürüm>/apksigner sign --ks release.jks --out build/video-ustasi.apk build/aligned.apk
```

## Kaynak koddan derleme (Gradle)

Depoya Android Studio projesi (`gradlew`, `app/`) eklersen iş akışı otomatik olarak Gradle ile derler ve `web/` klasörünü `app/src/main/assets/` içine koyar.
Arka plan servisi için `native-background-kit` paketindeki dosyalar bu projeye eklenmelidir.

## Lisanslar

Bkz. [NOTICE.md](NOTICE.md) — özellikle yazı tipleri hakkındaki uyarıyı depoyu herkese açmadan önce oku.
