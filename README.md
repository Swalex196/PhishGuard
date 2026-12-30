# PhishGuard — URL'ye bakarak oltalama sitesi tespit edilebilir mi?

**FET445 Veri Madenciliği · Final Projesi · Rota: Sınıflandırma**

| Ekip üyesi | Öğrenci no | Öznitelik seçim yolu | Modeller (kukla → temel → topluluk) | Notebook'lar |
|---|---|---|---|---|
| Nehir Sevil | 23040301072 | Filtre: ANOVA F (`SelectKBest`) | Kukla · Lojistik regresyon, Naive Bayes · Rastgele orman, HGB | N1 veri sözlüğü + EDA, N2 modelleme, N3 sızıntı ablasyonu |
| Yusuf Akıllı | 23040301062 | Gömülü: Extra Trees önemi (`SelectFromModel`) | Kukla · Karar ağacı, k-NN · Extra Trees, AdaBoost | Y1 modelleme, Y2 ekip karşılaştırması + hata analizi |

- **Rapor:** [`reports/YusufAkilli_23040301062_PhishGuard_FET445_ProjectReport.pdf`](reports/YusufAkilli_23040301062_PhishGuard_FET445_ProjectReport.pdf) · Nehir'in teslim adıyla aynı rapor: [`NehirSevil_…_ProjectReport.pdf`](reports/NehirSevil_23040301072_PhishGuard_FET445_ProjectReport.pdf)
- **Proje önerisi:** [`reports/YusufAkilli_23040301062_PhishGuard_FET445_ProjectOutline.pdf`](reports/YusufAkilli_23040301062_PhishGuard_FET445_ProjectOutline.pdf)
- **Sunum videosu:** YouTube bağlantısı: <!--VIDEO-->https://youtu.be/_hbGgv4J0bU<!--/VIDEO--> · `reports/<Ad>_<No>_PhishGuard_FET445_Presentation.mp4`

## Araştırma sorusu

Bir bağlantı açılmadan önce, **yalnızca URL metninden** çıkarılan özniteliklerle oltalama siteleri ne kadar güvenilir biçimde tespit edilebilir; **sayfa içeriği (HTML)** öznitelikleri eklendiğinde başarı ne kadar artar?

- **Hedef:** `phishing` = 1 (oltalama, pozitif sınıf, %42,7) / 0 (meşru)
- **Yapılandırma A:** yalnızca URL öznitelikleri (16 sayısal + 3 ikili + TLD)
- **Yapılandırma B:** A + sayfa içeriği öznitelikleri (14 sayısal + 14 ikili)
- **Ortak referans öznitelik kümesi:** ön işleme sonrası 68 sütun (B); her üye kendi tekniğiyle bir alt küme seçer

## Veri seti

**PhiUSIIL Phishing URL Dataset** [1], [2]: 235.795 URL, 54 öznitelik, CC BY 4.0.
Kaynak: <https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset>

Ham veri depoda tutulmaz; aşağıdaki komut UCI'den indirir (`data/raw/` altına, ~15 MB zip):

```bash
python -m nehir.veri_indir
```

## Kurulum ve sonuçların yeniden üretilmesi

