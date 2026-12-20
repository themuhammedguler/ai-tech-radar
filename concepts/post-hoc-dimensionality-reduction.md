[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=post-hoc-dimensionality-reduction)

# Post-Hoc Dimensionality Reduction

> **Kategori:** `Model Mimarileri` | **Seviye:** `İleri` | **Tarih:** `2026-12-20` | **Kaynak:** 🔥 Günün Trendlerinden Keşfedildi

> 💡 **Tek Cümlede:** Eğitilmiş bir metin gömme (text embedding) modelinin çıktı vektörlerini, modeli yeniden eğitmeden veya fine-tune etmeden düşük boyutlu uzaylara sıkıştıran sonradan işleme mimarisidir.

*Bağlam: Metin gömme (text embedding) vektörlerinin boyutluluğunu sonradan azaltma tekniklerini konu alan ArXiv makalesi ile ilişkilidir.*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Yüksek çözünürlüklü devasa bir RAW fotoğraf arşivini depoladığınızı hayal edin. Her bir fotoğraf 100 megabayt yer kaplıyor ve disk maliyeti ile ağ üzerinden aktarım süresi (Latency) patlıyor. Fotoğrafları yeniden çekmek (yani modeli baştan eğitmek) milyonlarca dolarlık GPU maliyeti demek. Bunun yerine, arşivdeki her fotoğrafı kayıpsız sıkıştırma algoritmalarından geçirerek, orijinal görsel detayların %95'ini koruyan ancak boyutunu 10 kat küçülten optimize bir format üreten akıllı bir dönüştürme filtresi uyguluyorsunuz. 

Yazılım mühendisliği dünyasında bu durum, mikroservis mimarisinde devasa JSON payload'larını Protocol Buffers formatına dönüştürerek ağ bant genişliğini ve bellek (Memory Footprint) maliyetini düşürmeye benzer; ancak burada veri yerine yüksek boyutlu vektör uzayları manipüle edilir.

---

## ⚙️ Derinlemesine Mühendislik Özeti

Post-Hoc Dimensionality Reduction (PHDR), modern Transformer tabanlı embedding modellerinin (örneğin OpenAI text-embedding-3, BGE veya E5) ürettiği 1536 veya 4096 boyutlu yoğun vektörlerin (dense vectors), model ağırlıklarına dokunulmadan daha düşük boyutlara (örneğin 256 veya 512) indirgenmesi sürecidir. Geleneksel yaklaşımlar, eğitimin başından itibaren düşük boyutlu bir mimari tasarlamayı veya modeli veri üzerinde yeniden eğitmeyi (Fine-tuning / Contrastive Learning) zorunlu kılar. Ancak PHDR, önceden eğitilmiş (Pre-trained) bir modelin çıkış katmanına eklenen doğrusal olmayan matris dönüşümleri veya Matryoshka tabanlı kırpma (Matryoshka Representation Learning sonrası post-hoc adaptasyon) teknikleriyle çalışır.

Eğitim ve kurulum aşamasında, büyük bir corpus üzerinden üretilen embedding matrisi üzerinde Principal Component Analysis (PCA), Whitening (Beyazlatma), Matryoshka Slicing veya Eğitilebilir Doğrusal Olmayan Dönüştürücüler (Non-linear Projection Heads) optimize edilir. Bu aşama, yüksek performanslı bir GPU cluster üzerinde bir defaya mahsus koşturulur ve elde edilen ağırlık matrisi (Projection Matrix) disk'e kaydedilir. Çıkarım (Inference) ve çalışma zamanında ise, LLM veya RAG (Retrieval-Augmented Generation) boru hattından (Pipeline) çıkan her ham embedding vektörü, bu hafif ağırlık matrisi ile mat çarpımına (Matrix Multiplication) sokulur.

