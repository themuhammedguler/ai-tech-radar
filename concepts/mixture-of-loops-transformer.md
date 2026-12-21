[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=mixture-of-loops-transformer)

# Mixture-of-Loops (MoL) Transformer

> **Kategori:** `Model Mimarileri` | **Seviye:** `İleri` | **Tarih:** `2026-12-21` | **Kaynak:** 🔥 Günün Trendlerinden Keşfedildi

> 💡 **Tek Cümlede:** Sabit derinlikli katman yapısını terk ederek, her token'ın karmaşıklığına göre paylaşımlı ağırlık döngüleri (loops) içinde dinamik olarak işlendiği yinelemeli bir mimari.

*Bağlam: Bugün Hacker News gündeminde yer alan Mixture-of-Loops Transformer mimarisi ile ilişkilidir.*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Standart bir Transformer, her ürünün (token) 24 farklı istasyondan sırayla geçtiği bir montaj hattına benzer; ürün basit bir vida da olsa karmaşık bir motor da olsa 24 istasyona uğrar. Mixture-of-Loops ise merkezi bir 'Uzman Atölyesi' gibidir. Basit bir vida atölyeye girer, tek bir turda işlenir ve çıkar. Karmaşık bir motor ise aynı uzmanların elinden defalarca geçer, her döngüde (loop) biraz daha rafine edilir. Eğer motor hala hazır değilse, 'Kalite Kontrol' (Router) onu bir tur daha dönmesi için içeri geri gönderir. Bu, işlem gücünü (compute) sadece ihtiyaç duyulan yere harcamamızı sağlar.

---

## ⚙️ Derinlemesine Mühendislik Özeti

Mixture-of-Loops (MoL), geleneksel 'stack of layers' (katman yığını) yaklaşımını, ağırlıkların paylaşıldığı ve token bazlı iterasyonun yapıldığı bir yapıya dönüştürür. Standart Transformer modellerinde derinlik sabittir (L katman). MoL'de ise bir veya birden fazla 'Loop Block' bulunur. Her bir blok, kendi içinde Attention ve MLP katmanlarını barındırır ancak bu bloklar her adımda yeni bir katman gibi değil, aynı parametrelerin (weight sharing) tekrar uygulanmasıyla çalışır. Bu durum, modelin parametre sayısını artırmadan 'efektif derinliğini' (effective depth) artırmasına olanak tanır.

Mimarinin 'Mixture' kısmı, birden fazla döngü bloğunun (experts) bulunabilmesinden gelir. Bir Router mekanizması, her adımda hangi token'ın hangi döngü bloğuna gireceğine veya işlemin sonlandırılıp sonlandırılmayacağına (Early Exit) karar verir. Bu, Mixture-of-Experts (MoE) mantığının genişlikten ziyade derinlik eksenine uygulanmış halidir. Eğitim sırasında, gradyanların çok uzun döngülerde kaybolmaması için 'Stochastic Depth' veya 'Fixed-Iteration' teknikleri kullanılırken, çıkarım (inference) sırasında 'Adaptive Computation Time' (ACT) prensipleriyle dinamik durdurma uygulanır.

Bellek ve gecikme (latency) açısından MoL, parametre verimliliği sağlar. 7B parametrelik bir modelin ağırlıklarını kullanarak, token'ları 32 kez döngüye sokarak 100B+ parametrelik bir modelin 'akıl yürütme' kapasitesine yaklaşmak mümkündür. Ancak, her döngü ardışıl (sequential) olduğu için, standart modellerdeki katman paralelliği avantajı burada bir darboğaza dönüşebilir. Bu durum, KV-Cache yönetimini daha karmaşık hale getirir çünkü aynı token için her döngüde güncellenen bir state yönetilmelidir.

Çalışma zamanında (runtime), MoL modelleri 'compute-bound' olmaktan ziyade 'logic-bound' hale gelir. Model, her token için ne kadar 'düşüneceğine' kendisi karar verir. Örneğin, bir 'evet/hayır' cevabı için 2 döngü yeterliyken, karmaşık bir matematik problemi için 20 döngü dönebilir. Bu, Throughput (iş çıkarma kapasitesi) ve Latency (gecikme) dengesini dinamik olarak yönetmeyi gerektiren yeni bir optimizasyon katmanı ekler.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

