[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=world-models)

# World Models

> **Kategori:** `Model Mimarileri` | **Seviye:** `İleri` | **Tarih:** `2026-12-16` | **Kaynak:** 🔥 Günün Trendlerinden Keşfedildi

> 💡 **Tek Cümlede:** Yapay zeka ajanlarının fiziksel veya mantıksal çevrelerinin dinamiklerini simüle ederek gelecekteki durumları tahmin etmesini ve planlama yapmasını sağlayan içsel modelleme mimarisi.

*Bağlam: AuxGeoWAM makalesi ve dünyada ajan güvenliği/izlenebilirliği üzerine yapılan arXiv çalışmaları ile doğrudan bağlantılıdır.*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Bir yazılım mühendisi düşünün; büyük bir mikroservis mimarisini canlıya almadan önce local ortamda veya bir staging cluster'da container'ları ayağa kaldırıp yük testi yapıyor, sistemin nerede patlayacağını simüle ediyor. İşte World Models tam olarak budışı sağlar. Ajan, dış dünyayla doğrudan etkileşime girip her seferinde hata yapmak yerine, zihnindeki içsel simülasyon motorunda (World Model) binlerce senaryoyu test eder, olası state değişimlerini hesaplar ve en güvenli, en verimli hamleyi seçerek üretim ortamına uygular.

---

## ⚙️ Derinlemesine Mühendislik Özeti

World Models (Dünya Modelleri), bir ajanın (Agent) çevre dinamiklerini öğrenmesi ve bu dinamikleri kullanarak gelecekteki gözlemleri veya ödülleri öngörmesi esasına dayanır. AuxGeoWAM makaleleri ve modern ajan güvenliği çalışmalarında bu mimari, LLM tabanlı muhakeme ile fiziksel/mantıksal simülasyonun evlendirildiği bir çatı olarak karşımıza çıkar. Eğitim (Training) aşamasında, model genellikle geçmiş gözlem dizilerini ($o_1, o_2, ..., o_t$) ve aksiyonları ($a_t$) girdi olarak alır; öz denetimli (self-supervised) öğrenme ile gelecekteki gizli durumları ($s_{t+1}$) ve gözlemleri latent uzayda (latent space) tahmin etmek üzere optimize edilir. Bu süreç, yüksek boyutlu çevresel verinin sıkıştırılmış bir özetini çıkaran bir encoder ve dinamikleri evrimleştiren bir geçiş (transition) modelini içerir.

Çalışma zamanında (Inference/Runtime) ise World Model, doğrudan çevreye (veya dış API'lere/Tool'lara) gitmek yerine, ajanın atacağı adımların sonuçlarını simüle eden bir "sandbox" görevi görür. Örneğin, bir LLM agent bir araç çağrısı (Tool Calling) yapmadan veya fiziksel bir robot kolunu hareket ettirmeden önce, World Model üzerinde bu aksiyonun olası sonuçlarını çalıştırır. Eğer model yüksek bir hata veya risk skoru üretirse, ajan planını revize eder. Bu mekanizma, geleneksel deneme-yanılma maliyetini sıfıra indirirken, ajan güvenliğini ve izlenebilirliğini (traceability) maksimize eder.

Bellek ve gecikme (Latency) dinamikleri açısından bakıldığında, World Models mimarisi iki uçlu bir bıçaktır. Inference anında ek bir modelin (simülasyon motorunun) çalıştırılması Throughput değerini düşürebilir ve Time-to-First-Token süresini uzatabilir. Ancak doğru tasarlanmış bir latent-space transition model, ham pikseller veya devasa metin logları üzerinde işlem yapmak yerine düşük boyutlu vektörler üzerinde çalıştığı için KV-Cache maliyetini optimize eder ve uzun vadeli planlamada API maliyetlerini dramatik ölçüde düşürür.

Sistem mimarisinde, World Model bileşeni genellikle Perception (Algılama), Representation (Temsil/Latent Space), Transition (Dinamik Geçiş) ve Policy (Politika/Aksiyon) modülleriyle entegre çalışır. AuxGeoWAM bağlamında, bu modeller coğrafi veya uzamsal ajanların güvenli rota planlaması yapabilmesi için dinamik engelleri ve coğrafi kısıtları anlık olarak simüle eden ağırlık matrisleriyle güçlendirilmiştir.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

