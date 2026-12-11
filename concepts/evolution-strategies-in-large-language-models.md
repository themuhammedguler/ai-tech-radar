[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=evolution-strategies-in-large-language-models)

# Evolution Strategies in Large Language Models

> **Kategori:** `Eğitim & Hizalama` | **Seviye:** `İleri` | **Tarih:** `2026-12-11` | **Kaynak:** 🔥 Günün Trendlerinden Keşfedildi

> 💡 **Tek Cümlede:** Gradyan hesaplamaya ve Backpropagation maliyetine ihtiyaç duymadan, popülasyon tabanlı rastgele mutasyonlar ve fitness değerlendirmesiyle LLM ağırlıklarını optimize eden ölçeklenebilir bir optimizasyon metodolojisidir.

*Bağlam: Büyük dil modellerinde pekiştirmeli öğrenmenin ötesinde ince ayar yapmak için ölçeklenebilir evrimsel stratejilerin tartışılmasıyla ilişkilidir.*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Yazılım mühendisliğinde bir mimariyi refactor ederken hiç unit test yazmadığınızı, bunun yerine aynı anda 100 farklı geliştiriciye kodun küçük varyasyonlarını yazdırıp, her birinin çıkardığı ürünü otomatik bir benchmark testine soktuğunuzu hayal edin. Hangi varyasyon en yüksek skoru alırsa, bir sonraki iterasyonda o kodun üzerine küçük mutasyonlar ekleyerek devam edersiniz. Kodun içindeki mantığı matematiksel olarak türevleyerek bulmak yerine, tamamen deneme-yanılma ve 'hayatta kalma' mekanizmasıyla en optimal kod tabanına ulaşırsınız. Evolution Strategies tam olarak LLM ağırlıkları için bu dağıtık ve türevsiz optimizasyon sürecini işletir.

---

## ⚙️ Derinlemesine Mühendislik Özeti

Evolution Strategies (ES), geleneksel Reinforcement Learning (RL) veya Supervised Fine-Tuning (SFT) süreçlerinde kullanılan türev tabanlı Backpropagation mekanizmalarına güçlü ve sıfırdan farklı bir alternatif sunar. LLM'ler milyarlarca parametreye sahip olduğu için, standart RLHF (Reinforcement Learning from Human Feedback) süreçlerinde Policy Gradient hesaplamak, Actor-Critic ağlarını bellekte tutmak ve KV-Cache ile devasa grafikler (computation graphs) üzerinde forward-backward pass çalıştırmak muazzam bir VRAM ve hesaplama maliyeti doğurur. ES ise modeli adeta bir 'kara kutu' (black-box) olarak ele alır; model ağırlıklarına küçük Gauss gürültüleri (perturbations) ekleyerek yüzlerce farklı model varyasyonu (population) üretir ve bunları paralel Inference cluster'larında koşturur.

Eğitim (Training) ve çıkarım (Inference) dinamikleri açısından ES, Backpropagation'ın aksine katmanlar arası bellek tüketimini (Activation Memory) sıfıra indirir. Geleneksel eğitimde tüm ara aktivasyonlar VRAM'de saklanırken, ES sadece ağırlık vektörlerini ve üretilen gürültü skorlarını tutar. Dağıtık sistemler (distributed systems) mimarisinde, master node sadece rastgele sayı üreteci (RNG) tohumlarını (seeds) worker node'lara gönderir; worker'lar kendi yerel cihazlarında bu tohumları kullanarak ağırlıkları mutasyona uğratır ve hızlı bir batarya testinden (fitness evaluation) geçirir. Bu sayede iletişim darboğazı (communication overhead) minimuma iner ve binlerce GPU üzerinde lineere yakın bir ölçeklenebilirlik elde edilir.

Bellek, gecikme (latency) ve throughput açısından ES, özellikle çok büyük LLM'lerin prompt optimizasyonu, system prompt evrimi veya adapter (LoRA) ağırlıklarının türevsiz hizalanmasında devasa avantajlar sağlar. Inference aşamasında model standart bir transformer olarak çalışırken, eğitim aşamasında GPU'lar arası gradyan senkronizasyonu (AllReduce) yerine sadece scalar skorların toplanması gerekir. Bu durum, özellikle cluster içi ağ bant genişliğinin sınırlı olduğu ortamlarda eğitim hızını dramatik ölçüde artırır.

Bununla birlikte, ES'in en büyük teknik zorluğu yüksek boyutlu uzaylarda (milyarlarca parametre) rastgele aramanın verimsizleşmesidir. Bu yüzden güncel mühendislik uygulamalarında tüm modeli evrimleştirmek yerine, LoRA rank matrisleri veya özel prompt token dizileri gibi düşük boyutlu alt uzaylar (low-dimensional subspaces) hedef alınır.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

