[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=kv-cache-ve-pagedattention)

# KV-Cache ve PagedAttention

> **Kategori:** `Inference & Sistem` | **Seviye:** `İleri` | **Tarih:** `2026-12-06` | **Kaynak:** 🧭 AI Mühendislik Müfredatı

> 💡 **Tek Cümlede:** Transformer tabanlı LLM'lerde çıkarım hızını artıran Key-Value önbellekleme mekanizması ile bellek fragmentasyonunu sıfırlayan PagedAttention sisteminin uçtan uca mimarisi.

*Bağlam: AI Bilgi Haritası Kuyruğu*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Yazılım dünyasındaki veritabanı bağlantı havuzu (connection pool) veya bellek yönetimindeki sayfalama (virtual memory paging) mekanizmasını hayal edin. Geleneksel bir LLM çıkarımında, her kullanıcı oturumu için GPU belleğinde devasa ve ardışık (contiguous) bir blok rezerve edilir; bu, tıpkı 10 GB'lık boş bir dosya için diskte yan yana yer aramak gibidir. En ufak bir eklemede yer kalmaz ve disk/bellek şişer (external fragmentation). 

İşte PagedAttention, işletim sistemlerinin işletim sistemi bellek yönetiminde (Virtual Memory & Paging) yüzyıllardır kullandığı sayfalama mantığını GPU VRAM'ine getirir. Belleği sabit boyutlu küçük sayfalara (örneğin 16 tokenlik bloklar) böler. Böylece mantıksal olarak arka arkaya gelen KV-değerleri, fiziksel VRAM'de dağınık halde bulunabilir ancak sayfa tablosu (page table) sayesinde CPU veya GPU bunları kusursuz bir şekilde haritalandırır. Artık bellek israfı ve fragmentasyon ortadan kalkar.

---

## ⚙️ Derinlemesine Mühendislik Özeti

Transformer tabanlı Large Language Models (LLM) mimarisinde, auto-regressive (otoregresif) üretim sırasında her yeni token üretildiğinde, geçmişteki tüm token'ların Key (K) ve Value (V) vektörleri yeniden hesaplanmak zorundadır. Eğer bu KV değerleri önbelleğe alınmazsa (KV-Cache), her adımda O(N^2) karmaşıklığıyla tüm matris çarpımları tekrarlanır. KV-Cache, geçmiş token'ların K ve V matrislerini bellekte tutarak bu maliyeti O(1)'e indirir. Ancak bu durum, çıkarım (inference) aşamasında devasa bir bellek tüketimine ve GPU VRAM darboğazına yol açar.

Geleneksel sistemlerde, her istek için maksimum olası bağlam uzunluğuna (örneğin 4K veya 32K token) göre statik bellek tahsisi (static memory allocation) yapılır. Gerçekte üretilen token sayısı bu sınırın çok altında kalsa bile o alan rezerve edilmiş kalır ve bu da bellek kapasitesinin %60 ila %80'inin boşa gitmesine (internal ve external fragmentation) neden olur. PagedAttention, vLLM gibi modern inference motorlarının temelini oluşturarak bu sorunu çözer. KV-Cache verilerini fiziksel olarak bitişik olmayan 'bloklara' veya 'sayfalara' böler.

Çalışma zamanında (runtime), her istek için dinamik bir sayfa tablosu (block table) tutulur. Model yeni bir token ürettiğinde, fiziksel VRAM'de boş olan herhangi bir sayfa tahsis edilir ve blok tablosuna eklenir. Bu sayede beam search, parallel sampling veya multi-tenant sunucu senaryolarında bellek paylaşımı (memory sharing) son derece kolaylaşır. Örneğin, aynı sistem promptunu paylaşan 100 farklı kullanıcı isteği, fiziksel bellekte aynı KV-Cache sayfalarını okuma amaçlı (Copy-on-Write mantığıyla) paylaşabilir; bu da VRAM tüketimini dramatik ölçüde düşürür ve throughput (iş hacmi) değerlerini katlar.

Eğitim (training) aşamasında backpropagation ve gradyan güncellemeleri için devasa batch'ler ve tam matris paralel mimarileri kullanılırken, çıkarım (inference) aşamasında odak noktası tamamen gecikme (latency) ve bellek bant genişliğidir (memory bandwidth). KV-Cache ve PagedAttention, GPU bellek bant genişliği darboğazını (memory-bound problem) aşmak için geliştirilmiş en kritik sistem optimizasyonudur.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

Üretim ortamında (production) LLM sunucularının maliyetini belirleyen en temel faktör, aynı anda hizmet verilebilen eşzamanlı kullanıcı (concurrent request) sayısı ve donanım (GPU) maliyetidir. Bellek fragmentasyonu ve statik KV-Cache tahsisi yüzünden GPU'lar kapasitelerinin çok altında çalışır. PagedAttention, bellek kullanım verimliliğini %96'lara çıkararak sunucu maliyetlerini 2 ila 4 kat azaltır ve yüksek trafikli kurumsal uygulamaların gecikme sürelerini (Time-to-First-Token ve Inter-Token Latency) kabul edilebilir seviyelerde tutar.