Geleneksel LLM tabanlı ajanlar, dış dünya ile etkileşime girerken "reaktif" bir döngü izlerler: Girdiyi al, düşün, araç çağır, hata al, düzelt. Bu reaktif döngü hem yüksek Token maliyetine yol açar hem de üretim ortamında (production) kritik sistemlerin çökmesine veya yanlış tool çağrılarının yapılmasına neden olur. World Models, ajanlara "hareket etmeden önce düşünme" (Deliberative Planning) yeteneği kazandırarak bu darboğazı çözer. Üretim ortamında ajan güvenliğini, izlenebilirliğini ve deterministik karar alma sürecini garantiler.

---

## 🧩 Temel Yapı Taşları (Core Components)

### 🔹 Perception Encoder
- **Rolü:** Ham çevresel veriyi düşük boyutlu latent vektörlere dönüştürür.
- **Detay:** Yüksek boyutlu girdileri (görsel, metinsel veya coğrafi loglar) modelin işleyebileceği kompakt bir state representation formatına sıkıştırır.

### 🔹 Transition Dynamics Model
- **Rolü:** Mevcut state ve aksiyon ikilisinden gelecekteki state'i tahmin eder.
- **Detay:** Çevrenin fiziksel veya mantıksal kurallarını latent uzayda simüle ederek s(t+1) = f(s_t, a_t) fonksiyonunu uygular.

### 🔹 Reward / Safety Predictor
- **Rolü:** Simüle edilen gelecekteki durumun risk ve ödül skorunu hesaplar.
- **Detay:** Ajanın planladığı eylemin güvenli sınırları içinde kalıp kalmadığını denetleyen bir Energy Function veya sınıflandırıcı görevi görür.

### 🔹 Controller / Policy Network
- **Rolü:** Simülasyon sonuçlarına dayanarak en optimal aksiyonu seçer.
- **Detay:** Transition modelden gelen simülasyon çıktılarını değerlendirerek LLM veya RL ajanı için en iyi sonraki hamleyi belirler.

---

## 🔄 Adım Adım Çalışma Akışı

1. Ajan, çevreden anlık gözlem verisini ($o_t$) alır.
2. Perception Encoder, bu veriyi işleyerek mevcut latent state ($s_t$) temsili oluşturur.
3. LLM veya Ajan politikası, olası aday aksiyonlar ($a_t$) üretir.
4. Transition Dynamics Model, her bir aday aksiyon için gelecekteki durumu ($s_{t+1}$) simüle eder.
5. Safety Predictor, simüle edilen durumları güvenlik ve başarı kriterlerine göre skorlar.
6. En yüksek skora sahip güvenli aksiyon seçilir ve gerçek dış dünyaya/sisteme uygulanır.

---

## 📐 Mekanik & Matematiksel Sezgi

World Models mekanizmasının temelinde, çevre dinamiklerinin Markov Karar Süreci (MDP) çerçevesinde öğrenilmesi yatar. Model, doğrudan çevrenin sonsuz olasılıklarıyla uğraşmak yerine, çevreyi türevlenebilir (differentiable) bir latent uzayda taklit eder. Burada amaç, modelin öngörü hatasını minimize ederken, gelecekteki ödülleri maksimize eden bir policy gradient veya tree search (örneğin Monte Carlo Tree Search - MCTS) çalıştırmaktır. 

Neden işe yarıyor? Çünkü insan zihni de fiziksel dünyada her adımı körü körüne denemek yerine zihninde simüle eder. World Model, yapay zekaya bu bilişsel ara katmanı sağlar. Bu sayede model, dış dünyada maliyetli veya tehlikeli (fatal) hatalar yapmadan önce, içsel simülasyonda bu hataları türeterek ağırlıklarını günceller veya hatalı aksiyonları eler.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  A["Environment Observation"] --> B["Perception Encoder"]
  B --> C["Latent State st"]
  C --> D["Policy / LLM Agent"]
  D --> E["Candidate Actions at"]
  E --> F["Transition Dynamics Model"]
  F --> G["Simulated State st+1"]
  G --> H["Safety & Reward Predictor"]
  H --> I{"Safe Choice?"}
  I -->|Yes| J["Execute in Real World"]
  I -->|No| D
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Reactive LLM Agents (Standard ReAct)** | ReAct ajanları simülasyon yapmadan doğrudan dış dünya/araç çağrısı yapar; World Models ise aksiyonu önce içsel simülatörde test eder. | Düşük riskli, hızlı metin tabanlı görevlerde ReAct yeterlidir; ancak yüksek riskli, maliyetli veya fiziksel/coğrafi ajan sistemlerinde World Models zorunludur. |
| **Model-Free Reinforcement Learning** | Model-free yöntemler sadece deneme-yanılma ile politika öğrenir, çevre modeline sahip değildir; World Models çevrenin dinamik modelini açıkça öğrenir. | Veri verimliliğinin kritik olduğu ve her denemenin pahalı olduğu senaryolarda World Models tercih edilmelidir. |
| **Traditional Rule-Based Simulators** | Klasik simülatörler el yazması kurallarla çalışır; World Models ise veriden öğrenilen veri odaklı (data-driven) simülatörlerdir. | Kuralların yazılması imkansız veya çok karmaşık olduğu dinamik ortamlarda öğrenilen World Models kullanılır. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
import torch
import torch.nn as nn