Bu mimari değişim, sistem düzeyinde dramatik kazanımlar sağlar. Vektör veritabanlarında (Vector Databases Qdrant, Milvus, Pinecone vb.) arama yaparken bellek tüketimi (RAM/VRAM Footprint) doğrusal olarak azalırken, Disk I/O ve Cache Hit oranları optimize edilir. Özellikle MIPS (Maximum Inner Product Search) algoritmalarında, daha düşük boyutlu uzayda yapılan Öklid veya Cosine benzerliği hesaplamaları CPU/GPU üzerindeki FLOPS yükünü azaltarak Throughput değerini yukarı çeker ve Latency'yi milisaniye mertebelerinde düşürür.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

Kurumsal ölçekli RAG sistemlerinde ve milyarlarca vektör barındıran arama motorlarında bellek maliyeti ve ağ bant genişliği en büyük darboğazdır. 1536 boyutlu float32 vektörler milyarlarca ölçekte terabaytlarca RAM tüketir ve vektör veritabanı maliyetlerini patlatır. PHDR, model kalitesinden (Semantic Preservation) neredeyse hiç ödün vermeden depolama maliyetlerini %70'e varan oranlarda düşürür ve arama hızını maksimize eder.

---

## 🧩 Temel Yapı Taşları (Core Components)

### 🔹 Projection Matrix
- **Rolü:** Yüksek boyutlu vektörleri hedef düşük boyuta izdüşüren matematiksel ağırlık matrisi.
- **Detay:** Genellikle SVD (Singular Value Decomposition) veya optimize edilmiş lineer dönüşüm katmanları ile elde edilir; çıkarım anında O(d x k) karmaşıklığıyla anlık çalışır.

### 🔹 Whitening Layer
- **Rolü:** Boyut indirgeme sırasında veri dağılımındaki korelasyonu kırarak varyansı dengeleyen modül.
- **Detay:** Vektör bileşenleri arasındaki istatistiksel bağımlılığı ortadan kaldırarak kosinüs benzerliği ve iç çarpım aramalarının doğruluğunu (Recall@K) korur.

### 🔹 Inference Pipeline Interceptor
- **Rolü:** Model çıkışı ile vektör veritabanı yazma/okuma katmanı arasına giren hafif ara yazılım.
- **Detay:** Embedding API'den ham vektör geldikten hemen sonra asenkron veya senkron olarak matris çarpımını uygular; istemci kodunda değişiklik gerektirmez.

### 🔹 Evaluation & Validation Harness
- **Rolü:** Boyut indirgeme sonrası modelin semantik kayıp oranını ölçen test mekanizması.
- **Detay:** BEIR (Benchmarking Information Retrieval) veya MTEB (Massive Text Embedding Benchmark) veri setleri kullanarak NDCG@10 metriklerini sürekli izler.

---

## 🔄 Adım Adım Çalışma Akışı

1. Büyük bir metin korpusu, orijinal önceden eğitilmiş embedding modeli (örn. 1536-dim) aracılığıyla yüksek boyutlu vektörlere dönüştürülür.
2. Toplanan bu yüksek boyutlu matris üzerinde PHDR optimizasyon algoritması (örn. PCA + Whitening) çalıştırılarak düşük boyutlu (örn. 256-dim) izdüşüm matrisi hesaplanır.
3. Üretilen hafif izdüşüm matrisi, üretim ortamındaki inference servisinin (Hugging Face TGI, vLLM veya özel embedding servisleri) hafızasına yüklenir.
4. Kullanıcıdan gelen sorgu veya döküman parçası orijinal modelden geçerek ham yüksek boyutlu embedding üretir.
5. İnterceptor katmanı, ham vektörü izdüşüm matrisi ile çarparak anında düşük boyutlu hedef vektöre (örn. 256-dim) dönüştürür.
6. Elde edilen sıkıştırılmış vektör, vektör veritabanına indekslenmek veya arama yapılmak üzere gönderilir.

---

## 📐 Mekanik & Matematiksel Sezgi