---

## 🧩 Temel Yapı Taşları (Core Components)

### 🔹 KV-Cache (Key-Value Cache)
- **Rolü:** Geçmiş token'ların dikkat mekanizması matrislerini saklayarak tekrar hesaplamayı önler.
- **Detay:** Attention katmanlarındaki K ve V matrislerini her adımda baştan hesaplamak yerine saklar, böylece otoregresif üretimde hesaplama maliyetini doğrusal seviyede tutar.

### 🔹 Block / Page Manager
- **Rolü:** VRAM üzerindeki sabit boyutlu bellek bloklarının tahsisini ve serbest bırakılmasını yönetir.
- **Detay:** İşletim sistemlerindeki sanal bellek yöneticisine benzer şekilde çalışarak GPU belleğini sabit boyutlu (örn. 16 tokenlik) fiziksel bloklara böler ve dinamik yönetim sağlar.

### 🔹 Logical-to-Physical Block Table
- **Rolü:** Her isteğin mantıksal token sırasını fiziksel VRAM blok adresleriyle eşleştirir.
- **Detay:** Modelin mantıksal olarak ardışık gördüğü bağlam pencerelerini, fiziksel bellekte dağınık bulunan sayfa adresleriyle bağlayan yönlendirme tablosudur.

### 🔹 Memory Sharing & Copy-on-Write
- **Rolü:** Aynı başlangıç promptunu paylaşan oturumların aynı KV bloklarına işaret etmesini sağlar.
- **Detay:** Parallel sampling veya system prompt paylaşımlarında bellek kopyalamak yerine aynı fiziksel sayfaları referans verir, yazma gerektiğinde ayrıştırır.

---

## 🔄 Adım Adım Çalışma Akışı

1. Kullanıcıdan gelen girdi promptu tokenize edilir ve modele gönderilir.
2. Block Manager, ilk tokenler için VRAM üzerinde gerekli sayıda sabit boyutlu KV bloğu tahsis eder.
3. Log-to-Physical Block Table oluşturulur ve istemin mantıksal sıralaması fiziksel blok adresleriyle eşleştirilir.
4. Model, ilk token'ı üretirken mevcut KV-Cache verilerini bu bloklara yazar.
5. Otoregresif döngüde her yeni token üretildiğinde, sadece yeni token'ın KV değerleri hesaplanır ve boş bir fiziksel bloğa (gerekirse yeni sayfa açılarak) yazılır.
6. Üretim bitiş token'ına (EOS) ulaşıldığında, Block Manager ilgili tüm fiziksel blokları serbest bırakarak (deallocate) havuza geri döndürür.

---

## 📐 Mekanik & Matematiksel Sezgi

Dikkat mekanizmasında (Self-Attention) sorgu vektörü Q ile anahtar vektörleri K'nın skarp çarpımı alınarak skorlar üretilir. Q matrisinin boyutu (1, d), K matrisinin boyutu ise (N, d) şeklindedir (burada N üretilen toplam token sayısıdır). KV-Cache olmadan, N büyüdükçe her adımda K matrisini yeniden oluşturmak O(N^2) bellek okuma ve işlem maliyeti doğurur. KV-Cache bu matrisi saklayarak maliyeti O(1)'e indirir.

PagedAttention ise bu matematiksel yapının bellek erişim katmanına müdahale eder. Geleneksel bellek düzeninde işlemci, ardışık olmayan adreslere erişirken bellek veri yolu (memory bus) darboğazı yaşar. PagedAttention, dikkat çekirdeklerinde (attention kernels) özel indeksleme mantığı kullanarak, mantıksal olarak bitişik olan KV matrislerinin, fiziksel bellekte farklı sayfalardan parça parça okunmasını sağlar. Bu sayede GPU hesaplama birimleri (CUDA cores / Tensor cores) bellekten veri beklemek zorunda kalmaz ve bant genişliği maksimum verimle kullanılır.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  A["Incoming Request"] --> B["Block Manager"]
  B --> C["Logical Block Table"]
  C --> D["Physical VRAM Page 1"]
  C --> E["Physical VRAM Page 2"]
  D --> F["Attention Kernel"]
  E --> F
  F --> G["Next Token Generated"]
  G --> H{"EOS Reached?"}
  H -- "Hayır" --> B
  H -- "Evet" --> I["Deallocate Blocks"]
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Static KV-Cache Allocation (Hugging Face Default)** | Maksimum bağlam uzunluğuna göre peşinen devasa VRAM tahsis eder, parçalanmaya yol açar. | Düşük trafikli prototiplerde veya basit script'lerde implementasyon kolaylığı için. |
| **PagedAttention (vLLM Motoru)** | Dinamik sayfalama ile bellek kullanımını optimize eder, eşzamanlı istek kapasitesini katlar. | Üretim ortamında yüksek trafikli, çok kiracılı (multi-tenant) LLM API servislerinde. |
| **FlashAttention (v1 / v2 / v3)** | SRAM ve HBM arasındaki veri transferini azaltarak IO-awareness sağlar; algoritmiktir. | Her durumda kullanılmalıdır; PagedAttention ile rakip değil, mükemmel birer tamamlayıcıdırlar. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
"""
Gerçekçi bir vLLM Engine Entegrasyon Örneği.
Bu kod, üretim ortamında PagedAttention altyapısını kullanan vLLM kütüphanesinin
Python üzerinden nasıl asynchronous batch inference için yapılandırıldığını gösterir.
"""