Python 3.12 ile test edilmiştir.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python tum_notebooklari_calistir.py   # veriyi indirir + 5 notebook'u sırayla çalıştırır (20 çekirdekte ~45 dk)
```

Notebook'lar tek tek de çalıştırılabilir; **sıra önemlidir** (bölme N1'de, sonuç dosyaları N2/N3/Y1'de üretilir, Y2 hepsini okur):

| Sıra | Notebook | İçerik |
|---|---|---|
| 1 | `nehir/NehirSevil_23040301072_PhishGuard_FET445_1.ipynb` | Veri tanıtımı, **veri sözlüğü**, veri kalitesi, ortak hazırlık prosedürü, **gruplu bölme**, EDA (yalnız eğitim) |
| 2 | `nehir/NehirSevil_23040301072_PhishGuard_FET445_2.ipynb` | ANOVA-F seçimi + k seçimi; kukla, LR, NB, RF, HGB × {Tümü, ANOVA-F}; son model, **tek test**, karşılaştırma tablosu |
| 3 | `nehir/NehirSevil_23040301072_PhishGuard_FET445_3.ipynb` | Sızıntı ablasyonu (şüpheli 3 sütun dahil/hariç) |
| 4 | `yusuf/YusufAkilli_23040301062_PhishGuard_FET445_1.ipynb` | Ağaç önemi seçimi + k seçimi; kukla, karar ağacı, k-NN, ET, AdaBoost × {Tümü, ağaç önemi}; son model, **tek test**, karşılaştırma tablosu |
| 5 | `yusuf/YusufAkilli_23040301062_PhishGuard_FET445_2.ipynb` | **Zorunlu ekip tablosu**, genel en iyi, A vs B, kısayol sağlamlığı, hata analizi, permütasyon önemi, eşik, sınırlılıklar, katkı beyanı |

Tüm rastgelelik `SEED = 42` ile sabitlenmiştir; yollar proje köküne görelidir.

## Demo: URL yaz, tahmini gör

Yazılan adresi **açmadan**, yalnız metnine bakarak oltalama skoru veren yerel uygulama. Eğitilmiş model depodadır; veri indirmek gerekmez.

```bash
python -m demo.uygulama    # sonra tarayıcıda http://127.0.0.1:8445
```

Model, A yapılandırmasındaki AdaBoost'un aynı hiperparametrelerle, öznitelikleri URL metninden hesaplanarak eğitilmiş halidir (ÇD PR-AUC 0,9984 ± 0,0002). Yeniden eğitmek için önce veri ve bölme üretilmiş olmalıdır: `python -m demo.egit`. Demo bir koruma aracı değildir, URL biçimi kısayolunu göstermek içindir: `https://www.wikipedia.org` 0,29 ile "meşru", `https://tr.wikipedia.org/wiki/Oltalama` 0,68 ile "oltalama" çıkar.

## Depo yapısı

```
phishguard/
├── nehir/                     # Nehir Sevil'in kodu
│   ├── veri_indir.py          # UCI'den indirme
│   ├── veri.py                # temizleme, öznitelik grupları, gruplu bölme
│   ├── onisleme.py            # ORTAK ön işleme (log1p, ölçekleme, TLD one-hot) + pipeline
│   ├── secim.py               # Nehir'in seçim tekniği: ANOVA F filtresi
│   └── NehirSevil_..._FET445_{1,2,3}.ipynb
├── yusuf/                     # Yusuf Akıllı'nın kodu
│   ├── degerlendirme.py       # ORTAK protokol: modeller, GridSearchCV, aynı katmanlarla ÇD, tablolar, nihai test
│   ├── secim.py               # Yusuf'un seçim tekniği: Extra Trees önemi (gömülü)
│   ├── gorsel.py              # grafik yardımcıları
│   └── YusufAkilli_..._FET445_{1,2}.ipynb
├── demo/                      # yerel demo: öznitelik çıkarma, eğitim, sunucu, sayfa, model
├── data/                      # raw/ (indirilir) ve processed/bolme.csv (üretilir) — depoda yok
├── results/                   # veri sözlüğü, ÇD (cv/*.json) ve test sonuçları, üye ve ekip tabloları
├── reports/                   # proje önerisi, rapor, video; figures/ altında tüm şekiller
├── requirements.txt
├── teslim_hazirla.ps1         # raporu PDF'e çevirir, ALMS ZIP'lerini hazırlar (Windows)
└── tum_notebooklari_calistir.py
```

## Değerlendirme protokolü (sızıntısız)

