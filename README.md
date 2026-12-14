# PhishGuard — URL'ye bakarak oltalama sitesi tespit edilebilir mi?

**FET445 Veri Madenciliği · Final Projesi · Rota: Sınıflandırma**

| Ekip üyesi | Öğrenci no | Öznitelik seçim yolu | Modeller (kukla → temel → topluluk) | Notebook'lar |
|---|---|---|---|---|
| Nehir Sevil | 23040301072 | Filtre: ANOVA F (`SelectKBest`) | Kukla · Lojistik regresyon, Naive Bayes · Rastgele orman, HGB | N1 veri sözlüğü + EDA, N2 modelleme, N3 sızıntı ablasyonu |
| Yusuf Akıllı | 23040301062 | Gömülü: Extra Trees önemi (`SelectFromModel`) | Kukla · Karar ağacı, k-NN · Extra Trees, AdaBoost | Y1 modelleme, Y2 ekip karşılaştırması + hata analizi |

- **Rapor:** `reports/<Ad>_<No>_PhishGuard_FET445_ProjectReport.pdf`
- **Proje önerisi:** [`reports/YusufAkilli_23040301062_PhishGuard_FET445_ProjectOutline.pdf`](reports/YusufAkilli_23040301062_PhishGuard_FET445_ProjectOutline.pdf)
- **Sunum videosu:** YouTube bağlantısı: _[eklenecek]_ · `reports/<Ad>_<No>_PhishGuard_FET445_Presentation.mp4`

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
├── data/                      # raw/ (indirilir) ve processed/bolme.csv (üretilir) — depoda yok
├── results/                   # veri sözlüğü, ÇD (cv/*.json) ve test sonuçları, üye ve ekip tabloları
├── reports/                   # proje önerisi, rapor, video; figures/ altında tüm şekiller
├── requirements.txt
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

**ÇD sonuçları (eğitim kümesi, 5 katman, ortalama ± std):**

| Yap. | Model | PR-AUC | F1 | Kesinlik | Duyarlılık |
|---|---|---|---|---|---|
| A | Temel model | 0,4271 ± 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| A | Lojistik regresyon | **0,9991 ± 0,0002** | 0,9972 ± 0,0005 | 0,9998 ± 0,0001 | 0,9946 ± 0,0009 |
| A | Karar ağacı | 0,9982 ± 0,0003 | 0,9917 ± 0,0006 | 0,9957 ± 0,0014 | 0,9878 ± 0,0011 |
| A | k-NN | 0,9980 ± 0,0003 | 0,9936 ± 0,0007 | 0,9969 ± 0,0005 | 0,9904 ± 0,0011 |
| B | Lojistik regresyon | **1,0000 ± 0,0000** | 0,9998 ± 0,0001 | 0,9999 ± 0,0001 | 0,9997 ± 0,0002 |
| B | Karar ağacı | 0,9995 ± 0,0001 | 0,9939 ± 0,0010 | 0,9953 ± 0,0007 | 0,9925 ± 0,0023 |
| B | k-NN | 0,9999 ± 0,0000 | 0,9984 ± 0,0003 | 0,9993 ± 0,0001 | 0,9974 ± 0,0005 |

**Nihai test (seçilen model: lojistik regresyon, eşik 0,5):** A → PR-AUC 0,9990, F1 0,9972 · B → PR-AUC 1,0000, F1 0,9998.

**Asıl bulgu: URL biçimi kısayolu.** Veri setindeki meşru URL'lerin **tamamı** `https://www.alanadi.uzantı` biçimindedir (yolu olmayan ana sayfalar). Modeller yalnızca bu biçimdeki URL'lerde değerlendirildiğinde ve bu alt kümede eğitildiğinde ("kısayolsuz eğitim", Y3 §3.1):

| Yap. | Model | PR-AUC (zor alt küme, kısayolsuz eğitim, ÇD ort. ± std) |
|---|---|---|
| A | Lojistik regresyon | 0,3352 ± 0,0688 |
| A | Karar ağacı | 0,2005 ± 0,0436 |
| A | k-NN | 0,3449 ± 0,0553 |
| B | Lojistik regresyon | **0,9926 ± 0,0089** |
| B | Karar ağacı | 0,9765 ± 0,0078 |
| B | k-NN | 0,9901 ± 0,0105 |

(Bu alt kümede oltalama oranı ~%0,5 olduğundan rastgele PR-AUC ≈ 0,005'tir.)

**Sonuç:** Yalnızca URL'ye bakan modellerin ~0,999'luk başarısının büyük kısmı veri toplama artefaktından kaynaklanır. Sayfa içeriği öznitelikleri biçimden bağımsız, sağlam bir sinyal taşır. Bu veriyle "sayfayı indirmeden uyarı vermek yeterli mi?" sorusunun yanıtı **hayır**dır.

Ek bulgular: (i) 3 sızıntılı sütun dahil edilseydi A'da hata ~9 kat azalmış görünecekti (N3). (ii) k-NN, LR'ye göre ~200 kat daha yavaş tahmin yapar. (iii) LR katsayıları, modelin "URL uzunluğu − alan adı uzunluğu" (yol uzunluğu) ve HTTPS bilgisine dayandığını gösterir.

## Kaynakça

[1] A. Prasad and S. Chandra, "PhiUSIIL Phishing URL (Website)," UCI Machine Learning Repository, 2024. [Online]. Available: https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset

[2] A. Prasad and S. Chandra, "PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning," *Computers & Security*, vol. 136, Art. no. 103545, 2024, doi: 10.1016/j.cose.2023.103545.

[3] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.

Veri seti CC BY 4.0 lisansıyla kullanılmıştır.
