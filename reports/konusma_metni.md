# PhishGuard: konuşma metni

14 slayt, 981 kelime; dakikada 120 kelimeyle yaklaşık 8,2 dakika. Nehir: 461 kelime, Yusuf: 520 kelime. Demoda yazma payıyla yaklaşık 9 dakika sürer; **video sınırı 10 dakikadır**.

## 1. Yalnızca URL’ye bakarak oltalama sitesi tespit edilebilir mi?

**Nehir** (yaklaşık 20 sn)

Merhaba, biz Nehir Sevil ve Yusuf Akıllı. Projemizin adı PhishGuard. Size bir bağlantının oltalama, yani phishing olup olmadığını yalnızca adresine bakarak anlayıp anlayamayacağımızı anlatacağız. Ekrandaki adres biçimini aklınızda tutun: sunumun sonunda bütün hikâyenin bu biçimde saklı olduğunu göreceksiniz.

## 2. Sayfayı açmadan uyarmak yeterli mi?

**Nehir** (yaklaşık 40 sn)

Oltalama siteleri, e-posta ve SMS ile gelen bağlantılar üzerinden şifre ve kart bilgisi çalmaya çalışır. Bir koruma aracı bizi iki anda uyarabilir. Birincisi, sayfa hiç açılmadan, sadece adrese bakarak. Buna A yapılandırması dedik. İkincisi, sayfa indirildikten sonra içeriğini de inceleyerek. Buna B dedik. A daha hızlı ve güvenli, B daha çok bilgi kullanıyor. Sorumuz şu: yalnız URL ne kadar güvenilir ve sayfa içeriği eklenince başarı ne kadar artıyor? Başlamadan önce A için bir hedef de koyduk: PR-AUC en az 0,95 olmalı.

## 3. Veri: PhiUSIIL, 235.795 URL

**Nehir** (yaklaşık 30 sn)

Verimiz UCI’daki PhiUSIIL veri seti. Yaklaşık 236 bin URL var; yüzde 57’si meşru, yüzde 43’ü oltalama. Her satır bir siteyi, 56 sütun da adresin ve sayfanın özelliklerini anlatıyor. Eksik değer yok. 425 tekrarlanan URL’yi attık. 5.526 alan adı ise birden fazla satırda geçiyor. Aynı site hem eğitimde hem testte olsaydı model onu ezberleyebilirdi. Bu yüzden veriyi alan adına göre gruplayarak böldük.

## 4. Ortak protokol, iki ayrı modelleme yolu

**Nehir** (yaklaşık 30 sn)

Temizleme, ön işleme, bölme ve değerlendirme kurallarını birlikte belirledik. Verinin yüzde 20’sini test için ayırdık ve model seçerken hiç kullanmadık. Kalanında beş katmanlı çapraz doğrulama yaptık. Sonra yollarımız ayrıldı. Ben ANOVA F-testiyle öznitelik seçtim; lojistik regresyon, Naive Bayes, rastgele orman ve gradyan artırmayı denedim. Yusuf ağaç önemiyle seçti; karar ağacı, k-NN, Extra Trees ve AdaBoost kullandı. Aynı katmanları kullandığımız için sonuçlarımız doğrudan karşılaştırılabilir.

## 5. Birinci tuzak: cevabı içinde taşıyan sütunlar

**Nehir** (yaklaşık 35 sn)

Veriyi incelerken iki tuzakla karşılaştık. Birincisi sızıntı. URLSimilarityIndex adlı sütun, meşru sitelerin hepsinde tam 100. Yani “100’den küçükse oltalama” demek, hiçbir model eğitmeden neredeyse bütün oltalamaları yakalıyor. Ama bu değer, meşru sitelerin listesine bakılarak hesaplanmış. Gerçek hayatta yeni gelen bir adres için elimizde olmaz. Aynı sorun iki sütunda daha var. Üçünü de çıkardık. Etkisini de ölçtük: bu sütunlar kalsaydı hata 17 kat azalmış görünecekti. Bu gerçek bir başarı değil, cevap anahtarına bakmak olurdu.