MoL, LLM'lerin en büyük sorunu olan 'sabit işlem maliyeti' problemini çözer. Mevcut modellerde 'The' kelimesi ile 'Quantum Physics' kavramı aynı miktarda compute harcar. MoL, compute bütçesini token'ın zorluğuna göre dağıtarak, kısıtlı donanım kaynaklarıyla çok daha derin mantıksal çıkarımlar yapabilen modellerin önünü açar.

---

## 🧩 Temel Yapı Taşları (Core Components)

### 🔹 Recurrent Loop Block
- **Rolü:** Parametrelerin paylaşıldığı ana işlem birimi.
- **Detay:** İçinde Attention ve Feed-Forward ağlarını barındıran, her iterasyonda aynı ağırlıkları kullanarak hidden state'i güncelleyen modül.

### 🔹 Router / Gating Network
- **Rolü:** Token akışını ve döngü seçimini yöneten beyin.
- **Detay:** Her adımda token'ın hangi loop bloğuna gideceğine veya çıkış yapıp yapmayacağına (halting) karar veren düşük parametreli bir katman.

### 🔹 Halting Logit (Exit Signal)
- **Rolü:** Döngünün ne zaman duracağını belirleyen sinyal.
- **Detay:** Token'ın temsilinin (representation) yeterince olgunlaşıp olgunlaşmadığını ölçen ve belirli bir eşik değerini (threshold) geçtiğinde işlemi sonlandıran mekanizma.

### 🔹 State Refiner
- **Rolü:** Hidden state'in iteratif güncellenmesi.
- **Detay:** Her döngü sonunda elde edilen çıktıyı, bir önceki state ile (genellikle residual connection ve LayerNorm eşliğinde) birleştiren yapı.

---

## 🔄 Adım Adım Çalışma Akışı

1. Girdi token'ları embedding katmanından geçerek ilk hidden state vektörlerini oluşturur.
2. Router, her token için başlangıç karmaşıklık skorunu hesaplar ve uygun Loop Block'a yönlendirir.
3. Token, seçilen Loop Block içindeki Attention ve MLP katmanlarından geçerek rafine edilir.
4. Her döngü sonunda 'Halting Logit' hesaplanır; eğer değer eşik değerin üzerindeyse veya Max_Loops'a ulaşıldıysa token döngüden çıkar.
5. Döngüden çıkmayan token'lar, güncellenmiş state'leri ile bir sonraki iterasyon için tekrar Router'a gider.
6. Tüm token'lar döngülerini tamamladığında, final state'ler LM Head katmanına gönderilerek bir sonraki token tahmini yapılır.

---

## 📐 Mekanik & Matematiksel Sezgi

Matematiksel olarak MoL, bir Ordinary Differential Equation (ODE) çözümleyicisine benzer. $h_{t+1} = h_t + f(h_t, 	heta)$ formülünde $f$ fonksiyonu (Loop Block) aynı parametrelerle ($	heta$) tekrar tekrar uygulanır. Bu, modelin bir manifold üzerinde hedef noktaya (doğru temsil) adım adım yaklaşmasını sağlar. Standart Transformer'larda her adımda farklı bir $f_i$ ve $	heta_i$ kullanılırken, MoL'de aynı operatörün iteratif uygulanması 'kararlı bir yakınsama' (convergence) sağlar.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  In["Input Token"] --> Embed["Embedding Layer"]
  Embed --> Router{"Router / Gate"}
  Router -->|"Loop A"| BlockA["Loop Block A (Shared Weights)"]
  Router -->|"Loop B"| BlockB["Loop Block B (Shared Weights)"]
  BlockA --> Check{"Halt? (Threshold)"}
  BlockB --> Check
  Check -->|"No (Iter < Max)"| Router
  Check -->|"Yes"| LMHead["LM Head / Output"]
  LMHead --> Out["Next Token Prediction"]
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Standard Transformer** | Sabit derinlik (L katman) vs. Dinamik derinlik (N döngü). | Gecikmenin (latency) çok kritik olduğu ve compute bütçesinin sınırsız olduğu durumlarda standart yapı daha öngörülebilirdir. |
| **Mixture-of-Experts (MoE)** | MoE genişliği (parametre sayısı) artırırken, MoL derinliği (işlem süresi) artırır. | Bellek (VRAM) kısıtlıysa ancak yüksek zeka isteniyorsa MoL; VRAM bolsa ve throughput isteniyorsa MoE seçilmeli. |
| **Universal Transformer** | Universal Transformer tüm token'ları aynı sayıda döndürürken, MoL 'Mixture' yapısıyla farklı token'lara farklı yollar sunar. | Görevler arası zorluk farkı çok yüksekse (örn. kodlama + sohbet) MoL daha verimlidir. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
import torch
import torch.nn as nn

