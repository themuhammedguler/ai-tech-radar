[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=recursive-self-improvement)

# Recursive Self-Improvement

> **Kategori:** `Eğitim & Hizalama` | **Seviye:** `İleri` | **Tarih:** `2026-12-09` | **Kaynak:** 🔥 Günün Trendlerinden Keşfedildi

> 💡 **Tek Cümlede:** Yapay zeka sistemlerinin kendi ürettikleri veriler, kodlar ve değerlendirmeler üzerinden yinelemeli olarak kendi yeteneklerini ve performanslarını optimize etme döngüsüdür.

*Bağlam: HF Paper üzerindeki Armil ve RSI-Exam 1.0 makaleleri ile yapay zekanın yinelemeli öz-iyileştirme süreçleri üzerinden değerlendirilmesi ile bağlantılıdır.*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Yazılım mühendisliğinde kendi kendisinin unit testlerini yazıp, profile edip, performans dar boğazlarını tespit ederek kendi kod tabanını refaktör eden ve her iterasyonda daha yetenekli bir versiyona dönüşen otonom bir CI/CD pipeline'ı hayal edin. Tıpkı kıdemli bir mühendisin yazdığı kodu eleştirip daha iyisini üretmesi gibi, RSI sistemleri de modellerin çıkardığı sonuçları harici bir Automated Harness üzerinden değerlendirerek daha üstün bir ağırlık matrisine veya ajan davranışına evrilmesini sağlar.

---

## ⚙️ Derinlemesine Mühendislik Özeti

Recursive Self-Improvement (RSI), LLM'lerin ve yapay zeka ajanlarının statik bir insan veri setine (Supervised Fine-Tuning) bağımlı kalmadan, kendi çıkarsama yeteneklerini (Inference-Time Scaling) ve veri üretim döngülerini kullanarak eksen değiştirmesini ifade eder. Özellikle HF Paper üzerindeki Armil ve RSI-Exam 1.0 gibi modern yaklaşımlar, modelin ürettiği çözüm uzayını (Solution Space) katı doğrulama araçları (Verifiers, Compilers, Unit Tests) eşliğinde taramasını ve başarılı yolları yeni bir eğitim iterasyonu için akümüle etmesini sağlar.

Eğitim (Training) aşamasında, model base LLM olarak başlar; çıkarım (Inference) zamanında ise binlerce farklı problem için çoklu örneklem (Sampling) ve Thought-Tree stratejileriyle çözümler üretir. Bu çözümler deterministic bir doğrulayıcıdan geçerek filtrelenir ve Reward Modeling veya DPO (Direct Preference Optimization) için yüksek kaliteli bir öz-üretimli (Self-Generated) veri havuzu oluşturur.

Bellek ve gecikme (Latency) dinamikleri açısından RSI, çıkarım maliyetini dramatik biçimde artırır ancak elde edilen modelin sıfır-shot (Zero-shot) performansını taşınabilir hale getirir. KV-Cache optimizasyonları ve verimli parallel roll-out harness mekanizmaları, bu döngünün compute-bound doğasını yönetmek için kritik önem taşır. Model, her iterasyonda kendi ürettiği zayıflıkların üzerine gider ve Alignment (Hizalama) ilkelerini koruyarak catastrophic forgetting riskini minimize eder.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

İnsan tarafından etiketlenmiş veri havuzlarının (Human Annotation Limits) tükenmek üzere olduğu günümüzde, yapay zekanın kendi sınırlarını aşmasının tek sürdürülebilir yolu RSI'dır. Karmaşık mantık yürütme, kodlama ve matematiksel problem çözme (Reasoning) görevlerinde insan verisinin ötesine geçerek SOTA (State-of-the-Art) performans elde edilmesini sağlar.

---

## 🧩 Temel Yapı Taşları (Core Components)

### 🔹 Generator Engine
- **Rolü:** Modelin özgün hipotezler, kodlar veya mantıksal adımlar üretmesini sağlar.
- **Detay:** Yüksek temperature değerleriyle çoklu çıkarım (Roll-out) yaparak geniş bir çözüm uzayı yaratır ve potansiyel çözüm yollarını toplar.

### 🔹 Verification Harness
- **Rolü:** Üretilen çıktıların doğruluğunu katı kurallarla test eder.
- **Detay:** Derleyici (Compiler), unit test suite veya matematiksel solver kullanarak modelin çıktılarını binary (doğru/yanlış) veya sürekli skorlarla değerlendirir.

### 🔹 Preference & Filtering Engine
- **Rolü:** Başarılı ve başarısız çıktıları ayrımlayarak eğitim verisi hazırlar.
- **Detay:** RLHF, DPO veya KTO algoritmaları için yüksek kaliteli tercih çiftleri (Chosen/Rejected pairs) oluşturarak veri kalitesini maksimize eder.

### 🔹 Iterative Weight Updater
- **Rolü:** Filtrelenmiş verilerle model ağırlıklarını günceller.
- **Detay:** Catastrophic forgetting'i önlemek için regularization teknikleri uygulayarak modelin yeni yetenekleri kazanmasını ve mevcut güvenliğini korumasını sağlar.