## 6. İkinci tuzak: meşru URL’lerin hepsi aynı biçimde

**Nehir** (yaklaşık 40 sn)

İkinci tuzak daha sinsi. Eğitim kümesindeki meşru adreslerin tamamı aynı kalıpta: https, www, alan adı ve bitiyor. Alt sayfa yok. Oltalama adreslerinin ise yalnızca yüzde 0,65’i böyle. Oysa gerçek hayatta bir haber sitesinin makalesi de, bankanın giriş sayfası da daha uzun bir adrestir. Yani model, oltalamayı değil verinin toplanma biçimini öğrenebilir. Buna kısayol öğrenme deniyor. Bu biçimdeki 108 bin adresi ayırdık ve adına zor alt küme dedik. Birazdan oraya geri döneceğiz. Şimdi sözü Yusuf’a bırakıyorum.

## 7. 68 sütun yerine 30–40 öznitelik yetiyor

**Yusuf** (yaklaşık 35 sn)

Teşekkürler Nehir. Ön işlemeden sonra elimizde 68 sütun vardı. Hepsine gerek var mı diye baktık. Kuralımız basitti: en iyi sonuca bir standart sapma kadar yakın kalan en küçük öznitelik sayısını seç. Nehir’in ANOVA testi 30, benim ağaç önemi yöntemim 40 öznitelik seçti. İlginç olan şu: birbirinden farklı iki yöntem, büyük ölçüde aynı öznitelikleri buldu. Nehir’in 30 özniteliğinin hepsi benim listemde de var. Seçimler katmandan katmana da neredeyse hiç değişmedi.

## 8. Sekiz model ailesi: en iyi F1 AdaBoost’ta

**Yusuf** (yaklaşık 40 sn)

Burada sekiz modelin çapraz doğrulamadaki F1 hatasını görüyorsunuz; kısa çubuk iyi demek. Naive Bayes en zayıfı, çünkü özniteliklerin birbirinden bağımsız olduğunu varsayıyor, oysa bizimkiler birbiriyle ilişkili. Topluluk modelleri ve lojistik regresyon en iyi grupta. Ama en zayıf model bile F1’de yüzde 1’den az hata yapıyor. Son modeli F1’e göre değil, baştan koyduğumuz PR-AUC kuralına göre seçtik: Nehir’in yolunda gradyan artırma, benim yolumda AdaBoost. Eğitim ve doğrulama skorları da çok yakın, yani belirgin bir ezberleme yok.

## 9. Test sonucu: ikisi de neredeyse kusursuz görünüyor

**Yusuf** (yaklaşık 30 sn)

Şimdi daha önce hiç kullanmadığımız test kümesi. Sayfa içeriğini de kullanan AdaBoost, 47 bin satırda yalnızca 6 hata yaptı: 5 oltalama kaçırdı, 1 yanlış alarm verdi. Nehir’in modeli 7 hata yaptı, yani pratikte eşitler. Yalnız URL kullanan sürüm ise 0,9985 PR-AUC aldı. Hedefimiz 0,95’ti, rahatça geçtik. Burada dursaydık “yalnızca URL’ye bakmak yeterli” derdik. Ama Nehir’in anlattığı ikinci tuzağı hatırlayın.

## 10. Biçim farkı kalkınca yalnız URL çöküyor

**Yusuf** (yaklaşık 40 sn)

Projenin en önemli deneyi bu. Biçim ipucunu ortadan kaldırdık: yalnızca aynı kalıptaki 108 bin adresle modelleri baştan eğitip değerlendirdik. Yalnız URL kullanan modeller 0,999’dan 0,26 ile 0,33’e düştü ve oltalamaların yaklaşık dörtte üçünü kaçırdı. Sayfa içeriğini kullananlar ise 0,95 ile 0,997 arasında kaldı. Yani tüm veride binde bir gibi görünen A–B farkı, burada yaklaşık 0,7’ye çıkıyor. Yalnız URL’nin yüksek skorunun büyük kısmı, biçim kısayolundan geliyormuş. URL’de biraz gerçek sinyal var, rastgeleden iyi; ama tek başına yetmiyor.