class LoopBlock(nn.Module):
    """Paylaşımlı ağırlıklara sahip tek bir döngü bloğu"""
    def __init__(self, d_model, nhead):
        super().__init__()
        self.attn = nn.MultiheadAttention(d_model, nhead, batch_first=True)
        self.mlp = nn.Sequential(
            nn.Linear(d_model, 4 * d_model),
            nn.GELU(),
            nn.Linear(4 * d_model, d_model)
        )
        self.norm1 = nn.LayerNorm(d_model)
        self.norm2 = nn.LayerNorm(d_model)

    def forward(self, x):
        # Residual connection yapısı
        attn_out, _ = self.attn(x, x, x)
        x = self.norm1(x + attn_out)
        mlp_out = self.mlp(x)
        x = self.norm2(x + mlp_out)
        return x

class MixtureOfLoops(nn.Module):
    def __init__(self, d_model, nhead, num_loops=2, max_iter=8, halt_threshold=0.9):
        super().__init__()
        self.loops = nn.ModuleList([LoopBlock(d_model, nhead) for _ in range(num_loops)])
        self.router = nn.Linear(d_model, num_loops) # Hangi loop'a gidecek?
        self.halt_layer = nn.Linear(d_model, 1)     # Durmalı mı?
        self.max_iter = max_iter
        self.halt_threshold = halt_threshold

    def forward(self, x):
        batch_size, seq_len, d_model = x.shape
        active_mask = torch.ones(batch_size, seq_len, device=x.device)
        final_output = torch.zeros_like(x)
        
        for i in range(self.max_iter):
            if not active_mask.any(): break
            
            # Router kararı: Hangi loop bloğu kullanılacak?
            router_logits = self.router(x)
            loop_idx = torch.argmax(router_logits, dim=-1)
            
            # Basitleştirilmiş loop seçimi (Gerçekte her token farklı loop'a gidebilir)
            # Burada eğitim kolaylığı için en baskın loop seçiliyor
            selected_loop = self.loops[0] # Örnek amaçlı sabit
            x = selected_loop(x)
            
            # Halting mekanizması
            halt_prob = torch.sigmoid(self.halt_layer(x)).squeeze(-1)
            
            # Durma kararı alan token'ları maskele ve final_output'a yaz
            halt_now = (halt_prob > self.halt_threshold) & (active_mask > 0)
            if halt_now.any():
                final_output[halt_now] = x[halt_now]
                active_mask[halt_now] = 0
                
        # Hiç durmayanlar için son halini yaz
        final_output[active_mask > 0] = x[active_mask > 0]
        return final_output