Geleneksel RLHF ve DPO yöntemleri, türev alınabilirlik (differentiability) zorunluluğu nedeniyle kapalı kaynaklı veya türevi alınamayan harici API tabanlı LLM'lerin optimize edilmesini imkansız kılar. Ayrıca milyonlarca tokenlık context window'lara sahip modern modellerde Backpropagation yapmak VRAM sınırlarını zorlar. Evolution Strategies, gradyan gerektirmeyen yapısı sayesinde hem donanım kısıtlarını aşar hem de harici black-box API'leri optimize etme yeteneğiyle yapay zeka mühendisliğinde yeni bir ufuk açar.

---

## 🧩 Temel Yapı Taşları (Core Components)

### 🔹 Population Generator
- **Rolü:** Ana model ağırlıklarına Gauss gürültüsü ekleyerek model varyasyonları üretir.
- **Detay:** RNG seed'lerini kullanarak merkezi bir depolama maliyeti olmaksızın binlerce paralel model klonu için mutasyon vektörleri oluşturur.

### 🔹 Distributed Worker Pool
- **Rolü:** Mutasyona uğramış model varyasyonlarını paralel inference cluster'larında koşturur.
- **Detay:** vLLM veya TensorRT-LLM altyapılarını kullanarak batch inference gerçekleştirir ve Throughput'u maksimize eder.

### 🔹 Fitness Evaluator / Reward Harness
- **Rolü:** Her bir model varyasyonunun çıktı kalitesini ölçer.
- **Detay:** LLM-as-a-judge, unit test execution veya unit-based reward function kullanarak her modele bir skaler fitness değeri atar.

### 🔹 Weight Update Synthesizer
- **Rolü:** Skorlara göre ağırlık vektörlerini günceller.
- **Detay:** En yüksek fitness skoruna sahip varyasyonların gürültü yönlerini skorsal ağırlıklarıyla (weights) birleştirerek ana modeli bir sonraki nesle taşır.

---

## 🔄 Adım Adım Çalışma Akışı

1. Master node, ana LLM ağırlık vektörüne eklenecek rastgele gürültü vektörleri için bir dizi RNG seed üretir.
2. Worker node'lar seed'leri alarak kendi yerel belleklerinde mutasyona uğramış model kopyalarını (perturbations) anlık olarak oluşturur.
3. Her bir worker, mutasyona uğramış modeli kullanarak değerlendirme veri setindeki prompt'lar üzerinde paralel inference çalıştırır.
4. Fitness Evaluator, her modelin çıktılarını önceden tanımlanmış bir ödül fonksiyonuna (reward harness) sokarak skaler skorlar üretir.
5. Master node, tüm worker'lardan gelen skorları toplar ve skorların ortalamasına göre en iyi performansı gösteren yönleri weighted sum ile birleştirir.
6. Ana model ağırlıkları, bu birleştirilmiş yön ve öğrenme oranı (learning rate) ile güncellenerek yeni nesil modele geçilir.

---

## 📐 Mekanik & Matematiksel Sezgi

Evolution Strategies, amaç fonksiyonunun (objective function) beklenen değerinin gradyanını, türev almadan Monte Carlo simülasyonu yoluyla tahmin eder. Temel sezgi şudur: Eğer ağırlık uzayında rastgele yönlerde oklar atar ve her okun ucundaki modelin ne kadar iyi performans gösterdiğini (fitness) ölçebilirsek, en iyi performans gösteren okların yönüne doğru ağırlıklarımızı kaydırabiliriz. 

