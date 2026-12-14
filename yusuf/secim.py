"""Yusuf'un öznitelik seçimi yolu: GÖMÜLÜ yöntem — ağaç önemi (SelectFromModel).

Neden bu teknik?
  * Bir Extra Trees topluluğu eğitilir; her özniteliğin safsızlık azaltmasına
    katkısı (Gini önemi) ölçülür ve en önemli k öznitelik tutulur.
  * Çok değişkenlidir: öznitelikler arası etkileşimleri ve doğrusal olmayan
    ilişkileri hesaba katar; bir öznitelik başka biriyle aynı bilgiyi
    taşıyorsa önem ikisi arasında paylaşılır.
  * Seçimi yapan model ağaç tabanlı olduğundan, Yusuf'un ağaç/topluluk
    modelleriyle uyumludur.
Zayıf yanı: Gini önemi çok değerli sürekli özniteliklere doğru yanlı olabilir
ve filtre yöntemine göre daha yavaştır (~10 sn / katman).

Seçim Pipeline içinde yer alır; her ÇD katmanında yalnızca eğitim kısmında öğrenilir.

Yazan: Yusuf Akıllı (23040301062)
"""
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_selection import SelectFromModel

from nehir.veri import SEED

TEKNIK_ADI = "Gömülü: Extra Trees önemi (SelectFromModel)"


def agac_onem_secici(k: int) -> SelectFromModel:
    tahminci = ExtraTreesClassifier(n_estimators=100, max_depth=12, random_state=SEED, n_jobs=4)
    return SelectFromModel(tahminci, max_features=k, threshold=-np.inf)
