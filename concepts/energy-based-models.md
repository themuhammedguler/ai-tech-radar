[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/)

# Energy-Based Models (EBM)

> **Kategori:** `Model Mimarileri` | **Seviye:** `İleri` | **Tarih:** `2026-12-06` | **Kaynak:** 🧭 AI Mühendislik Müfredatı

> 💡 **Tek Cümlede:** Girdiler ve çıktılar arasındaki uyumluluğu skaler bir 'enerji' değeriyle ölçen ve en düşük enerjili (en uyumlu) durumu bulmayı hedefleyen esnek bir AI mimarisi.

*Bağlam: Öncelikli AI Öğrenme Kuyruğu*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Vadi ve dağlardan oluşan bir topoğrafya düşünün. Topu dağın tepesinden bıraktığınızda doğal olarak en alttaki çukura (minimum enerji noktasına) yuvarlanır. Geleneksel modeller (örn. Autoregressive) bir sonraki adımı adım adım tahmin etmeye çalışırken (bir yol tarifi gibi), EBM tüm haritadaki çukurları tanımlayan bir 'yükseklik haritası' (Energy Function) oluşturur. Sistem, mantıklı ve uyumlu durumları vadinin en derin noktası (düşük enerji), mantıksız durumları ise dağ zirveleri (yüksek enerji) olarak temsil eder.

---

## ⚙️ Nasıl Çalışır? (Mühendislik Özeti)

Energy-Based Models (EBM), verilerin olasılık dağılımını doğrudan normalize ederek tahmin etmek yerine (Softmax veya partition function zorunluluğu olmadan), girdi x ve çıktı y çiftine skaler bir enerji değeri E(x, y) atayan bir yaklaşımı benimser. Amacımız, doğru veya uyumlu (x, y) ikilileri için düşük enerji, uyumsuz ikililer için yüksek enerji üreten bir Energy Function eğitmektir. Bu sayede model, olasılıkların toplamını 1'e eşitlemeye çalışan ve yüksek boyutlu uzaylarda hesaplanması imkansız olan Partition Function (intractable normalization constant) yükünden kurtulur.

Inference sırasında, verilen bir x girdisi için enerjiyi E(x, y) minimize eden en uygun y çıktısı aranır. Bu optimizasyon genellikle gradient-based arama yöntemleri (örneğin Langevin Dynamics veya gradient descent) ile gerçekleştirilir. Eğitim aşamasında ise doğru veri noktalarının enerjisi düşürülürken ('pull down'), yanlış veya gürültülü noktaların enerjisi yükseltilir ('push up'). Bu işlem sıklıkla Contrastive Divergence veya Score Matching gibi tekniklerle yapılır.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