Bu mekanizma, loss landscape içinde lokal minimumlara veya türevlenebilirliğin bozulduğu dik kayalıklara takılan Backpropagation'a kıyasla çok daha robust (dayanıklı) bir keşif (exploration) sağlar. Ağırlık güncellemesi, skaler ödüllerle ağırlıklandırılmış gürültü vektörlerinin ortalaması olarak hesaplandığı için, GPU'lar arası devasa gradyan matrisleri yerine sadece küçük skaler değerler transfer edilir.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  A["Master Node (Seed Generator)"] -->|Seed Listesi| B["Worker Node 1"]
  A -->|Seed Listesi| C["Worker Node 2"]
  B -->|Mutasyona Uğramış Ağırlık| D["Inference & Fitness 1"]
  C -->|Mutasyona Uğramış Ağırlık| E["Inference & Fitness 2"]
  D -->|Skaler Skor 1| F["Weight Update Synthesizer"]
  E -->|Skaler Skor 2| F
  F -->|Güncellenmiş Ana Ağırlık| A
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Reinforcement Learning from Human Feedback (RLHF / PPO)** | RLHF actor, critic ve reward ağları ile türevlenebilir policy gradient kullanır; ES ise türevsiz, popülasyon tabanlı rastgele mutasyonlar uygular. | Yüksek boyutlu tam model ince ayarında RLHF; black-box optimizasyon, prompt evrimi veya aşırı büyük modellerde VRAM tasarrufu için ES seçilmelidir. |
| **Direct Preference Optimization (DPO)** | DPO, reward modeline ihtiyaç duymadan doğrudan tercih veri seti üzerinden cross-entropy kaybı ile optimize eder. | Statik tercih verileriniz varsa DPO; dinamik bir ortamda veya harici API'ler üzerinden model davranışını evrimleştirecekseniz ES tercih edilmelidir. |
| **Supervised Fine-Tuning (SFT)** | SFT, hedef metinleri doğrudan taklit etmeye dayalı klasik backpropagation eğitimdir. | Temel model yeteneklerini kazanmak için SFT; mevcut bir modelin belirli bir metrik üzerindeki performansını türevsiz iyileştirmek için ES kullanılır. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
import numpy as np

class EvolutionStrategyOptimizer:
    def __init__(self, initial_weights, population_size=50, sigma=0.1, lr=0.01):
        self.weights = initial_weights
        self.pop_size = population_size
        self.sigma = sigma  # Gürültü şiddeti (Noise scale)
        self.lr = lr        # Öğrenme oranı

    def mutate(self):
        # Rastgele gürültü vektörleri (perturbations) üretilir
        noise = [np.random.randn(*self.weights.shape) for _ in range(self.pop_size)]
        return noise

    def step(self, rewards, noise):
        # Ödülleri normalize etme (Zero-mean, unit-variance)
        normalized_rewards = (rewards - np.mean(rewards)) / (np.std(rewards) + 1e-8)
        
        # Ağırlık güncellemesi: En iyi ödülü alan gürültü yönlerinin ağırlıklı ortalaması
        weighted_sum = np.zeros_like(self.weights)
        for r, eps in zip(normalized_rewards, noise):
            weighted_sum += r * eps
            
        self.weights += (self.lr / (self.pop_size * self.sigma)) * weighted_sum

# Örnek Kullanım Simülasyonu
if __name__ == "__main__":
    np.random.seed(42)
    target_weights = np.array([1.5, -2.0, 3.2]) # Hedef optimal ağırlıklar
    initial_weights = np.array([0.0, 0.0, 0.0])
    
    es = EvolutionStrategyOptimizer(initial_weights, population_size=100, sigma=0.1, lr=0.05)
    
    for generation in range(50):
        noise_list = es.mutate()
        rewards = np.zeros(es.pop_size)
        
        # Her mutasyonun fitness değerini hesapla (Hedef ağırlığa olan L2 mesafesinin negatifi)
        for i, noise in enumerate(noise_list):
            candidate_weights = es.weights + es.sigma * noise
            rewards[i] = -np.sum((candidate_weights - target_weights) ** 2)
            
        es.step(rewards, noise_list)
        if generation % 10 == 0:
            print(f"Generation {generation}, Current Weights: {es.weights}")