## 11. Hatalar da aynı kısayolu gösteriyor

**Yusuf** (yaklaşık 40 sn)

Hatalara bakınca aynı şeyi görüyoruz. Testte, meşru siteler gibi görünen 124 oltalama adresi vardı. Yalnız URL modeli bunların 94’ünü kaçırdı. Sayfa içeriğini gören model ise yalnızca 3’ünü. İncelediğimiz örneklerde bu sayfalar neredeyse boştu: 2 ile 11 satır arası ve dışarıya hiç bağlantı yok. Modelin en çok baktığı öznitelik de IsHTTPS, yani biçimin bir parçası. Dürüst olmak gerekirse B modeli de fırsat bulduğunda bu kısayolu kullanıyor. O yüzden asıl kanıtımız bir önceki slayttaki deney. Şimdi bunu canlı gösterelim.

## 12. Demo: aynı site, iki farklı yanıt

**Yusuf** (yaklaşık 40 sn) Uygulamada yazma süresiyle birlikte 75–90 sn ayırın.

Bu, bilgisayarımızda çalışan küçük bir uygulama. Adresi açmıyor, yalnızca metnine bakıyor. Önce Wikipedia’nın ana sayfasını yazıyorum: 0,29 skorla meşru diyor. Şimdi aynı sitenin bir makalesini yazıyorum: 0,68, yani oltalama. Site aynı, değişen tek şey adresin biçimi. Tersini de deneyelim. Uydurma bir oltalama adresi yazıyorum: 0,86 ile yakalıyor. Aynı alan adını https, www ve alan adı kalıbına sokuyorum: 0,43 ve artık meşru diyor. Yani adresin biçimini düzeltmek, modeli kandırmaya yetiyor. Bunlar tek tek örnekler, ölçüm değil; ölçümü az önceki deneyde gördünüz. Sınırlılıkları Nehir anlatacak.

> **Ekranda yapılacaklar.** Çekimden önce proje klasöründe `.\.venv\Scripts\python.exe -m demo.uygulama` komutunu çalıştırıp `http://127.0.0.1:8445` adresini açın. Dört adresi slayttaki sırayla deneyin; uygulamadaki hazır örnek düğmelerini de kullanabilirsiniz. Uygulama açılmazsa slayttaki tablo aynı sonuçları gösterir.

## 13. Bu sonuçlara ne kadar güvenebiliriz?

**Nehir** (yaklaşık 35 sn)

Peki bu sonuçlara ne kadar güvenebiliriz? Birincisi, sayfa içeriğinin başarısına da temkinli yaklaşıyoruz. Oltalama sayfalarının yüzde 46’sı en fazla 10 satır. Bir kısmı, veri toplanırken çoktan kapatılmış siteler olabilir. Öyleyse model kısmen “sayfa yayında mı?” sorusunu öğrenmiştir. Bunu elimizdeki veriyle doğrulayamadık. İkincisi, meşru örneklerin hepsi ana sayfa. Üçüncüsü, zor alt kümede yalnızca 519 oltalama var. Son olarak, gerçek trafikte oltalama oranı çok daha düşük; bu da yanlış alarmların payını artırır.

## 14. Yanıt: bu veriyle yalnız URL’ye güvenilmez

**Yusuf** (yaklaşık 40 sn)

Sorumuza dönelim: yalnızca URL’ye bakarak oltalama tespit edilebilir mi? Bu veriyle “evet” diyemeyiz. İlk bakışta 0,999 olan skor, biçim farkı kalkınca 0,26 ile 0,33’e düşüyor. Yalnız URL’ye bakan bir model en fazla ön eleme için kullanılabilir; asıl karar için sayfa içeriği gerekiyor. Sıradaki adımlar, meşru sitelerin alt sayfalarını toplamak, boş sayfaları ayıklayıp yeniden denemek ve daha yeni adreslerle test etmek. Bu projeden aklımızda kalan şu oldu: çok yüksek bir skor görünce önce modeli değil, veriyi sorgulamak gerekiyor. Dinlediğiniz için teşekkür ederiz.