class WorldModelSimulator(nn.Module):
    def __init__(self, state_dim: int, action_dim: int, latent_dim: int):
        super().__init__()
        # Çevresel gözlemi latent uzaya sıkıştıran encoder
        self.encoder = nn.Linear(state_dim, latent_dim)
        # Dinamik geçiş modeli: s_t ve a_t -> s_{t+1}
        self.transition_model = nn.Sequential(
            nn.Linear(latent_dim + action_dim, 128),
            nn.ReLU(),
            nn.Linear(128, latent_dim)
        )
        # Güvenlik ve ödül tahmin edici (Safety Predictor)
        self.safety_predictor = nn.Sequential(
            nn.Linear(latent_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 1),
            nn.Sigmoid() # 0 (Tehlikeli) ile 1 (Güvenli) arası skor
        )

    def forward(self, state: torch.Tensor, action: torch.Tensor):
        # 1. State'i latent uzaya taşı
        latent_state = self.encoder(state)
        
        # 2. State ve Action'ı birleştirip sonraki durumu simüle et
        combined_input = torch.cat([latent_state, action], dim=-1)
        next_latent_state = self.transition_model(combined_input)
        
        # 3. Sonraki durumun güvenlik skorunu hesapla
        safety_score = self.safety_predictor(next_latent_state)
        
        return next_latent_state, safety_score

# Örnek Kullanım
state_dim, action_dim, latent_dim = 64, 4, 32
model = WorldModelSimulator(state_dim, action_dim, latent_dim)

# Mock veri: Batch size 2, State/Action vektörleri
mock_state = torch.randn(2, state_dim)
mock_action = torch.randn(2, action_dim)