```

Yukarıdaki Python kod tabanı, Evolution Strategies mantığının çekirdeğini oluşturan popülasyon tabanlı mutasyon ve ödül tabanlı ağırlık güncelleme mekanizmasını simüle eder. `mutate` fonksiyonu, model ağırlık uzayında Gauss dağılımına uygun rastgele yönler (gürültüler) üretirken, `step` fonksiyonu bu gürültülerin getirdiği skaler ödülleri normalize ederek (fitness shaping) en verimli yönleri ana ağırlıklara entegre eder. Bu yapı, herhangi bir gradyan hesabı veya backward pass yapmaksızın optimizasyonun gerçekleştirilebileceğini gösterir.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Harici ve kapalı kaynaklı (Black-Box) LLM API'lerinin prompt mühendisliği ve system prompt optimizasyonu
- LoRA (Low-Rank Adaptation) ağırlık matrislerinin türevsiz ve dağıtık sistemlerde ölçeklenebilir hizalanması
- LLM ajan tabanlı sistemlerde (Agentic Workflows) ajan davranış parametrelerinin evrimsel olarak optimize edilmesi
- Donanım kısıtlı Edge cihazlarında çalışan küçük dil modellerinin (SLM) bellek dostu adaptasyonu

### ⚠️ Ne Zaman Seçilmemeli?
- Model parametre boyutu çok büyükken (örn. 70B+) tüm model ağırlıklarının ES ile sıfırdan eğtilmeye çalışılması (Arama uzayı çok büyük kalır)
- Yüksek hassasiyetli ve anlık türev tabanlı hassas ayarın gerekli olduğu kritik güvenlik senaryoları
- Paralel inference yapacak yeterli GPU cluster veya worker altyapısının bulunmadığı bütçe kısıtlı ortamlar

---

## 🚨 Üretim Ortamı Tuzakları & Çözümleri

- **Tuzak:** Popülasyon boyutunun (Population Size) yetersiz tutulması nedeniyle modelin lokal minimumlara sıkışması  
  **Çözüm:** Worker havuzunu yatayda ölçeklendirerek popülasyon boyutunu artırın ve fitness shaping uygulayarak aşırı uçlardaki skorların optimizasyonu domine etmesini engelleyin.

- **Tuzak:** Gürültü şiddetinin (Sigma) yanlış ayarlanması sebebiyle keşif (exploration) ve sömürü (exploitation) dengesinin bozulması  
  **Çözüm:** Eğitim ilerledikçe sigma değerini dinamik olarak düşüren (annealing schedule) bir mekanizma entegre edin.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** Evolution Strategies yönteminin standart Backpropagation tabanlı RLHF'e kıyasla VRAM tüketimi açısından en temel mimari avantajı nedir?

<details>
<summary>💡 Cevabı Gör</summary>

ES, model katmanları arasındaki ara aktivasyonları (activations) bellekte tutma zorunluluğunu ortadan kaldırır çünkü türev (backward pass) hesaplaması yapmaz; sadece ağırlıklar ve skaler skorlar işlenir.

</details>

**Soru 2:** Binlerce parametreye sahip bir LLM üzerinde ES çalıştırırken, tüm model ağırlıkları yerine niçin genellikle LoRA veya prompt embedding'ler hedef alınır?

<details>
<summary>💡 Cevabı Gör</summary>

Yüksek boyutlu tam model uzayında rastgele mutasyonlarla optimumu bulmak lanetin laneti (curse of dimensionality) nedeniyle aşırı verimsizdir; düşük boyutlu alt uzaylar arama verimliliğini katbekat artırır.

</details>

**Soru 3:** Dağıtık bir ES eğitim cluster'ında master node ile worker node'lar arasında devasa gradyan matrisleri yerine neden sadece RNG seed'leri transfer edilir?

<details>
<summary>💡 Cevabı Gör</summary>

Ağ bant genişliği darboğazını (communication overhead) sıfıra indirmek için; her worker kendi yerelinde aynı seed ile gürültüyü rekonstrakte ederek iletişim maliyetini minimuma indirir.

</details>

**Soru 4:** Fitness Evaluator aşamasında model çıktıları değerlendirilirken skaler skorların normalize edilmesi (Zero-mean, unit-variance) neden kritiktir?

<details>
<summary>💡 Cevabı Gör</summary>

Farklı nesillerdeki ödül ölçeklerinin dalgalanmasını önlemek ve aşırı yüksek/düşük skora sahip tekil mutasyonların (outliers) tüm ağırlık güncelleme vektörünü manipüle etmesini engellemek için.

</details>

---

## 📚 Derinleşmek İçin Temel Kaynaklar

- **Evolution Strategies as a Scalable Alternative to Reinforcement Learning** `Makale` — OpenAI'ın ES'in derin öğrenmede RL'e nasıl ölçeklenebilir bir alternatif olabileceğini kanıtladığı seminal makaledir.
- **Natural Evolution Strategies (NES)** `Makale` — Evrimsel stratejilerin gradyan tabanlı optimizasyon yöntemleriyle matematiksel köprüsünü ve bilgi teorik temellerini açıklar.
- **Distributed ES Frameworks in JAX / PyTorch** `Açık Kaynak Repo` — Modern GPU cluster'larında yüksek performanslı dağıtık ES implementasyonlarını incelemek için en iyi pratik reposudur.

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **Direct Preference Optimization (DPO)** *(Öğrenme Kuyruğuna Eklendi)*
- **Policy Gradient Methods** *(Öğrenme Kuyruğuna Eklendi)*
- **Black-Box Optimization** *(Öğrenme Kuyruğuna Eklendi)*
- **Parameter-Efficient Fine-Tuning (PEFT)** *(Öğrenme Kuyruğuna Eklendi)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
