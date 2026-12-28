[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=state-space-models)

# State Space Models (SSM / Mamba)

> **Kategori:** `Model Mimarileri` | **Seviye:** `İleri` | **Tarih:** `2026-12-28` | **Kaynak:** 🧭 AI Mühendislik Müfredatı

> 💡 **Tek Cümlede:** Transformer mimarisinin O(N^2) Attention darboğazını aşarak doğrusal O(N) karmaşıklıkla uzun bağlamları işleyen, dinamik ve donanım dostu yeni nesil sekans modelleme mimarisi.

*Bağlam: AI Bilgi Haritası Kuyruğu*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Yazılım dünyasından düşünelim: Standart Transformer mimarisi, yazdığınız her kod satırında (token) geçmişteki tüm satırlara tek tek bakıp bir harita çıkarmak gibidir (KV-Cache ile devasa bir RAM tüketimi ve O(N^2) maliyet). Kodunuz uzadıkça bilgisayar kilitlenir. State Space Models (SSM) ve özellikle Mamba ise haritayı baştan okumak yerine, cebinde taşıdığı küçük ve akıllı bir durum özeti (State Vector) ile çalışır. Her yeni satır geldiğinde bu özeti anlık olarak günceller. Kod satırı milyonlarca satır olsa bile cebinizdeki özetin boyutu sabittir ve işlem süresi satır sayısıyla doğrusal (O(N)) olarak artar.

---

## ⚙️ Derinlemesine Mühendislik Özeti

State Space Models (SSM), klasik kontrol teorisindeki lineer dinamik sistemlerden ilham alan ve girdi sekanslarını (1D) gizli bir sürekli durum (hidden state) üzerinden çıkış sekanslarına dönüştüren diferansiyel denklem tabanlı mimarilerdir. Klasik SSM'ler (örneğin S4), doğrusal zamanla değişmeyen (Linear Time-Invariant - LTI) yapıları nedeniyle veriye dinamik olarak adapte olamazken; Mamba mimarisi bu dezavantajı 'Selective' (Seçici) mekanizma ile ortadan kaldırır. Seçicilik sayesinde model, girdiye bağlı olarak hangi bilgilerin gizli durumda tutulacağını (saklanacağını) ve hangi bilgilerin unutulacağını dinamik olarak belirler.

Eğitim (Training) aşamasında SSM'ler, geleneksel autorepressif döngülerden sıyrılarak Evrişim (Convolution) matrisleri aracılığıyla tamamen paralelleştirilebilir ve GPU üzerindeki Tensor Core'lardan maksimum verim alınarak devasa veri kümelerinde çok hızlı eğitilir. Çıkarım (Inference) aşamasında ise model, gizli durumu yinelemeli (Recurrent) bir formda günceller. Bu sayede, geleneksel Transformer'larda gördüğümüz ve bağlam uzadıkça patlayan KV-Cache bellek maliyeti tamamen ortadan kalkar; bellek tüketimi girdi uzunluğundan bağımsız olarak sabit kalır ve Latency (gecikme) dramatik ölçüde düşer.

Mamba'nın donanım düzeyindeki başarısının ardında, GPU SRAM ve HBM (High Bandwidth Memory) arasındaki veri transferini minimize eden donanım duyarlı (hardware-aware) özel bir tarama (selective scan) algoritması yatar. Geleneksel attention mekanizmaları bellek bant genişliğine (memory bandwidth bound) takılırken, SSM'ler hesaplama yoğunluklu (compute bound) operasyonlara dönüştürülerek donanım sınırlarına dayanır. Bu durum, özellikle gerçek zamanlı ses, video ve uzun metin işleme senaryolarında Throughput değerlerini katbekat artırır.

Ancak bu mimari serbestlik, dikkat mekanizmasının doğrudan veri seçme esnekliğine kıyasla optimizasyon zorluklarını da beraberinde getirir. Gizli durumun (hidden state) boyutunun sabit olması, modelin çok uzak geçmişteki spesifik bir detayı saklama kapasitesini sınırlayabilir; bu nedenle mimari içi matrislerin (A, B, C) girdiye göre dinamik olarak parametrelendirilmesi kritik önem taşır. Mühendislik açısından, Mamba tabanlı modellerin eğitimi ve hata ayıklaması (debugging), standart Transformer altyapılarına kıyasla daha derinlemesine CUDA ve donanım bilgisi gerektirir.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

