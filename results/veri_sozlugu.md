| Sütun                      | Açıklama                                                               | Tür                 | Birim / kategoriler    |   Eksik % | Rol                            |
|:---------------------------|:-----------------------------------------------------------------------|:--------------------|:-----------------------|----------:|:-------------------------------|
| FILENAME                   | Kaynak HTML dosyasının adı                                             | metin               | metin (ör. 521848.txt) |         0 | dışarıda (kimlik / metin)      |
| URL                        | Web sitesinin tam adresi                                               | metin               | metin                  |         0 | dışarıda (kimlik / metin)      |
| URLLength                  | URL'deki karakter sayısı                                               | sayısal (sayım)     | karakter, 13–6097      |         0 | öznitelik (A: URL)             |
| Domain                     | Alan adı (host)                                                        | metin               | metin                  |         0 | dışarıda (kimlik / metin)      |
| DomainLength               | Alan adındaki karakter sayısı                                          | sayısal (sayım)     | karakter               |         0 | öznitelik (A: URL)             |
| IsDomainIP                 | Alan adı yerine IP adresi kullanılıyor mu                              | ikili               | 0/1                    |         0 | öznitelik (A: URL)             |
| TLD                        | Üst düzey alan adı (com, org, ru, ...)                                 | kategorik (nominal) | 695 kategori           |         0 | öznitelik (A: URL)             |
| URLSimilarityIndex         | URL'nin meşru URL listesine benzerlik indeksi                          | sayısal (sürekli)   | 0–100                  |         0 | dışarıda (hedefi sızdırıyor)   |
| CharContinuationRate       | URL'de aynı türde (harf/rakam/özel) ardışık karakter oranı             | sayısal (sürekli)   | oran, 0–1              |         0 | öznitelik (A: URL)             |
| TLDLegitimateProb          | TLD'nin meşru sitelerde görülme olasılığı (tüm veriden)                | sayısal (sürekli)   | olasılık, 0–1          |         0 | dışarıda (hedefi sızdırıyor)   |
| URLCharProb                | URL karakterlerinin meşru URL'lerdeki ortalama olasılığı (tüm veriden) | sayısal (sürekli)   | olasılık, 0–1          |         0 | dışarıda (hedefi sızdırıyor)   |
| TLDLength                  | TLD'nin karakter sayısı                                                | sayısal (sayım)     | karakter               |         0 | öznitelik (A: URL)             |
| NoOfSubDomain              | Alt alan adı sayısı                                                    | sayısal (sayım)     | sayı                   |         0 | öznitelik (A: URL)             |
| HasObfuscation             | URL'de gizleme (ör. %xx kodlama) var mı                                | ikili               | 0/1                    |         0 | öznitelik (A: URL)             |
| NoOfObfuscatedChar         | Gizlenmiş karakter sayısı                                              | sayısal (sayım)     | sayı                   |         0 | öznitelik (A: URL)             |
| ObfuscationRatio           | Gizlenmiş karakterlerin URL uzunluğuna oranı                           | sayısal (sürekli)   | oran, 0–1              |         0 | öznitelik (A: URL)             |
| NoOfLettersInURL           | URL'deki harf sayısı                                                   | sayısal (sayım)     | sayı                   |         0 | öznitelik (A: URL)             |
| LetterRatioInURL           | Harflerin URL uzunluğuna oranı                                         | sayısal (sürekli)   | oran, 0–1              |         0 | öznitelik (A: URL)             |
| NoOfDegitsInURL            | URL'deki rakam sayısı                                                  | sayısal (sayım)     | sayı                   |         0 | öznitelik (A: URL)             |
| DegitRatioInURL            | Rakamların URL uzunluğuna oranı                                        | sayısal (sürekli)   | oran, 0–1              |         0 | öznitelik (A: URL)             |
| NoOfEqualsInURL            | URL'deki '=' sayısı                                                    | sayısal (sayım)     | sayı                   |         0 | öznitelik (A: URL)             |
| NoOfQMarkInURL             | URL'deki '?' sayısı                                                    | sayısal (sayım)     | sayı                   |         0 | öznitelik (A: URL)             |
| NoOfAmpersandInURL         | URL'deki '&' sayısı                                                    | sayısal (sayım)     | sayı                   |         0 | öznitelik (A: URL)             |
| NoOfOtherSpecialCharsInURL | URL'deki diğer özel karakterlerin ('/', '-', '.' vb.) sayısı           | sayısal (sayım)     | sayı                   |         0 | öznitelik (A: URL)             |
| SpacialCharRatioInURL      | Özel karakterlerin URL uzunluğuna oranı                                | sayısal (sürekli)   | oran, 0–1              |         0 | öznitelik (A: URL)             |
| IsHTTPS                    | URL HTTPS ile mi başlıyor                                              | ikili               | 0/1                    |         0 | öznitelik (A: URL)             |
| LineOfCode                 | Sayfa kaynak kodundaki satır sayısı                                    | sayısal (sayım)     | satır                  |         0 | öznitelik (B: sayfa)           |
| LargestLineLength          | Kaynak koddaki en uzun satırın uzunluğu                                | sayısal (sayım)     | karakter               |         0 | öznitelik (B: sayfa)           |
| HasTitle                   | Sayfada <title> var mı                                                 | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| Title                      | Sayfa başlığı                                                          | metin               | metin                  |         0 | dışarıda (kimlik / metin)      |
| DomainTitleMatchScore      | Alan adı ile sayfa başlığı arasındaki eşleşme skoru                    | sayısal (sürekli)   | 0–100                  |         0 | öznitelik (B: sayfa)           |
| URLTitleMatchScore         | URL ile sayfa başlığı arasındaki eşleşme skoru                         | sayısal (sürekli)   | 0–100                  |         0 | öznitelik (B: sayfa)           |
| HasFavicon                 | Sayfada favicon var mı                                                 | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| Robots                     | robots.txt / robots meta etiketi var mı                                | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| IsResponsive               | Sayfa mobil uyumlu (responsive) mu                                     | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| NoOfURLRedirect            | Sayfada başka URL'ye yönlendirme var mı                                | sayısal (sayım)     | 0/1                    |         0 | öznitelik (B: sayfa)           |
| NoOfSelfRedirect           | Aynı alan adına yönlendirme var mı                                     | sayısal (sayım)     | 0/1                    |         0 | öznitelik (B: sayfa)           |
| HasDescription             | Sayfada description meta etiketi var mı                                | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| NoOfPopup                  | Açılır pencere (popup) sayısı                                          | sayısal (sayım)     | sayı                   |         0 | öznitelik (B: sayfa)           |
| NoOfiFrame                 | iFrame sayısı                                                          | sayısal (sayım)     | sayı                   |         0 | öznitelik (B: sayfa)           |
| HasExternalFormSubmit      | Form başka bir alan adına gönderiliyor mu                              | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| HasSocialNet               | Sosyal ağ bağlantısı var mı                                            | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| HasSubmitButton            | Gönder (submit) düğmesi var mı                                         | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| HasHiddenFields            | Gizli form alanı var mı                                                | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| HasPasswordField           | Şifre alanı var mı                                                     | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| Bank                       | Sayfada bankacılıkla ilgili anahtar kelime var mı                      | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| Pay                        | Sayfada ödemeyle ilgili anahtar kelime var mı                          | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| Crypto                     | Sayfada kripto parayla ilgili anahtar kelime var mı                    | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| HasCopyrightInfo           | Telif hakkı bilgisi var mı                                             | ikili               | 0/1                    |         0 | öznitelik (B: sayfa)           |
| NoOfImage                  | Görsel sayısı                                                          | sayısal (sayım)     | sayı                   |         0 | öznitelik (B: sayfa)           |
| NoOfCSS                    | CSS dosyası sayısı                                                     | sayısal (sayım)     | sayı                   |         0 | öznitelik (B: sayfa)           |
| NoOfJS                     | JavaScript dosyası sayısı                                              | sayısal (sayım)     | sayı                   |         0 | öznitelik (B: sayfa)           |
| NoOfSelfRef                | Aynı siteye işaret eden bağlantı sayısı                                | sayısal (sayım)     | sayı                   |         0 | öznitelik (B: sayfa)           |
| NoOfEmptyRef               | Boş bağlantı (href='#') sayısı                                         | sayısal (sayım)     | sayı                   |         0 | öznitelik (B: sayfa)           |
| NoOfExternalRef            | Dış siteye işaret eden bağlantı sayısı                                 | sayısal (sayım)     | sayı                   |         0 | öznitelik (B: sayfa)           |
| label                      | Hedef (orijinal): 1 = meşru, 0 = oltalama                              | ikili               | 0/1                    |         0 | hedef (→ phishing = 1 − label) |