import asyncio
from vllm import AsyncEngineArgs, AsyncLLMEngine, SamplingParams

async def run_production_inference():
    # vLLM motoru için bellek ve model parametrelerinin yapılandırılması
    # gpu_memory_utilization=%90, paged attention otomatik devreye girer
    engine_args = AsyncEngineArgs(
        model="meta-llama/Meta-Llama-3-8B-Instruct",
        tensor_parallel_size=1,
        gpu_memory_utilization=0.90,
        max_model_len=4096,
        enforce_eager=False # CUDA Graph optimizasyonunu aktif eder
    )
    
    # Async LLM Engine başlatılıyor (PagedAttention arka planda aktif)
    engine = AsyncLLMEngine.from_engine_args(engine_args)
    
    # Üretim parametreleri (SamplingParams)
    sampling_params = SamplingParams(
        temperature=0.7,
        top_p=0.9,
        max_tokens=512
    )
    
    prompts = [
        "Kurumsal bir mikroservis mimarisinde gRPC neden tercih edilir?",
        "Dağıtık sistemlerde veri tutarlılığı için CAP teoremi nasıl yorumlanır?"
    }
    
    # İstekleri eşzamanlı (concurrent) olarak işleme alma
    tasks = []
    for i, prompt in enumerate(prompts):
        request_id = f"req_id_{i}"
        results_generator = engine.generate(prompt, sampling_params, request_id)
        tasks.append(process_stream(request_id, results_generator))
        
    await asyncio.gather(*tasks)

async def process_stream(request_id, generator):
    async for request_output in generator:
        # vLLM her adımda artımlı çıktı üretir
        latest_output = request_output.outputs[0].text
    print(f"[Request {request_id}] Tamamlandı. Sonuç: {latest_output[:50]}...")

if __name__ == "__main__":
    asyncio.run(run_production_inference())
