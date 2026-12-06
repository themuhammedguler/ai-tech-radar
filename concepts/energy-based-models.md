[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=energy-based-models)

# Energy-Based Models (EBM)

> **Kategori:** `Model Mimarileri` | **Seviye:** `İleri` | **Tarih:** `2026-12-06` | **Kaynak:** 🎯 Özel İstek ('Bunu Öğret')

> 💡 **Tek Cümlede:** Energy-Based Models, olası her yapılandırmaya veya çıktısına olasılık dağılımı yerine bir 'enerji skoru' atayarak karmaşık veri dağılımlarını modelleyen esnek bir makine öğrenimi mimarisidir.

*Bağlam: Kullanıcı isteği ('Bunu Öğret')*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Yazılım mimarisinde bir API Gateway ve rate-limiter sistemi tasarladığınızı hayal edin. Gelen milyonlarca farklı HTTP istek kombinasyonundan bazıları sistem için son derece 'stabil ve güvenli' iken (düşük enerji), bazıları ise sunucuyu çökertebilecek 'tehlikeli ve anormal' isteklerdir (yüksek enerji). Klasik bir sınıflandırıcı her isteğe kesin bir etiket yapıştırmaya çalışırken, Energy-Based Models (EBM) sisteme gelen her isteğin ne kadar 'zorlanma' yarattığını gösteren bir skaler enerji haritası çıkarır. Sistem, doğası gereği düşük enerjili (uyumlu) durumları kabul eder, yüksek enerjili (anormal) durumları ise bir potansiyel duvarına çarpmış gibi reddeder veya optimize ederek düzeltir.

---

## ⚙️ Derinlemesine Mühendislik Özeti

Energy-Based Models (EBM), verilerin olasılıksal dağılımını normalize etmek zorunda kalmadan doğrudan bir enerji fonksiyonu $E(x; \theta)$ üzerinden öğrenen esnek bir framework'tür. Geleneksel üretken modeller (Generative Models), toplam olasılığın 1'e eşit olmasını zorunlu kılan ve hesaplanması imkansıza yakın olan normalize edici bir sabit (Partition Function / Z) hesaplamak zorundadır. EBM'ler ise bu matematiksel zorunluluğu ortadan kaldırarak, veriye düşük enerji (yüksek olasılık), verimsiz ya da sahte verilere ise yüksek enerji (düşük olasılık) atayan parametrik bir fonksiyon optimizasyonuna odaklanır.

Eğitim (Training) aşamasında EBM'ler genellikle Contrastive Divergence veya Maximum Likelihood Estimation gibi yöntemlerle eğitilir; bu süreçte gerçek verilere ait enerjiler düşürülürken, modelin kendi ürettiği (Markov Chain Monte Carlo veya Langevin Dinamiği ile örneklenen) 'hayali' bozuk verilerin enerjisi yükseltilir. Çıkarım (Inference) aşaması ise ikiye ayrılır: Doğrudan ayırt edici (discriminative) görevlerde enerji skoru doğrudan kullanılırken, üretken (generative) görevlerde girdi verisi veya gürültü, enerji fonksiyonunun gradyanları (Gradient Descent / Langevin Sampling) aracılığıyla minimum enerji durumuna doğru 'iteratif olarak' evcilleştirilir.

Bu mimari, özellikle yüksek boyutlu, karmaşık ve çok modlu (multimodal) veri uzaylarında (görsel üretimi, anomali tespiti, moleküler yapı tahmini) olağanüstü esneklik sağlar. Ancak çıkarım sırasında iteratif optimizasyon (Langevin adımları) gerektirmesi, geleneksel ileri beslemeli (feed-forward) modellere kıyasla Inference Latency maliyetini ciddi oranda artırır. Bu nedenle sistem mühendisleri için throughput ve latency dengesini kurmak kritik bir mühendislik problemidir.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