Matematiksel olarak, yüksek boyutlu uzaylar sıklıkla 'boyutun laneti' (Curse of Dimensionality) muzdariptir ve embedding vektörlerindeki bilgilerin büyük kısmı aslında alt boyutlu doğrusal alt uzaylarda (Low-dimensional subspaces) yoğunlaşmıştır. PHDR, SVD (Singular Value Decomposition) kullanarak bu matrisin en yüksek özdeğerlerine (Eigenvalues) karşılık gelen ana eksenlerini korur ve düşük bilgi taşıyan gürültülü boyutları budar.

Neden işe yarıyor? Çünkü insan dili ve semantik ilişkiler, 4096 boyutun tamamına rastgele yayılmaz; bunun yerine daha dar bir manifold üzerinde kümelenir. PHDR, bu manifoldun geometrisini bozmadan koordinat sistemini yeniden ölçeklendirir ve döndürür, böylece bilgi kaybı minimumda tutulurken bellek ayak izi ciddi oranda küçülür.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  A["Ham Metin Korpusu"] --> B["Pre-trained Embedding Model"]
  B --> C["Yüksek Boyutlu Vektörler (1536-dim)"]
  C --> D["PHDR İzdüşüm Matrisi (Projection)"]
  D --> E["Düşük Boyutlu Vektörler (256-dim)"]
  E --> F{"Vektör Veritabanı Kaydı"}
  F --> G["Optimize Edilmiş MIPS Arama"]
  G --> H["Düşük Latency ve Bellek Tasarrufu"]
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Matryoshka Representation Learning (MRL)** | MRL modelin eğitilmesi aşamasında iç içe geçmiş katman kayıplarıyla optimize edilir; PHDR ise halihazırda eğitilmiş hazır modellere sonradan uygulanır. | Eğer sıfırdan model eğitiyorsanız MRL tercih edilir; ancak elinizde kapalı kaynak veya önceden eğitilmiş sabit bir model varsa PHDR zorunludur. |
| **Product Quantization (PQ)** | PQ vektör bileşenlerini doğrudan Quantize ederek sıkıştırır (vektör arama motoru içinde çalışır); PHDR ise vektörün boyut sayısını matematiksel olarak azaltır. | PQ indeksleme ve arama hızlandırma için veritabanı seviyesindedir, PHDR ise model çıkış katmanında boyut küçültmedir. Birlikte (Pipeline olarak) kullanılabilirler. |
| **Full Model Fine-Tuning** | Modeli yeniden eğitmek devasa GPU maliyeti ve zaman gerektirirken, PHDR sadece matris optimizasyonu ile dakikalar içinde tamamlanır. | Eğer veri dağılımınız çok spesifikse Fine-Tuning; amacınız sadece boyut ve bellek maliyetini düşürmekse PHDR seçilmelidir. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
import numpy as np
from sklearn.decomposition import PCA

class PostHocDimensionalityReducer:
    def __init__(self, target_dim: int = 256):
        self.target_dim = target_dim
        self.pca = PCA(n_components=target_dim, whiten=True)
        self.is_fitted = False

    def fit(self, embeddings: np.ndarray) -> None:
        """
        Eğitilmiş modelden alınan büyük bir veri seti üzerinde PHDR matrisini fit eder.
        embeddings shape: (N_samples, original_dim)
        """
        print(f"Fitting PHDR: {embeddings.shape[1]} -> {self.target_dim} boyut...")
        self.pca.fit(embeddings)
        self.is_fitted = True
        explained_var = np.sum(self.pca.explained_variance_ratio_)
        print(f"Fit tamamlandı. Korunan Varyans Oranı: {explained_var:.4f}")

    def transform(self, embeddings: np.ndarray) -> np.ndarray:
        """
        Çalışma zamanında (Inference) ham vektörleri düşük boyuta indirger.
        """
        if not self.is_fitted:
            raise ValueError("Reducer henüz fit edilmedi!")
        return self.pca.transform(embeddings)