```

Yukarıdaki kod, modern bir LLM servis mimarisinde PagedAttention gücünden yararlanan vLLM `AsyncLLMEngine` kullanımını göstermektedir. `AsyncEngineArgs` sınıfı içerisindeki `gpu_memory_utilization=0.90` parametresi, GPU belleğinin %90'ının vLLM bellek yöneticisi tarafından PagedAttention blok havuzu olarak rezerve edilmesini sağlar. Geleneksel statik tahsisin aksine, bu motor isteklerin uzunluğuna göre dinamik sayfalama yapar.

`AsyncLLMEngine.generate` metodu, çoklu eşzamanlı istekleri (concurrency) tek bir CUDA batch'i altında birleştirerek (continuous batching) işler. Arka planda çalışan blok yöneticisi, farklı isteklerin KV-Cache verilerini aynı VRAM alanında çakışmadan yönetir. `enforce_eager=False` ayarı ise CUDA Graph optimizasyonlarını devreye sokarak çekirdek başlatma gecikmelerini (kernel launch overhead) minimize eder ve üretim ortamında maksimum throughput elde edilmesini sağlar.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Yüksek trafikli yapay zeka sohbet botları (ChatGPT benzeri multi-tenant servisler)
- Kurumsal RAG (Retrieval-Augmented Generation) sistemlerinde büyük bağlam pencereli (long-context) aramalar
- Aynı system prompt'unu paylaşan binlerce kullanıcıya aynı anda yanıt veren agentic AI sistemleri
- Kod tamamlama ve IDE eklentileri (GitHub Copilot tarzı anlık token akışı gerektiren servisler)

### ⚠️ Ne Zaman Seçilmemeli?
- Son derece düşük kaynaklı uç cihazlarda (edge devices, Raspberry Pi veya küçük gömülü sistemler)
- Çok kısa ve tek seferlik toplu metin işleme (batch offline processing) iş yüklerinde geleneksel Hugging Face generate yeterli olabilir
- Özel ve standart dışı dikkat mekanizmaları (custom non-standard attention masks) kullanan deneysel araştırma modelleri

---

## 🚨 Üretim Ortamı Tuzakları & Çözümleri

- **Tuzak:** gpu_memory_utilization oranının %95 veya üzeri ayarlanması ve OOM (Out of Memory) hataları alınması.  
  **Çözüm:** PyTorch ve CUDA bağlam ek yükleri (context overhead) göz önüne alınarak bu oran genellikle 0.90 - 0.92 arasında tutulmalı, kalan pay sistem işlemleri için bırakılmalıdır.

- **Tuzak:** Çok büyük max_model_len değerlerinin tanımlanması ve VRAM bloklarının erkenden tükenmesi.  
  **Çözüm:** Modelin gerçekten ihtiyaç duyduğu maksimum bağlam uzunluğu analiz edilmeli; gereksiz yere büyük bağlam pencereleri rezerve edilmemelidir.

- **Tuzak:** Continuous batching kuyruğunda max_num_seqs parametresinin yanlış yapılandırılması.  
  **Çözüm:** Donanımın CUDA çekirdek kapasitesine ve GPU VRAM boyutuna uygun concurrency limitleri benchmark testleri yapılarak belirlenmelidir.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** Geleneksel LLM çıkarımında KV-Cache kullanılmasına rağmen neden hala ciddi bir bellek fragmentasyonu yaşanır?

<details>
<summary>💡 Cevabı Gör</summary>

Çünkü geleneksel sistemler her istek için maksimum potansiyel bağlam uzunluğuna göre statik ve bitişik (contiguous) bellek blokları tahsis eder. İstek bu uzunluğa ulaşmasa bile rezerve edilen alan boşa gider (internal fragmentation) ve farklı isteklerin bellek yönetimi esnek yapılamaz.

</details>

**Soru 2:** PagedAttention işletim sistemlerindeki hangi klasik kavramı GPU VRAM yönetimine uyarlamıştır?

<details>
<summary>💡 Cevabı Gör</summary>

İşletim sistemlerinin sanal bellek yönetimindeki sayfalama (virtual memory paging ve page tables) mekanizmasını uyarlamıştır. Belleği sabit boyutlu bloklara bölerek mantıksal adresleri fiziksel bellek sayfalarına haritalandırır.

</details>

**Soru 3:** Aynı system prompt'unu kullanan 50 farklı kullanıcı isteği sisteme geldiğinde PagedAttention bu durumu bellek açısından nasıl optimize eder?

<details>
<summary>💡 Cevabı Gör</summary>

Copy-on-Write ve bellek paylaşımı (memory sharing) mekanizmaları sayesinde, aynı başlangıç promptuna ait KV-Cache verileri fiziksel bellekte kopyalanmaz; tüm kullanıcılar aynı fiziksel blokları ortaklaşa okur, sadece diverjan (farklılaşan) yeni tokenler için yeni bloklar tahsis edilir.

</details>

**Soru 4:** Bir üretim ortamı uygulamasında vLLM motoru çalıştırırken gpu_memory_utilization parametresini 1.0 yapmak neden sakıncalıdır?

<details>
<summary>💡 Cevabı Gör</summary>

Çünkü PyTorch çalışma zamanı, CUDA kütüphaneleri, model ağırlıkları yüklemesi ve geçici tensör işlemleri için ek VRAM payına ihtiyaç duyar. %100 tahsis yapılması durumunda CUDA Out-of-Memory (OOM) patlamalarına yol açar.

</details>

---

## 📚 Derinleşmek İçin Temel Kaynaklar

- **Efficient Memory Management for Large Language Model Serving with PagedAttention (vLLM Makalesi)** `Makale` — PagedAttention algoritmasının arkasındaki akademik temelleri, tasarım motivasyonlarını ve performans benchmark sonuçlarını doğrudan kaynağından incelemek için.
- **vLLM Resmi Dokümantasyonu ve GitHub Reposu** `Açık Kaynak Repo` — Üretim ortamında paged attention motorunun nasıl yapılandırıldığını, API entegrasyonlarını ve ileri düzey sistem parametrelerini görmek için.
- **FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness** `Makale` — KV-Cache ile birlikte kullanıldığında GPU bellek bant genişliği darboğazını tamamen ortadan kaldıran alt seviye IO optimizasyonunu anlamak için.

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **Continuous Batching** *(Öğrenme Kuyruğuna Eklendi)*
- **FlashAttention** *(Öğrenme Kuyruğuna Eklendi)*
- **Quantization (AWQ / GPTQ / FP8)** *(Öğrenme Kuyruğuna Eklendi)*
- **[Speculative Decoding](speculative-decoding-and-loopmax-optimization.md)** *(Bilgi Bankasında Mevcut)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