```

Kod örneğinde `LoopBlock` sınıfı, standart bir Transformer katmanını temsil eder ancak bu katman `MixtureOfLoops` içinde defalarca çağrılır. `forward` metodundaki `for` döngüsü, modelin 'derinliğini' dinamik hale getirir. Her iterasyonda `halt_layer` aracılığıyla bir olasılık hesaplanır; bu olasılık `halt_threshold` değerini aşarsa, ilgili token'ın işlemi tamamlanmış sayılır ve `active_mask` üzerinden devre dışı bırakılır.

Gerçek bir implementasyonda, `router` her token'ı farklı bir `LoopBlock` uzmanına yönlendirebilir (MoE tarzı). Ancak bu durumda tensör operasyonlarını verimli yönetmek için 'scatter/gather' veya 'grouped gemm' operasyonları kullanılması gerekir. Kodda gösterilen `active_mask` mantığı, gereksiz hesaplamayı önlemek ve sadece 'henüz bitmemiş' token'lar üzerinde yoğunlaşmak için kritik bir kontrol mekanizmasıdır.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Düşük kaynaklı cihazlarda (Edge AI) yüksek kapasiteli akıl yürütme.
- Matematiksel kanıtlama ve kod üretimi gibi 'çok adımlı düşünme' gerektiren görevler.
- Dinamik zorluk seviyesine sahip müşteri hizmetleri chatbotları (basit sorulara hızlı, zor sorulara derin cevaplar).
- Uzun formlu içerik analizi (özetleme için az, derin analiz için çok döngü).

### ⚠️ Ne Zaman Seçilmemeli?
- Gerçek zamanlı ses/video işleme gibi sabit gecikme (jitter-free) gerektiren sistemler.
- Donanım hızlandırıcıların (TPU/ASIC) dinamik döngüleri optimize edemediği çok düşük seviyeli ortamlar.
- Tokenlar arası karmaşıklık farkının çok az olduğu homojen veri setleri.

---

## 🚨 Üretim Ortamı Tuzakları & Çözümleri

- **Tuzak:** Infinite Loops (Sonsuz Döngü): Halting mekanizmasının hiçbir zaman eşiği geçememesi.  
  **Çözüm:** Mutlak bir 'Max_Iterations' (Hard Cap) sınırı koyun ve eğitimde halting logit'lerini normalize eden bir penalty term kullanın.

- **Tuzak:** KV-Cache Explosion: Her döngüde KV değerlerinin yeniden hesaplanması veya saklanması.  
  **Çözüm:** Cross-loop KV-sharing tekniklerini uygulayın; yani token döngü içindeyken sadece kendi query'sini güncellesin, key/value çiftlerini sabit tutmaya çalışın.

- **Tuzak:** Gradient Vanishing/Exploding: Paylaşımlı ağırlıklar üzerinden 20-30 kez geçmek gradyanları bozar.  
  **Çözüm:** Weight-tying için özel initialization (örn. ReZero veya Skip-Init) ve gradient clipping kullanın.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** MoL mimarisinde bir token'ın 5 döngü yapması ile 10 döngü yapması arasındaki VRAM farkı nedir?

<details>
<summary>💡 Cevabı Gör</summary>

VRAM farkı yoktur çünkü ağırlıklar (weights) paylaşımlıdır. Sadece işlem süresi (compute/time) artar.

</details>

**Soru 2:** Router mekanizması neden her adımda tekrar çalıştırılır?

<details>
<summary>💡 Cevabı Gör</summary>

Çünkü token'ın hidden state'i her döngüde değişir. Bir önceki adımda 'A' bloğuna giden token, rafine edildikten sonra bir sonraki adımda 'B' bloğuna gitmeye daha uygun hale gelebilir.

</details>

**Soru 3:** Batch içindeki bir token 2. adımda dururken diğeri 10. adımda durursa GPU verimliliği nasıl etkilenir?

<details>
<summary>💡 Cevabı Gör</summary>

Bu durum 'SIMD Divergence' benzeri bir verimsizlik yaratır. GPU, batch'teki en uzun döngü bitene kadar çalışmaya devam eder. Bunu çözmek için 'Continuous Batching' benzeri tekniklerle biten token'ların yerine yenileri alınmalıdır.

</details>

**Soru 4:** MoL modelini eğitirken 'Halting' olasılıklarının toplamını neden 1'e zorlamayız?

<details>
<summary>💡 Cevabı Gör</summary>

Çünkü halting bir olasılık dağılımı değil, bir 'durma sinyali'dir. Her adımda bağımsız olarak 'yeterli mi?' sorusuna cevap aranır. Eğer toplamı 1'e zorlanırsa, model çok erken durmaya meyilli olur.

</details>

---

## 📚 Derinleşmek İçin Temel Kaynaklar

- **Universal Transformers** `Makale` — MoL'un atası sayılan bu makale, ağırlık paylaşımı ve ACT (Adaptive Computation Time) kavramlarını ilk kez derinlemesine açıklar.
- **Deep Equilibrium Models (DEQ)** `Makale` — Sonsuz derinlikteki modellerin matematiksel sınırlarını ve sabit nokta (fixed-point) iterasyonlarını anlamak için temel kaynaktır.
- **HuggingFace - Mixture of Experts Blog** `Dokümantasyon` — MoL'un 'Mixture' kısmındaki yönlendirme (routing) mantığının temelini kavramak için en iyi pratik rehberdir.

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **Adaptive Computation Time (ACT)** *(Öğrenme Kuyruğuna Eklendi)*
- **Weight Tying** *(Öğrenme Kuyruğuna Eklendi)*
- **Recurrent Neural Networks (RNN)** *(Öğrenme Kuyruğuna Eklendi)*
- **Stochastic Depth** *(Öğrenme Kuyruğuna Eklendi)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