Üretken yapay zeka dünyasında Transformer modelleri (LLM'ler), uzun bağlamlarda (Long Context) karşılaştıkları O(N^2) bellek ve hesaplama maliyeti duvarına çarpmaktadır. 100k+ token bağlamlarında KV-Cache tüketimi GPU VRAM'lerini tüketmekte ve inference maliyetlerini sürdürülemez kılmaktadır. Mamba ve SSM mimarileri, doğrusal karmaşıklıkları ve sabit bellek ayak izleri sayesinde, uç cihazlarda (edge devices) bile milyonlarca tokenlik bağlamların maliyetsiz ve gecikmesiz işlenmesini sağlayarak yapay zeka entegrasyonlarında yeni bir dönemi başlatmaktadır.

---

## 🧩 Temel Yapı Taşları (Core Components)

### 🔹 State Space Equations (A, B, C Matrisleri)
- **Rolü:** Sistemin sürekli zaman dinamiklerini ve durum geçişlerini tanımlayan matematiksel çekirdek.
- **Detay:** A matrisi sistemin hafıza eğrisini belirlerken, B girdileri gizli duruma projekte eder, C ise gizli durumu çıkışa dönüştürür. Mamba'da bu matrisler statik değil, girdiye bağlı olarak dinamik üretilir.

### 🔹 Selective Scan Mechanism
- **Rolü:** Modelin girdideki hangi bilgileri saklayacağına, hangilerini unutacağına karar veren dinamik kapılama mekanizması.
- **Detay:** Klasik SSM'lerin veriye kör kalma dezavantajını çözer. Delta parametresi üzerinden A ve B matrislerini girdiye göre anlık olarak modüle ederek bilgi akışını filtreler.

### 🔹 Hardware-Aware Parallel Scan
- **Rolü:** GPU bellek hiyerarşisini optimize ederek yinelemeli döngüleri paralelleştiren özel çekirdek.
- **Detay:** Standard recurrent işlemler GPU'da paralelleştirilemezken, bu özel tarama algoritması FlashAttention mantığına benzer şekilde SRAM üzerinde kernel fusion kullanarak I/O darboğazını ortadan kaldırır.

### 🔹 Mamba Block (SSM + MLP Mix)
- **Rolü:** Transformer katmanındaki Self-Attention ve FFN bloklarının yerini alan hibrit mimari yapı taşı.
- **Detay:** Girdiyi iki kola ayıran, bir kolunda derinlemesine 1D konvülasyon ve SSM çalıştıran, diğer kolunda ise kapılama (gating) uygulayarak sinyali birleştiren temel bloktur.

---

## 🔄 Adım Adım Çalışma Akışı

1. Girdi token sekansı modelinembedding katmanından geçirilerek vektör matrisine dönüştürülür.
2. Girdi, Mamba bloğunun içine alınır ve iki paralel projeksiyon koluna bölünür.
3. Birinci kolda kısa vadeli yerel özellikleri yakalamak için 1D Causal Convolution uygulanır.
4. Seçici mekanizma (Selective Mechanism) devreye girerek girdi token'larına dayanarak A, B ve C matris parametrelerini dinamik olarak hesaplar.
5. Sürekli zaman denklemleri ayrıklaştırılır (discretization) ve donanım uyumlu paralel tarama (Parallel Scan) ile gizli durum (hidden state) güncellenir.
6. Güncellenen gizli durum çıkış matrisi C ile çarpılarak sonraki katmana veya son token olasılıklarına aktarılır.

---

## 📐 Mekanik & Matematiksel Sezgi

SSM'lerin temel sezgisi, bir sinyali sürekli bir fonksiyondan geçirerek sıkıştırmak ve bu sıkıştırılmış formu küçük bir vektör (hidden state) içinde tutmaktır. Karmaşık türevsel denklemleri doğrudan çözmek yerine, bilgisayarların anlayabileceği ayrık zamanlı (discrete-time) formüllere dönüştürülür. Delta parametresi burada bir 'zaman adımı' görevi görür; Delta büyükse model girdiyi önemser ve duruma kaydeder, Delta küçükse girdiyi filtreler ve unutur. Bu sayede model, dikkat mekanizmasının yaptığı gibi geçmişteki her kelimeye tek tek bakmak zorunda kalmaz; geçmişin özeti zaten mevcut gizli durumun içindedir ve yeni gelen kelime sadece bu özeti günceller.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  A["Token Sekansı"] --> B["Embedding ve Projeksiyon"]
  B --> C["Mamba Bloğu (İki Kol)"]
  C --> D["1D Causal Convolution"]
  C --> E["Gating ve Silu Aktivasyonu"]
  D --> F["Seçici Tarama (Selective Scan)"]
  E --> F
  F --> G["Gizli Durum Güncellemesi (Hidden State)"]
  G --> H["Çıkış Projeksiyonu ve Sonraki Token"]
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Transformer (Self-Attention)** | Transformer O(N^2) bellek ve işlem maliyetine sahipken, Mamba O(N) doğrusal karmaşıklığa sahiptir. | Kısa bağlamlarda maksimum doğruluk ve yaygın ekosistem desteği için Transformer; aşırı uzun bağlamlar ve düşük gecikmeli edge çıkarımı için Mamba. |
| **Linear Attention (RWKV, RetNet)** | Her ikisi de doğrusal karmaşıklığı hedefler ancak Mamba, girdiye duyarlı seçici (selective) mekanizması sayesinde veriyi filtrelemede çok daha üstündür. | Saf doğrusal rekürens istendiğinde RWKV, maksimum bağlam duyarlılığı ve modern LLM performans eşdeğeri için Mamba. |
| **RNN / LSTM** | Klasik RNN'ler paralelleştirilemediği için yavaş eğitilir; Mamba ise eğitim sırasında evrişim formunda tamamen paralelleştirilebilir. | Eski donanımlar ve basit işler için LSTM, modern ve devasa ölçekte uzun sekans eğitimi için kesinlikle Mamba. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
import torch
import torch.nn as nn

class SimpleSSMBlock(nn.Module):
    def __init__(self, d_model: int, state_dim: int):
        super().__init__()
        self.d_model = d_model
        self.state_dim = state_dim
        
        # Girdiyi projeksiyon katmanları
        self.in_proj = nn.Linear(d_model, d_model * 2)
        self.conv1d = nn.Conv1d(d_model, d_model, kernel_size=3, padding=1, groups=d_model)
        
        # Seçici parametreler için doğrusal katmanlar (A, B, C dinamik üretimi)
        self.x_proj = nn.Linear(d_model, state_dim + state_dim + 1)
        self.dt_proj = nn.Linear(1, state_dim)
        
        # Sabit sistem matrisi A (basitleştirilmiş negatif diagonal)
        self.A_log = nn.Parameter(torch.log(torch.arange(1, state_dim + 1, dtype=torch.float32).repeat(d_model, 1)))
        self.out_proj = nn.Linear(d_model, d_model)
        
    def forward(self, x: torch.Tensor):
        # x shape: [Batch, Seq_Len, D_Model]
        batch_size, seq_len, _ = x.shape
        
        # 1. Projeksiyon ve Konvülasyon Adımı
        xz = self.in_proj(x)
        x_in, z = xz.chunk(2, dim=-1)
        
        x_conv = x_in.transpose(1, 2)
        x_conv = self.conv1d(x_conv).transpose(1, 2)
        x_conv = torch.silu(x_conv)
        
        # 2. Seçici Parametre Üretimi (Selective Mechanism)
        # Girdiye bağlı B, C ve Delta üretilir
        x_proj_out = self.x_proj(x_conv)
        delta, B, C = torch.split(x_proj_out, [1, self.state_dim, self.state_dim], dim=-1)
        delta = torch.softplus(delta)
        
        A = -torch.exp(self.A_log) # [D_Model, State_Dim]
        
        # 3. Rekürsif / Tarama Simülasyonu (Basitleştirilmiş Çıkarım Döngüsü)
        hidden_state = torch.zeros(batch_size, self.d_model, self.state_dim, device=x.device)
        outputs = []
        
        for t in range(seq_len):
            xt = x_conv[:, t, :].unsqueeze(-1) # [B, D, 1]
            dt = delta[:, t, :].unsqueeze(-1) # [B, 1, 1] veya benzeri
            Bt = B[:, t, :].unsqueeze(1) # [B, 1, State]
            Ct = C[:, t, :].unsqueeze(1) # [B, 1, State]
            
            # Ayrıklaştırma ve Durum Güncelleme (Euler yaklaşımı)
            dA = torch.exp(A * dt.squeeze(-1))
            dB = dt * Bt * xt
            
            hidden_state = hidden_state * dA.unsqueeze(1) + dB
            y_t = torch.sum(hidden_state * Ct.unsqueeze(1), dim=-1)
            outputs.append(y_t)
            
        y = torch.stack(outputs, dim=1)
        y = y * torch.silu(z)
        return self.out_proj(y)
```

Yukarıdaki kod, bir Mamba modelinin en kritik bileşenleri olan seçici mekanizma (selective mechanism), dinamik parametre üretimi (A, B, C matrisleri) ve durum güncelleme mantığının basitleştirilmiş bir Python/PyTorch implementasyonudur. Kodun ilk bölümünde, girdi verisi 1D Causal Convolution katmanından geçirilerek yerel öznitelikler yakalanır.

İkinci bölümde ise Mamba'nın devrim niteliğindeki 'seçicilik' özelliği simüle edilir: `x_proj` katmanı sayesinde model, her bir token için dinamik olarak Delta, B ve C matrislerini üretir. Döngü içinde (gerçek üretimde bu kısım optimize edilmiş CUDA tarama çekirdekleriyle yapılır), gizli durum (hidden state) her yeni token geldiğinde sabit boyutlu bir bellek havuzunda güncellenir ve Transformer'lardaki O(N^2) KV-Cache maliyeti tamamen ortadan kaldırılır.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Milyonlarca token uzunluğundaki DNA ve genom dizilimi analizleri (Genomics).
- Uç cihazlarda (IoT, Akıllı Telefonlar) çalışan gerçek zamanlı, düşük gecikmeli sesli asistanlar.
- Devasa kod tabanlarının (Code Repositories) tamamını tek seferde bağlama alabilen yazılım geliştirme LLM araçları.
- Yüksek çözünürlüklü video akışlarında uzun süreli temporal (zamansal) tutarlılık ve nesne takibi.

### ⚠️ Ne Zaman Seçilmemeli?
- Geniş ekosistem araçlarına (vLLM, quantizasyon kütüphaneleri, hazır agent harness'ları) acil ihtiyaç duyulan standart metin projeleri.
- Çok küçük veri setleri üzerinde sıfırdan pre-training yapılacak durumlar (Transformer'lar bu senaryoda daha stabildir).
- Karmaşık in-context learning ve few-shot prompt mühendisliğinin kritik olduğu, saf Transformer dikkat ağırlıklarına bağımlı entegrasyonlar.

---

## 🚨 Üretim Ortamı Tuzakları & Çözümleri

- **Tuzak:** Özel CUDA çekirdekleri (Custom CUDA Kernels) eksikliği nedeniyle çıkarım sırasında CPU/GPU bellek transferlerinde darboğaz yaşanması.  
  **Çözüm:** Üretim ortamında resmi Mamba kütüphanelerinin sunduğu optimize edilmiş `causal_conv1d` ve `selective_scan` CUDA çekirdeklerini mutlaka build edin ve kullanın.

- **Tuzak:** Model ağırlıklarının quantizasyonunda (örneğin INT4/INT8) klasik Transformer quantizasyon algoritmalarının doğrudan uygulanması ve doğruluğun çökmesi.  
  **Çözüm:** SSM durum matrislerinin (A ve B) hassasiyet kaybetmesine karşı özel kalibrasyon gerektiren Mamba-spesifik AWQ veya GPTQ quantizasyon stratejilerini tercih edin.

- **Tuzak:** Eğitim sırasında öğrenme oranı (learning rate) patlamaları veya patolojik patikalar nedeniyle gizli durumun (hidden state) NaN değer üretmesi.  
  **Çözüm:** A matrisinin log-parameterizasyonunu (A_log) doğru sınırlandırın ve gradyan kırpma (gradient clipping) eşiklerini katı bir şekilde uygulayın.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** Bir yapay zeka mühendisi, 500.000 tokenlik bir finansal raporu işlemek için model seçimi yapmaktadır. Transformer yerine Mamba (SSM) seçmesinin temel sistemik gerekçesi nedir?

<details>
<summary>💡 Cevabı Gör</summary>

Transformer modelleri bağlam uzadıkça O(N^2) bellek ve hesaplama maliyeti (KV-Cache şişmesi) üretirken, Mamba O(N) doğrusal karmaşıklığı ve sabit boyutlu gizli durumu sayesinde VRAM tüketimini minimumda tutar ve çıkarım gecikmesini (latency) radikal biçimde düşürür.

</details>

**Soru 2:** Klasik SSM modelleri (örneğin S4) ile Mamba arasındaki en kritik mimari fark nedir?

<details>
<summary>💡 Cevabı Gör</summary>

Klasik SSM'ler Lineer Zamanla Değişmeyen (LTI) yapılardır ve matrisleri sabittir; Mamba ise 'Selective' (Seçici) mekanizma kullanarak A, B ve C matrislerini girdiye bağlı olarak dinamik biçimde üretir ve gereksiz bilgileri filtreler.

</details>

**Soru 3:** Mamba modelleri eğitim aşamasında tamamen rekürsif (yinelemeli) mi çalışır? Bu durum GPU kullanımını nasıl etkiler?

<details>
<summary>💡 Cevabı Gör</summary>

Hayır, Mamba eğitim aşamasında rekürsif çalışmaz. Girdiler evrişim (Convolution) ve paralel tarama (Parallel Scan) formuna dönüştürülerek GPU Tensor Core'ları üzerinde tamamen paralelleştirilir, böylece hızlı eğitim sağlanır.

</details>

**Soru 4:** Üretim ortamında Mamba modeli çalıştırırken standart FlashAttention tabanlı bir altyapı kullanılabilir mi? Karşılaşılan ana mühendislik engeli nedir?

<details>
<summary>💡 Cevabı Gör</summary>

Doğrudan kullanılamaz. FlashAttention self-attention matrisleri için tasarlanmıştır; Mamba ise özel donanım duyarlı 'selective scan' CUDA çekirdeklerine ihtiyaç duyar. Bu çekirdekler yüklenmezse modeller çok yavaş çalışır.

</details>

---

## 📚 Derinleşmek İçin Temel Kaynaklar

- **Mamba: Linear-Time Sequence Modeling with Selective State Spaces (Gu & Dao, 2023)** `Makale` — Mamba mimarisinin matematiksel temelini, seçici mekanizmayı ve donanım optimizasyonlarını anlatan orijinal ve çığır açan makale.
- **Official Mamba GitHub Repository (state-spaces/mamba)** `Açık Kaynak Repo` — CUDA çekirdeklerini içeren, üretim düzeyinde implementasyonları ve model ağırlıklarını barındıran resmi kaynak kod deposu.
- **Transformers are SSMs: Generalized Models and Hardware Optimizations** `Dokümantasyon` — Transformer ve SSM ailelerinin matematiksel ortak noktalarını ve sistem mühendisliği trade-off'larını derinlemesine inceler.

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **Selective State Spaces** *(Öğrenme Kuyruğuna Eklendi)*
- **Hardware-Aware Algorithms** *(Öğrenme Kuyruğuna Eklendi)*
- **Linear Attention** *(Öğrenme Kuyruğuna Eklendi)*
- **[KV-Cache Optimization](kv-cache-ve-pagedattention.md)** *(Bilgi Bankasında Mevcut)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