if __name__ == "__main__":
    # Simülasyon: 1000 adet 1536 boyutlu ham embedding üretelim
    np.random.seed(42)
    dummy_embeddings = np.random.randn(1000, 1536)
    
    # PHDR pipeline başlat
    phdr = PostHocDimensionalityReducer(target_dim=256)
    phdr.fit(dummy_embeddings)
    
    # Çalışma zamanı çıkarımı simülasyonu
    incoming_query_vector = np.random.randn(1, 1536)
    reduced_vector = phdr.transform(incoming_query_vector)
    
    print(f"Orijinal Vektör Boyutu: {incoming_query_vector.shape}")
    print(f"İndirgenmiş Vektör Boyutu: {reduced_vector.shape}")
```

Paylaşılan Python kodu, PHDR mimarisinin çekirdeğinde yer alan PCA ve Whitening (Beyazlatma) tabanlı matris izdüşüm mekanizmasını simüle eder. `PostHocDimensionalityReducer` sınıfı, model ağırlıklarına dokunmadan, önceden toplanmış büyük bir embedding matrisi üzerinde `fit` metoduyla dönüşüm katsayılarını öğrenir. Çalışma zamanında ise `transform` metodu, gelen ham yüksek boyutlu vektörleri milisaniyeler içinde hedef düşük boyuta (örneğin 1536'dan 256'ya) indirger.

Kodun mimari açısından en kritik noktası `whiten=True` parametresidir. Beyazlatma adımı, indirgenmiş uzaydaki her bir boyutun varyansını eşitleyerek kosinüs benzerliği hesaplamalarının doğruluğunu maksimize eder. Üretim ortamında bu sınıf, model servis katmanına (Inference Worker) gömülerek istemciye gitmeden veya veritabanına yazılmadan önce vektörleri şeffaf bir şekilde sıkıştırır.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Milyarlarca döküman içeren kurumsal RAG sistemlerinde Vektör Veritabanı RAM maliyetini %75 oranında düşürmek.
- Mobil veya uç cihazlarda (Edge AI) çalışan hafif arama motorlarında bellek ve işlemci kısıtlarını aşmak.
- Ağ üzerinden bulut embedding API'lerine yapılan isteklerde payload boyutunu küçülterek ağ bant genişliği maliyetini optimize etmek.
- Çok dilli (Multilingual) büyük ölçekli semantik arama sistemlerinde indeksleme süresini ve MIPS arama gecikmesini (Latency) azaltmak.

### ⚠️ Ne Zaman Seçilmemeli?
- Modelin ürettiği ham vektörlerdeki her bir bitin veya hassas mikro-desenin kritik olduğu aşırı hassas tıp veya hukuk analitiği projelerinde.
- Veri setiniz çok küçükse ve bellek/disk maliyeti sisteminiz için halihazırda bir darboğaz oluşturmuyorsa.
- Kullandığınız embedding modeli zaten native olarak çok düşük boyutlu (örn. 128-dim) optimize edilmiş çıkışlar veriyorsa.

---

## 🚨 Üretim Ortamı Tuzakları & Çözümleri

- **Tuzak:** Fit aşamasında kullanılan korpusun (Training Corpus) üretim verisi dağılımını (Production Data Distribution) temsil etmemesi.  
  **Çözüm:** PHDR izdüşüm matrisini fit ederken, üretim ortamına gelen gerçek kullanıcı sorgularından ve dökümanlarından oluşan tarafsız ve temsil kabiliyeti yüksek bir örneklem kümesi kullanın.

- **Tuzak:** İndirgeme matris versiyonlarının veritabanındaki mevcut indekslerle senkronize edilmemesi nedeniyle arama sonuçlarının bozulması.  
  **Çözüm:** PHDR matris katsayılarını model artifact'leri gibi version-control (MLflow, DVC) ile yönetin ve her matris güncellemesinde vektör veritabanını yeniden indeksleyin.

- **Tuzak:** Whitening adımının ihmal edilmesi sonucu cosine similarity skorlarında ciddi düşüşler yaşanması.  
  **Çözüm:** Boyut indirgeme yaparken her zaman whitening (beyazlatma) uygulayın veya matrisin ortogonal olmasını sağlayacak optimizasyonlar kullanın.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** 1536 boyutlu bir embedding modelini PHDR ile 256 boyuta düşürdükten sonra vektör veritabanında arama kalitesinde (Recall@10) ani bir düşüş gözlemliyorsunuz. En muhtemel mimari kök neden nedir ve nasıl çözersiniz?

<details>
<summary>💡 Cevabı Gör</summary>

Kök neden, PHDR matrisini eğitirken kullanılan korpusun üretim trafiğindeki veri dağılımını temsil etmemesi veya whitening (beyazlatma) adımının uygulanmamış olmasıdır. Çözüm olarak, üretim verilerinden oluşan yeni bir sample kümesiyle matris yeniden fit edilmeli ve whitening aktif hale getirilmelidir.

</details>

**Soru 2:** Post-Hoc Dimensionality Reduction ile Matryoshka Representation Learning (MRL) arasındaki temel mühendislik farkı nedir?

<details>
<summary>💡 Cevabı Gör</summary>

MRL modelin eğitimi sırasında (Training-time) kayıp fonksiyonuna entegre edilerek geliştirilir; modelin farklı kesitleri (örn. 64, 128, 512) baştan tasarlanır. PHDR ise halihazırda eğitilmiş (Pre-trained) ve değiştirilemeyen kapalı/açık kaynaklı modellere sonradan (Post-hoc) dışarıdan bir matris dönüşümü uygulanarak entegre edilir.

</details>

**Soru 3:** Yüksek performanslı bir inference servis mimarisinde, PHDR hesaplamasını nerede konumlandırmak en mantıklıdır ve neden?

<details>
<summary>💡 Cevabı Gör</summary>

PHDR hesaplaması, modelin ham çıkış verdiği inference worker içerisinde, istemciye yanıt dönülmeden veya vektör veritabanına yazılmadan hemen önce (Inference Interceptor katmanında) konumlandırılmalıdır. Bu sayede ağ üzerinden taşınan payload boyutu ve veritabanı bellek tüketimi minimumda tutulur.

</details>

**Soru 4:** PHDR uygularken hedef boyut seçimini (target_dim) yaparken hangi performans metriklerini dikkate almalısınız?

<details>
<summary>💡 Cevabı Gör</summary>

Hedef boyut seçilirken bir trade-off yapılır: Bir yandan 'Explained Variance Ratio' (Açıklanan Varyans Oranı) %90-95 üzerinde tutulmalı, diğer yandan vektör veritabanındaki arama gecikmesi (Latency) ve bellek kazancı test edilerek optimal nokta (genellikle orijinal boyutun 1/4'ü ila 1/8'i) belirlenmelidir.

</details>

---

## 📚 Derinleşmek İçin Temel Kaynaklar

- **Post-Hoc Dimensionality Reduction for Dense Passages Retrieval ArXiv Paper** `Makale` — Metin gömme vektörlerinin sonradan nasıl güvenle sıkıştırılabileceğini matematiksel temelleriyle anlatan öncü akademik çalışmadır.
- **MTEB: Massive Text Embedding Benchmark GitHub Repository** `Açık Kaynak Repo` — Boyut indirgeme sonrası embedding modellerinin semantik başarımını test etmek için endüstri standardı kıyaslama framework'üdür.
- **Qdrant Vector Database Quantization Documentation** `Dokümantasyon` — Vektör sıkıştırma ve boyut indirgeme tekniklerinin veritabanı indeksleme ile nasıl entegre edildiğini gösteren pratik bir kılavuzdur.

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **Matryoshka Representation Learning** *(Öğrenme Kuyruğuna Eklendi)*
- **Product Quantization** *(Öğrenme Kuyruğuna Eklendi)*
- **Vector Database Indexing** *(Öğrenme Kuyruğuna Eklendi)*
- **Contrastive Learning** *(Öğrenme Kuyruğuna Eklendi)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