Geleneksel derin öğrenme mimarileri (özellikle Softmax tabanlı sınıflandırıcılar ve normalize edilmiş üretken modeller), kapalı formlu olasılık dağılımı hesaplama zorunluluğu nedeniyle esnekliklerinden ödün verirler. EBM, normalizasyon kısıtından bağımsız çalışma yeteneği sayesinde, karmaşık kısıt optimizasyonlarını, çoklu doğru cevapların bulunduğu senaryoları ve gürültülü veriden temiz veri üretme süreçlerini tek bir çatı altında birleştirerek yapay zeka mühendisliğinde yeni nesil bir esneklik katmanı sunar.

---

## 🧩 Temel Yapı Taşları (Core Components)

### 🔹 Energy Function
- **Rolü:** Girdi veri noktasına skaler bir uyumsuzluk skoru atayan parametrik fonksiyon.
- **Detay:** Genellikle bir derin sinir ağı (MLP, CNN veya Transformer) olarak tasarlanır ve girdiyi tek bir reel sayıya (enerji değerine) indirger. Düşük değerler verinin veri kümesine ait olma olasılığını, yüksek değerler ise anomaliliğini temsil eder.

### 🔹 Partition Function (Z)
- **Rolü:** Tüm olası veri uzayı üzerindeki enerji integralinin normalizasyon sabiti.
- **Detay:** Teoride olasılık hesaplamak için gereklidir ancak yüksek boyutlu uzaylarda hesaplanması imkansızdır. EBM'lerin en büyük mimari avantajı, eğitim ve çıkarım süreçlerinin çoğunda bu $Z$ değerini hesaplama zorunluluğunu baypas etmesidir.

### 🔹 Langevin Dynamics Sampler
- **Rolü:** Enerji fonksiyonunun gradyanlarını kullanarak yüksek enerjili alanlardan düşük enerjili alanlara örnek üreten mekanizma.
- **Detay:** Modelin kendi ürettiği 'hayali' negatif örnekleri (hallucinations/negatives) bulmak için kullanılır. Rastgele gürültüye enerji fonksiyonunun türevine göre adım attırılarak gerçekçi veri örnekleri sentetize edilir.

### 🔹 Contrastive Loss / Divergence
- **Rolü:** Gerçek verilerin enerjisini minimize, üretilen sahte verilerin enerjisini maksimize eden kayıp fonksiyonu.
- **Detay:** Modelin ezberlemesini önleyen ve enerji yüzeyini doğru şekillendiren temel optimizasyon motorudur. Pozitif örnekler ile modelin kendi ürettiği negatif örnekler arasındaki enerji farkını optimize eder.

---

## 🔄 Adım Adım Çalışma Akışı

1. Adım 1: Gerçek dünya veri kümesinden bir batch veri noktası (x) sisteme beslenir.
2. Adım 2: Energy Function, bu gerçek veriler için enerji skorlarını hesaplar (Hedef: Bu skorları minimuma indirmek).
3. Adım 3: Aynı anda, Langevin Dynamics veya MCMC sampler kullanılarak rastgele gürültüden yola çıkıp modelin enerji yüzeyindeki yerel minimumlar taranarak sahte/negatif örnekler (x_hat) üretilir.
4. Adım 4: Enerji fonksiyonu bu sahte örnekler için de enerji skorları hesaplar (Hedef: Bu skorları maksimuma çıkarmak).
5. Adım 5: Contrastive Loss türetilerek gerçek verinin enerjisi düşürülürken sahte verinin enerjisi yükseltilir.
6. Adım 6: Optimizasyon algoritması (Adam vb.) ile model ağırlıkları (theta) güncellenir.
7. Adım 7: Çıkarım (Inference) aşamasında yeni bir girdi geldiğinde, doğrudan enerji skoru okunur veya anomali/üretim için enerji gradyanı üzerinden optimizasyon çalıştırılır.

---

## 📐 Mekanik & Matematiksel Sezgi