1. **Test kümesi önce ayrılır** (%20) ve her üyenin son modeli için **bir kez** kullanılır (N2, Y1; Y2'de yalnızca genel en iyinin A sürümü). Hedefle ilgili tüm EDA eğitim kümesinde yapılır.
2. Bölme **alan adına (Domain) göre gruplu ve tabakalıdır** (`StratifiedGroupKFold`): aynı alan adı hem eğitimde hem testte bulunmaz.
3. Eğitim kümesinde **5 katmanlı gruplu tabakalı ÇD**; tüm modeller aynı katmanları kullanır (`data/processed/bolme.csv`).
4. Ölçekleme, log dönüşümü, TLD kodlama **ve öznitelik seçimi** bir **Pipeline içinde, her katmanda yalnızca eğitim kısmında** öğrenilir.
5. Hiperparametreler `GridSearchCV` ile ÇD PR-AUC'ye göre seçilir; karar eşiği katman-dışı (OOF) tahminlerden seçilir.
6. Ortak ölçütler: **PR-AUC** (birincil), ROC-AUC, F1, duyarlılık; katmanlar boyunca **ortalama ± ss**. Son model kuralı: en yüksek ÇD PR-AUC, bir ss içindekilerden en az öznitelikli.
7. Hedefi sızdıran 3 sütun (`URLSimilarityIndex`, `TLDLegitimateProb`, `URLCharProb`) ve kimlik/metin sütunları çıkarılmıştır.

## Temel bulgular

Tüm sayılar `tum_notebooklari_calistir.py` çıktısıdır (5 katmanlı gruplu ÇD, ortalama ± ss; test = %20, bir kez). Ayrıntılı tablolar: `results/tablo_nehir.md`, `results/tablo_yusuf.md`, `results/ekip_tablosu.md`.

**Ekip özeti (yapılandırma B = URL + sayfa içeriği):**

| Üye | Seçim yolu | Model | ÇD PR-AUC | ÇD F1 | Test PR-AUC | Test F1 |
|---|---|---|---|---|---|---|
| Nehir | — | Kukla (çoğunluk) | 0,42707 | 0,00000 | — | — |
| Nehir | ANOVA-F (30) | Naive Bayes | 0,99834 ± 0,00042 | 0,99393 | — | — |
| Nehir | ANOVA-F (30) | Lojistik regresyon | 1,00000 ± 0,00000 | 0,99977 | — | — |
| Nehir | ANOVA-F (30) | Rastgele orman | 1,00000 ± 0,00000 | 0,99949 | — | — |
| Nehir | **ANOVA-F (30)** | **HGB (son model)** | 1,00000 ± 0,00000 | 0,99965 | **1,00000** | **0,99983** |
| Yusuf | Ağaç önemi (40) | Karar ağacı | 0,99917 ± 0,00046 | 0,99731 | — | — |
| Yusuf | Ağaç önemi (40) | k-NN | 0,99995 ± 0,00003 | 0,99857 | — | — |
| Yusuf | Ağaç önemi (40) | Extra Trees | 1,00000 ± 0,00000 | 0,99975 | — | — |
| Yusuf | **Ağaç önemi (40)** | **AdaBoost (son model, genel en iyi)** | 1,00000 ± 0,00000 | 0,99992 | **1,00000** | **0,99985** |

- Öznitelik seçimi birincil ölçütte kayıpsızdır: ANOVA-F 68 → 30, ağaç önemi 68 → 40 öznitelik; iki tekniğin seçimleri büyük ölçüde örtüşür (Jaccard 0,75). Naive Bayes seçimden kazanç sağlar (+0,0019).
- Aşırı öğrenme yok: eğitim–ÇD PR-AUC farkı tüm modellerde < 10⁻³ (en büyük: karar ağacı, +0,0007).

**Araştırma sorusu — yalnız URL (A) mı, URL + sayfa (B) mı?** Tüm veride fark küçüktür (A test PR-AUC 0,99849, B 1,00000). **Asıl bulgu URL biçimi kısayoludur:** veri setindeki meşru URL'lerin **tamamı** `https://www.alanadi.uzantı` biçimindedir. Yalnızca bu biçimdeki URL'lerde (zor alt küme, oltalama oranı ~%0,5 → rastgele PR-AUC ≈ 0,005) eğitilip değerlendirildiğinde (Y2 §4):

| Son model | A (yalnız URL) | B (URL + sayfa) |
|---|---|---|
| Nehir — HGB | 0,2618 ± 0,0804 | 0,9497 ± 0,0437 |
| Yusuf — AdaBoost | 0,3338 ± 0,0620 | **0,9965 ± 0,0066** |

**Sonuç:** Yalnızca URL'ye bakan modellerin ~0,999'luk başarısının büyük kısmı veri toplama artefaktıdır; sayfa içeriği, biçim farkı kaldırıldığında da ayırt edici kalır. Ancak oltalama sayfalarının önemli bir kısmı neredeyse boştur; bu sinyal de kısmen veri toplama biçiminden gelebilir (rapor §10).

Ek bulgular: (i) 3 sızıntılı sütun dahil edilseydi A'da hata ~17 kat azalmış görünecekti (N3). (ii) Önceden belirlenen "kesinlik ≥ 0,95" eşik kuralı çok düşük eşik seçer ve gereksiz yanlış alarm üretir; 0,5 eşiği daha dengelidir (Y2 §8). (iii) k-NN katman başına ~23 sn ile en yavaş tahmin yapan modeldir.

## Kaynakça

[1] A. Prasad and S. Chandra, "PhiUSIIL Phishing URL (Website)," UCI Machine Learning Repository, 2024. [Online]. Available: https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset

[2] A. Prasad and S. Chandra, "PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning," *Computers & Security*, vol. 136, Art. no. 103545, 2024, doi: 10.1016/j.cose.2023.103545.

[3] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.

Veri seti CC BY 4.0 lisansıyla kullanılmıştır.