---

## 🔄 Adım Adım Çalışma Akışı

1. Temel LLM (Base Model), hedef domaindeki bir problem seti için birden fazla aday çözüm üretir.
2. Verification Harness, üretilen her adayı otomatik testlerden, derleyicilerden veya mantık denetleyicilerinden geçirir.
3. Başarılı olanlar 'Chosen', başarısız veya hata verenler ise 'Rejected' olarak etiketlenerek bir veri havuzunda toplanır.
4. Toplanan bu öz-üretimli veri seti üzerinden DPO veya PPO (RL) güncellemeleri hesaplanır.
5. Modelin ağırlıkları güncellenerek yeni bir checkpoint (RSI Iteration N+1) oluşturulur.
6. Yeni checkpoint ile süreç daha zorlu bir problem seti üzerinde baştan başlatılır.

---

## 📐 Mekanik & Matematiksel Sezgi

RSI mekanizması, istatistiksel olarak 'Bootstrapping' ve 'Expectation-Maximization' mantığıyla çalışır. Model, kendi olasılık dağılımından ($P_θ$) örneklem çekerek bir latent uzay keşfi yapar. Verification Harness bu uzayı keser (Masking/Filtering), geriye kalan yüksek olasılıklı ve doğru yollar modelin loss fonksiyonunu yeniden şekillendirir. Matematiksel sezgi şudur: Model, kendi hatalarından türettiği gradyan sinyali ile kendi ağırlık uzayını daraltır ve doğru akıl yürütme yollarının olasılığını (Probability Mass) üstel olarak artırır.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  A["Base LLM"] --> B["Generator Engine"] 
  B --> C["Solution Space (Roll-outs)"]
  C --> D["Verification Harness"]
  D -- "Hatalı" --> E["Rejected Buffer"]
  D -- "Doğru" --> F["Chosen Buffer"]
  F --> G["Preference Optimization"]
  E --> G
  G --> H["Model Weight Update"]
  H --> I["New Checkpoint (RSI Iteration)"]
  I --> B
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Supervised Fine-Tuning (SFT)** | SFT tamamen insan yapımı statik verilere dayanır; RSI ise modelin kendi ürettiği ve doğruladığı dinamik verileri kullanır. | Eğer etiketli veri varsa SFT ile başlanır, sınırları aşmak ve reasoning geliştirmek için RSI devreye sokulur. |
| **In-Context Learning / Prompt Engineering** | Prompt mühendisliği model ağırlıklarını değiştirmez, sadece çıkarım anında bağlam sunar. RSI ise ağırlıkları kalıcı olarak optimize eder. | Hızlı prototipleme ve dinamik olmayan görevler için Prompt; kalıcı yetenek kazanımı ve maliyet optimizasyonu için RSI. |
| **Standard RLHF** | Standart RLHF genellikle genel insan tercihine odaklanır; RSI-Exam gibi RSI türevleri ise domain-specific doğrulanabilir görevlerde öz-iyileştirmeye odaklanır. | Genel sohbet botu hizalaması için RLHF; kodlama, matematik ve otonom ajan yetenekleri için RSI tercih edilmelidir. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
import asyncio
from typing import List, Dict, Tuple

class RSIIterationEngine:
    def __init__(self, model_client, verifier_func):
        self.model_client = model_client
        self.verifier_func = verifier_func
        self.iteration_count = 0

    async def generate_candidates(self, prompt: str, k: int = 4) -> List[str]:
        # Modelden aynı prompt için çoklu roll-out (çözüm adayı) üretir
        tasks = [self.model_client.complete(prompt, temperature=0.8) for _ in range(k)]
        return await asyncio.gather(*tasks)

    async def evaluate_and_filter(self, candidates: List[str]) -> Tuple[List[str], List[str]]:
        chosen, rejected = [], []
        for candidate in candidates:
            is_valid = await self.verifier_func(candidate)
            if is_valid:
                chosen.append(candidate)
            else:
                rejected.append(candidate)
        return chosen, rejected

    async def step(self, prompt_dataset: List[str]) -> Dict[str, int]:
        self.iteration_count += 1
        total_chosen, total_rejected = 0, 0

        for prompt in prompt_dataset:
            candidates = await self.generate_candidates(prompt)
            chosen, rejected = await self.evaluate_and_filter(candidates)
            
            total_chosen += len(chosen)
            total_rejected += len(rejected)
            
            # Gerçek sistemde burada Chosen/Rejected çiftleri ile DPO/RL adımı tetiklenir
            if chosen and rejected:
                pass 

        return {
            "iteration": self.iteration_count,
            "chosen_collected": total_chosen,
            "rejected_collected": total_rejected
        }
