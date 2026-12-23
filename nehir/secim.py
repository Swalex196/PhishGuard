"""Nehir'in öznitelik seçimi yolu: FİLTRE yöntemi — ANOVA F-testi (SelectKBest).

Neden bu teknik?
  * Her özniteliği hedeften bağımsız olarak, sınıf ortalamaları arasındaki
    farkın sınıf içi varyansa oranıyla (F istatistiği) puanlar.
  * Modelden bağımsızdır ve çok hızlıdır (~0,5 sn / katman); 190 bin satırda
    karşılıklı bilgi (mutual information) tahmini çok daha yavaştır.
  * Sonuç bir "kısa liste" verir; lojistik regresyon ve Naive Bayes gibi
    gereksiz/çoklu doğrusal özniteliklerden zarar gören modeller için uygundur.
Zayıf yanı: tek değişkenli olduğu için etkileşimleri ve öznitelikler arası
tekrar eden bilgiyi göremez (bunu Yusuf'un gömülü yöntemiyle karşılaştırıyoruz).

Seçim Pipeline içinde yer alır; her ÇD katmanında yalnızca eğitim kısmında öğrenilir.

Yazan: Nehir Sevil (23040301072)
"""
from sklearn.feature_selection import SelectKBest, f_classif

TEKNIK_ADI = "Filtre: ANOVA F (SelectKBest)"


def anova_secici(k: int) -> SelectKBest:
    return SelectKBest(score_func=f_classif, k=k)