EBM'lerin temel sezgisi, fizik dünyasındaki termodinamik sistemlere dayanır. Doğadaki sistemler her zaman potansiyel enerjinin en düşük olduğu kararlı durumlara (minimum enerji konfigürasyonuna) gelmek ister. Makine öğreniminde EBM, veri uzayını bir coğrafi arazi (Energy Landscape) olarak modellenir; dağlar (yüksek enerji) imkansız veya anormal durumları, vadiler (düşük enerji) ise geçerli ve anlamlı veri kümelerini temsil eder.

Matematiksel olarak olasılık $p(x) \propto \exp(-E(x))$ olarak tanımlanır. Buradaki üstel (exponential) yapı, enerjideki küçük bir doğrusal artışın olasılıkta üstel bir düşüş yaratmasını sağlar. Model eğitimi, doğru verilerin olduğu koordinatlara 'çukurlar' kazmak, yanlış verilerin olduğu yerleri ise 'tepeler' haline getirmekten ibarettir.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  A["Girdi Verisi (x)"] --> B["Energy Function E(x; theta)"]
  C["Langevin Sampler (Gürültü)"] --> D["Sahte Örnek Üretimi (x_hat)"]
  D --> B
  B --> E["Enerji Skoru Hesaplama"]
  E --> F{"Eğitim mi Çıkarım mı?"}
  F -- "Eğitim" --> G["Contrastive Loss Optimizasyonu"]
  G --> H["Ağırlık Güncellemesi (theta)"]
  F -- "Çıkarım" --> I["Anomali Tespiti veya Optimizasyon Doğrulama"]
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Generative Adversarial Networks (GAN)** | GAN'ler iki ağın (Generator ve Discriminator) rekabetçi bir sıfır toplamlı oyun oynamasına dayanır; EBM ise tek bir enerji fonksiyonu üzerinden optimize edilir ve örnekleme için gradyan tabanlı dinamikler kullanır. | Kararsız eğitim dinamiklerinden (mode collapse) kaçınmak ve enerji yüzeyini doğrudan kontrol etmek istiyorsanız EBM, saf görsel sentez kalitesinde hız öncelikliyse GAN tercih edilebilir. |
| **Standard Softmax Classifiers** | Softmax kapalı bir sınırlı sınıf havuzuna olasılık dağıtır ve normalize edilmiştir; EBM ise açık uçlu veri uzaylarında normalizasyon zorunluluğu olmadan enerji skoru üretir. | Sabit etiketli sınıflandırma için Softmax yeterliyken, açık uçlu anomali tespiti, çok modlu çıktılar ve kısıtlı optimizasyonlar için EBM gereklidir. |
| **Diffusion Models** | Diffusion modelleri gürültüyü adım adım temizleyen özel bir EBM alt sınıfı olarak görülebilir; ancak tipik diffusion modelleri sabit bir gürültü programına bağlıdır, genel EBM'ler ise doğrudan serbest enerji yüzeyi optimizasyonu sağlar. | Son teknoloji görsel/veri sentezi için günümüzde Diffusion modelleri daha stabilize olsa da, teorik esneklik ve farklı veri modalitelerini birleştirmek için genel EBM yaklaşımları güçlüdür. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
import torch
import torch.nn as nn
import torch.optim as optim

class SimpleEnergyModel(nn.Module):
    def __init__(self, input_dim):
        super(SimpleEnergyModel, self).__init__()
        self.network = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.SiLU(),
            nn.Linear(64, 32),
            nn.SiLU(),
            nn.Linear(32, 1) # Çıktı skaler bir enerji değeridir
        );

    def forward(self, x):
        return self.network(x)