```

Bu Python sınıfı (`RSIIterationEngine`), Recursive Self-Improvement döngüsünün çekirdek mantığını simüle eder. `generate_candidates` metodu, çıkarım anında yüksek temperature kullanarak modelin aynı problem için birden fazla alternatif çözüm üretmesini sağlar. `evaluate_and_filter` aşaması ise bu çözümleri dışsal bir doğrulayıcıdan (Verification Harness) geçirerek `chosen` ve `rejected` küvelerine ayırır; bu kümeler daha sonra ağırlık optimizasyonu için temel girdi teşkil eder.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Otonom Yazılım Mühendisliği Ajanları (Kendi yazdığı kodun unit testlerini koşturup hatayı düzelten sistemler)
- Matematiksel Teorem Kanıtlama (Lean/Isabelle gibi formal dillerde otomatik teorem üretimi)
- Domain-Specific LLM Akıllı Asistan Eğitimi (Tıp veya hukuki doküman analizinde kendi çıktısını doğrulayan modeller)
- Inference-Time Compute Ölçeklendirmesi ve Reward Model Optimizasyonu

### ⚠️ Ne Zaman Seçilmemeli?
- Doğrulanabilir katı kuralların veya unit testlerin yazılamadığı muğlak sanatsal yaratım görevleri
- Sınırlı hardware ve sıfır GPU bütçesine sahip başlangıç aşamasındaki projeler
- Modelin temelde hiç sahip olmadığı temel yetenekleri (domain knowledge) sıfırdan yaratmaya çalışmak

---

## 🚨 Üretim Ortamı Tuzakları & Çözümleri

- **Tuzak:** Model Collapse (Model Çöküşü) ve Çeşitlilik Kaybı  
  **Çözüm:** Üretim döngüsünde temperature değerlerini dinamik tutun ve her iterasyonda diversity penalize edici penalty matrisleri uygulayın.

- **Tuzak:** Verification Harness Üzerinde Overfitting (Goodhart Yasası)  
  **Çözüm:** Doğrulama test setlerini her iterasyonda dinamik olarak güncelleyin ve test setini sürekli genişletin (Data Augmentation).

- **Tuzak:** Reward Hacking (Ödül Sömürüsü)  
  **Çözüm:** Doğrulayıcı mekanizmalarını çok katmanlı hale getirin; sadece sözdizimsel değil, anlamsal ve mantıksal doğrulama katmanları ekleyin.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** RSI döngüsünde 'Verification Harness' bileşeninin birincil mühendislik fonksiyonu nedir?

<details>
<summary>💡 Cevabı Gör</summary>

Modelin ürettiği çok sayıda aday çözümü katı kural tabanlı testler, derleyiciler veya formal solverlar ile test ederek doğru olanları ('Chosen') hatalı olanlardan ('Rejected') ayırmaktır.

</details>

**Soru 2:** Neden RSI sürecinde tek bir aday çözüm yerine birden fazla roll-out (solution candidate) üretmek zorunludur?

<details>
<summary>💡 Cevabı Gör</summary>

Çünkü modelin kendi hatalarından öğrenebilmesi ve kontrast oluşturabilmesi için hem başarılı hem de başarısız örneklerin (Chosen/Rejected pairs) kontrastlı bir veri setine dönüştürülmesi gerekir.

</details>

**Soru 3:** RSI uygulanan bir sistemde 'Model Collapse' riskini önlemek için hangi strateji izlenmelidir?

<details>
<summary>💡 Cevabı Gör</summary>

Çıkarım aşamasında yüksek çeşitlilik (high temperature / diverse sampling) sağlanmalı ve doğrulama setleri her iterasyonda taze problemlerle güncellenmelidir.

</details>

**Soru 4:** RSI ile geleneksel Supervised Fine-Tuning (SFT) arasındaki en temel mimari fark nedir?

<details>
<summary>💡 Cevabı Gör</summary>

SFT statik insan etiketli verilere dayanırken, RSI modelin kendi ürettiği ve otonom olarak doğruladığı dinamik veriler üzerinden yinelemeli olarak gelişir.

</details>

---

## 📚 Derinleşmek İçin Temel Kaynaklar

- **RSI-Exam 1.0: Evaluating and Improving Recursive Self-Improvement in LLMs** `Makale` — Modellerin yinelemeli öz-iyileştirme süreçlerini ve değerlendirme metriklerini derinlemesine ele alan temel referans makaledir.
- **Self-Rewarding Language Models** `Makale` — Modelin kendi ürettiği çıktıları kendi değerlendirerek eğitim döngüsüne katmasını sağlayan çığır açıcı yaklaşımı açıklar.
- **Hugging Face Open-R1 / Reasoning Repositories** `Açık Kaynak Repo` — Açık kaynak dünyasında test tabanlı ve doğrulanabilir akıl yürütme döngülerinin pratik implementasyonlarını gösterir.

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **Inference-Time Scaling** *(Öğrenme Kuyruğuna Eklendi)*
- **Direct Preference Optimization (DPO)** *(Öğrenme Kuyruğuna Eklendi)*
- **AI Feedback (RLAIF)** *(Öğrenme Kuyruğuna Eklendi)*
- **Process Reward Models (PRM)** *(Öğrenme Kuyruğuna Eklendi)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