next_state, safety = model(mock_state, mock_action)
print("Simüle Edilmiş Latent State Boyutu:", next_state.shape)
print("Güvenlik Skorları:", safety.squeeze().tolist())
```

Yukarıdaki Python kodunda, bir World Model mimarisinin en temel bileşenleri olan Perception Encoder, Transition Dynamics Model ve Safety Predictor sınıfları PyTorch kullanılarak sıfırdan implement edilmiştir. Model, mevcut durum ile ajanın gerçekleştirmek istediği eylemi alarak, bu eylemin latent uzayda yaratacağı gelecekteki durumu hesaplar ve ardından bir güvenlik skoru üretir.

Kodun üretim aşamasındaki kritik katmanı `safety_predictor` modülüdür. Bu modül, ajanın gerçekleştireceği hamlenin sistem sınırlarını ihlal edip etmeyeceğini 0 ile 1 arasında bir olasılıkla denetler. Eğer dönen skor eşik değerin altındaysa, ajan gerçek sisteme istek atmaz; böylece üretim ortamında (production) hata maliyeti sıfırlanmış olur.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Otonom araçlar için karmaşık yol koşullarında anlık çarpışma önleme ve rota simülasyonu
- Kritik bulut altyapılarında otomatik ölçeklendirme (Auto-scaling) ve maliyet optimizasyonu simülasyonları
- Robotik süreç otomasyonunda (RPA) fiziksel donanım hasarlarını önleyen sanal test ortamları
- Finansal trading ajanlarının yüksek volatilite anındaki piyasa tepki simülasyonları

### ⚠️ Ne Zaman Seçilmemeli?
- Çok basit ve statik veri tabanı sorgulama (CRUD) işlemleri yapan düz LLM uygulamaları
- Simülasyon maliyetinin (computation overhead) gerçek dünya işlem maliyetinden çok daha yüksek olduğu anlık sohbet botları
- Çevre dinamiklerinin tamamen rastgele (non-deterministic) ve öngörülemez olduğu kaos ortamları

---

## 🚨 Üretim Ortamı Tuzakları & Çözümleri

- **Tuzak:** Latent Drift (Gizli Uzay Kayması): Modelin eğitildiği veri dağılımı ile üretim ortamındaki anlık veri dağılımının zamanla kopması ve simülasyonların yanıltıcı hale gelmesi.  
  **Çözüm:** Düzenli online fine-tuning döngüleri kurun ve simülasyon hata metriklerini (prediction error) gerçek dünya çıktılarıyla sürekli karşılaştıran bir monitoring harness'ı devreye alın.

- **Tuzak:** Simülasyon Gecikmesi (Inference Latency): Her ajan adımında ağır bir transition model çalıştırmanın API yanıt sürelerini kabul edilemez seviyelere çıkarması.  
  **Çözüm:** Transition modelleri ONNX veya TensorRT ile compile edin, hafif latent boyutları seçin ve kritik olmayan yan görevlerde simülasyonu bypass eden hibrit mimariler kullanın.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** Bir LLM ajanı üretim ortamında harici bir ödeme API'sine para transferi yapacaktır. World Models mimarisi bu senaryoda nasıl bir güvenlik katmanı sağlar?

<details>
<summary>💡 Cevabı Gör</summary>

World Model, ödeme talebini gerçek API'ye göndermeden önce transition dynamics ve safety predictor modülleri üzerinden simüle eder. API'nin dönebileceği olası hata kodlarını, bütçe sınır aşırımlarını veya dolandırıcılık risklerini latent uzayda hesaplar. Eğer güvenlik skoru düşük çıkarsa işlem engellenir.

</details>

**Soru 2:** Neden ham pikseller veya devasa metin logları üzerinde doğrudan World Model çalıştırmak yerine latent uzay (latent space) tercih edilir?

<details>
<summary>💡 Cevabı Gör</summary>

Ham yüksek boyutlu veriler üzerinde hesaplama yapmak aşırı yüksek bellek (KV-Cache/RAM) tüketimine ve yüksek gecikmeye yol açar. Latent uzay, verinin en kritik özniteliklerini düşük boyutlu vektörlerde sıkıştırarak simülasyonların çok daha hızlı ve düşük maliyetle çalışmasını sağlar.

</details>

**Soru 3:** Eğitim (Training) aşamasında World Model hangi öğrenme paradigmasını kullanır ve temel hedefi nedir?

<details>
<summary>💡 Cevabı Gör</summary>

Genellikle öz-denetimli (self-supervised) öğrenme kullanılır. Temel hedef, geçmiş gözlem ve aksiyon dizilerinden yola çıkarak gelecekteki durumları ($s_{t+1}$) en düşük öngörü hatasıyla tahmin eden transisyon fonksiyonunu optimize etmektir.

</details>

**Soru 4:** Model-free pekiştirmeli öğrenme ile World Models arasındaki en temel mimari fark nedir?

<details>
<summary>💡 Cevabı Gör</summary>

Model-free yöntemler sadece deneme-yanılma ile doğrudan aksiyon politikası öğrenir ve çevre hakkında dahili bir modele sahip değildir. World Models ise çevrenin dinamiklerini açıklayan açık bir simülasyon modeli kurarak ajanların planlama yapmasını sağlar.

</details>

---

## 📚 Derinleşmek İçin Temel Kaynaklar

- **World Models (Ha & Schmidhuber, 2018)** `Makale` — Modern World Models mimarisinin teorik temelini ve RNN/VAE entegrasyonunu anlatan öncü akademik çalışmadır.
- **Model-Based Reinforcement Learning with Latent Space Models (DreamerV3)** `Makale` — Latent uzayda dünya modellemesi yaparak karmaşık ortamlarda üstün başarı gösteren en güncel mimarilerden birini inceler.
- **AuxGeoWAM: Spatial and Geographic World Models for Agent Safety** `Makale` — Ajan güvenliği, coğrafi izlenebilirlik ve simülasyon tabanlı doğrula tekniklerinin modern LLM ajanlarındaki yerini gösterir.

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **[Energy-Based Models (EBM)](energy-based-models.md)** *(Bilgi Bankasında Mevcut)*
- **Model-Based Reinforcement Learning** *(Öğrenme Kuyruğuna Eklendi)*
- **Latent Space Dynamics** *(Öğrenme Kuyruğuna Eklendi)*
- **Monte Carlo Tree Search (MCTS)** *(Öğrenme Kuyruğuna Eklendi)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