def langevin_sampler(model, n_samples, input_dim, steps=20, step_size=0.1):
    # MCMC Langevin dinamikleri ile sahte negatif örnekler üretme
    model.eval()
    x = torch.randn(n_samples, input_dim, requires_grad=True)
    for _ in range(steps):
        energy = model(x).sum()
        energy.backward()
        with torch.no_grad():
            noise = torch.randn_like(x) * 0.005
            x.data = x.data - 0.5 * step_size * x.grad + noise
            x.grad.zero_()
    return x.detach()

# Model ve Optimizasyon Hazırlığı
input_dim = 10
model = SimpleEnergyModel(input_dim)
optimizer = optim.Adam(model.parameters(), lr=1e-3);

# Eğitim Döngüsü Simülasyonu (Contrastive Divergence)
model.train()
for epoch in range(5):
    optimizer.zero_grad()
    
    # Gerçek veri simülasyonu (Düşük enerji alması beklenir)
    real_data = torch.randn(32, input_dim) * 0.5 + 1.0 
    
    # Modelin kendi ürettiği negatif örnekler (Yüksek enerji alması beklenir)
    fake_data = langevin_sampler(model, 32, input_dim)
    
    # Enerji hesapları
    energy_real = model(real_data)
    energy_fake = model(fake_data)
    
    # Contrastive Loss: Gerçek verinin enerjisini düşür, sahte verininkini yükselt
    loss = energy_real.mean() - energy_fake.mean()
    
    loss.backward()
    optimizer.step()
    print(f"Epoch {epoch+1} | Loss: {loss.item():.4f}")