Geleneksel Autoregressive ve Probabilistic modeller, karmaşık ve çok modlu (multimodal) bağımlılıkları ifade ederken normalized probability zorunluluğu yüzünden esneklik kaybeder. EBM, normalizasyon kısıtlamasını ortadan kaldırarak hem daha güçlü bir temsil kabiliyeti sunar hem de tek bir girdiye karşılık birden fazla geçerli çözümün olduğu belirsizlik durumlarını doğal bir şekilde modelleyebilir.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart LR
  A["Girdi (x)"] --> C["Energy Function E(x, y)"]
  B["Aday Çıktı (y)"] --> C
  C --> D["Enerji Skoru"]
  D --> E{"Enerji Düşük mü?"}
  E -- "Hayır (Yüksek Enerji)" --> F["Langevin Dynamics / Gradient Descent"]
  F --> B
  E -- "Evet (Minimum Enerji)" --> G["Kabul Edilen Çıktı (y*)"]
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Autoregressive Models (LLM'ler)** | Autoregressive modeller sıradaki token'ın olasılık dağılımını adım adım (sol-sağ) hesaplarken, EBM tüm verinin bütünsel uyumluluğunu tek bir Energy Function ile değerlendirir. | Sıralı metin ve kod üretimi için Autoregressive; karmaşık kısıtlamalara dayalı, çok yönlü bağımlılıklar içeren veri yapıları için EBM seçilmelidir. |
| **Diffusion Models** | Diffusion modelleri veriye kademeli gürültü ekleyip denoise ederek örnek türetir; EBM ise doğrudan enerji yüzeyini tanımlar (Diffusion aslında Score-based EBM'lerin özel bir türevidir). | Görsel ve video üretimi için hazır ekosistemi sebebiyle Diffusion; teorik esneklik ve kısıt tabanlı optimizasyon problemleri için EBM tercih edilir. |

---

## 💻 Nasıl Yapılır? (Pratik Örnek)

```python
import torch
import torch.nn as nn

class SimpleEBM(nn.Module):
    def __init__(self, input_dim):
        super().__init__()
        self.energy_net = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.SiLU(),
            nn.Linear(128, 1)  # Skaler Enerji Skoru üretir
        )
        
    def forward(self, x):
        return self.energy_net(x)

# Model ve rastgele bir aday girdi oluşturulur
model = SimpleEBM(input_dim=2)
x_sample = torch.randn(1, 2, requires_grad=True)
optimizer = torch.optim.SGD([x_sample], lr=0.1)

# Inference: Enerjiyi minimize eden girdiyi arama (Langevin-like optimization loop)
for step in range(10):
    optimizer.zero_grad()
    energy = model(x_sample)
    energy.backward()
    optimizer.step()  # Girdiyi düşük enerji yönünde güncelle
    x_sample.data += torch.randn_like(x_sample) * 0.01  # Stochastic noise ekle

print(f"Optimized Input Energy: {model(x_sample).item():.4f}")
```

Bu PyTorch örneği, verilen bir girdi için tek bir skaler enerji değeri ureten basit bir Energy-Based Model tanımlar. Inference sürecinde model ağırlıkları sabit tutulurken, `x_sample` verisi gradient descent ve rastgele gürültü ekleme adımlarıyla (Langevin Dynamics benzeri) enerjiyi minimize edecek şekilde iteratif olarak güncellenir.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Fiziksel simülasyonlar ve moleküler yapı konfigürasyonlarının kararlılık ve enerji analizi
- Görüntü restorasyonu, gürültü temizleme (denoising) ve inpainting işlemleri
- Otonom araçlarda karmaşık yol durumları için güvenli yörünge (trajectory) ve hareket planlaması

### ⚠️ Ne Zaman Seçilmemeli?
- Gerçek zamanlı düşük gecikmeli (low-latency) metin üretimi (Inference adımı iteratif gradient güncellemeleri gerektirdiği için yavaştır)
- Standart sınıflandırma problemleri (Klasik Cross-Entropy kaybı kullanan feed-forward modeller çok daha hızlı ve basittir)

---

## 🧪 Kendini Test Et (Aktif Hatırlama)

**Soru 1:** EBM mimarilerinde neden klasik Softmax gibi normalizasyon katmanları (Partition Function) hesaplanmaz?

<details>
<summary>💡 Cevabı Gör</summary>

Çünkü olası tüm durumlar üzerinden toplam alan Partition Function (Z) hesabı yüksek boyutlu uzaylarda imkansızdır (intractable). EBM normalizasyon yapmadan doğrudan enerji farklarını optimize eder.

</details>

**Soru 2:** EBM ile eğitilmiş bir modelde inference (tahmin) adımı geleneksel bir feed-forward modelden nasıl farklıdır?

<details>
<summary>💡 Cevabı Gör</summary>

Feed-forward modeller tek bir forward pass ile çıktıyı doğrudan verirken, EBM inference aşamasında enerjiyi minimize etmek için türev alarak çıktıyı/girdiyi iteratif güncelleyen bir optimizasyon döngüsü (örn. Langevin Dynamics) çalıştırır.

</details>

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **Contrastive Divergence** *(Öğrenme Kuyruğuna Eklendi)*
- **Langevin Dynamics** *(Öğrenme Kuyruğuna Eklendi)*
- **Score-Based Generative Models** *(Öğrenme Kuyruğuna Eklendi)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Pratik AI Mühendisi seviyesinde üretilmiştir.*