```

Yukarıdaki kod, PyTorch kullanarak temel bir Energy-Based Model mimarisinin ve Contrastive Divergence eğitim döngüsünün iskeletini göstermektedir. `SimpleEnergyModel` sınıfı, girdileri alıp onları skaler bir enerji değerine dönüştüren çok katmanlı algılayıcı tabanlı bir enerji fonksiyonudur.

`langevin_sampler` fonksiyonu ise EBM mimarilerinin kalbidir: Modelin kendi yarattığı yüksek enerjili 'hayali' örnekleri bulmak için rastgele gürültü vektörlerine enerji fonksiyonunun gradyanları yönünde iteratif adımlar attırır. Eğitim döngüsünde, gerçek verilerin enerjisi minimize edilirken bu sampler ile üretilen sahte verilerin enerjisi maksimize edilir; bu da modelin veri dağılımının sınırlarını öğrenmesini sağlar.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Endüstriyel IoT sistemlerinde karmaşık zaman serisi verilerinde sıfır-gün (zero-day) anomali tespiti.
- Biyoinformatik alanında protein katlanması ve moleküler konformasyon enerjisi optimizasyonu.
- Çoklu doğru cevabın olabildiği karmaşık robotik kontrol ve ters kinematik (inverse kinematics) planlama.
- Görsel üretim sistemlerinde metin koşullu görüntü sentezi ve gürültü temizleme (denoising) görevleri.

### ⚠️ Ne Zaman Seçilmemeli?
- Ultra düşük gecikme (sub-millisecond inference latency) gerektiren yüksek frekanslı finansal işlem sistemleri (iteratif MCMC adımları nedeniyle yavaştır).
- Veri boyutunun ve karmaşıklığının çok düşük olduğu, basit bir lojistik regresyon veya lineer sınıflandırıcının yettiği senaryolar.
- Eğitim verisinin son derece gürültülü olduğu ve modelin sahte negatif örnekleri örneklerken (sampling) kararsızlığa düştüğü durumlar.

---

## 🚨 Üretim Ortamı Tuzakları & Çözümleri

- **Tuzak:** MCMC / Langevin Sampler patlaması veya çökmesi (Sampling Divergence).  
  **Çözüm:** Sampler adımları sırasında gradyan klipleme (gradient clipping) uygulayın ve Replay Buffer kullanarak geçmiş adımlardaki kararlı negatif örnekleri önbellekten besleyin.

- **Tuzak:** Eğitim sırasında Energy Landscape'in düzleşmesi ve modelin çökmesi (Energy Collapse).  
  **Çözüm:** Regularizasyon teknikleri (örn. L2 weight decay, spectral normalization) kullanarak enerji fonksiyonunun türevlerinin aşırı büyümesini veya sıfırlanmasını engelleyin.

- **Tuzak:** Çıkarım (Inference) aşamasında iteratif optimizasyonun sistem kaynaklarını tüketmesi.  
  **Çözüm:** Üretim ortamında ham MCMC yerine amortized inference modelleri (enerji fonksiyonunu doğrudan tek adımda tahmin eden yan ağlar) ile hibrit mimariler kurun.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** EBM eğitiminde Partition Function (Z) neden doğrudan hesaplanamaz ve bu sorun mühendislikte nasıl aşılır?

<details>
<summary>💡 Cevabı Gör</summary>

Partition Function, tüm olası yüksek boyutlu veri uzayı üzerinden entegrasyon gerektirdiği için hesaplanması imkansızdır. EBM'ler, Contrastive Divergence ve gradyan tabanlı loss fonksiyonları kullanarak doğrudan normalizasyon sabitine ihtiyaç duymadan sadece enerji farklarını optimize ederek bu sorunu aşar.

</details>

**Soru 2:** Bir EBM çıkarım aşamasında anomali tespiti için çalıştırıldığında neden yüksek latency sorunu yaratabilir?

<details>
<summary>💡 Cevabı Gör</summary>

Çünkü üretken veya optimize edici çıkarım senaryolarında model, tek bir ileri besleme (forward pass) yapmak yerine, enerji fonksiyonunun minimumunu bulmak için iteratif Langevin Dynamics veya MCMC adımları çalıştırmak zorundadır.

</details>

**Soru 3:** EBM eğitiminde 'Replay Buffer' kullanmak hangi kritik mühendislik problemini çözer?

<details>
<summary>💡 Cevabı Gör</summary>

Her eğitim adımında sıfırdan Langevin örneklemesi yapmak son derece maliyetlidir ve kararsızdır. Replay Buffer, geçmişte üretilmiş geçerli negatif örnekleri saklayarak örnekleme maliyetini düşürür ve eğitim kararlılığını artırır.

</details>

**Soru 4:** EBM ile GAN arasındaki en temel mimari fark nedir?

<details>
<summary>💡 Cevabı Gör</summary>

GAN, iki ağın rekabet ettiği (Generator vs Discriminator) ve adversarial bir denge arayan yapıdadır; EBM ise tek bir enerji fonksiyonu üzerinden tüm veri uzayını skaler bir enerji yüzeyi olarak modeller.

</details>

---

## 📚 Derinleşmek İçin Temel Kaynaklar

- **A Tutorial on Energy-Based Learning (Yann LeCun et al.)** `Makale` — EBM alanının öncülerinden biri tarafından yazılmış, kavramın matematiksel temellerini ve felsefesini anlatan en kapsamlı temel kaynaktır.
- **Implicit Generation and Generalization in Energy-Based Models (Du & Mordatch)** `Makale` — Modern derin öğrenme dünyasında EBM'lerin ölçeklenebilirliği ve Langevin MCMC örnekleme kalitesi üzerine çığır açan bir çalışmadır.
- **JEM: Your Classifier is Secretly an Energy Based Model** `Açık Kaynak Repo` — Standart bir sınıflandırıcının aynı zamanda nasıl bir EBM olarak eğitilebileceğini gösteren pratik ve popüler bir açık kaynak referans uygulamasıdır.

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **Contrastive Divergence** *(Öğrenme Kuyruğuna Eklendi)*
- **Langevin Dynamics** *(Öğrenme Kuyruğuna Eklendi)*
- **Diffusion Models** *(Öğrenme Kuyruğuna Eklendi)*
- **Score-Based Generative Models** *(Öğrenme Kuyruğuna Eklendi)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
