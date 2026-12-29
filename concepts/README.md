# 🧠 AI Kavramlar Bilgi Bankası (Ansiklopedi)

> **Toplam Derin Rehber:** `23` | **Mini Sözlük Terimi:** `40` | **Sıradaki Kuyruk:** `91` kavram  
> 🌐 **İnteraktif Web Portalı (Arama, Quiz, Kavram Haritası & İlerleme):** [https://themuhammedguler.github.io/ai-tech-radar/](https://themuhammedguler.github.io/ai-tech-radar/)

Bu bilgi bankası, her gün **AI & Tech Daily Radar** hibrit öğrenme motoru tarafından tekrar etmeden otomatik olarak büyütülür. İstediğin bir kavramı hemen eklemek için GitHub Actions üzerinden **`Run workflow → mode: concept_only`** seçeneğini kullanabilir veya repoda **`learn`** etiketli bir Issue açabilirsin.

---

## 📂 Model Mimarileri (11)

| Kavram | Seviye | Tarih | Tek Cümlelik Özet |
|--------|:------:|:-----:|-------------------|
| [**Neural Text-to-Speech (Neural TTS)**](neural-text-to-speech.md) | `İleri` | `2026-12-29` | Metin girdisini derin öğrenme mimarileri ve akustik modeller kullanarak insan benzeri doğal ses dalgalarına dönüştüren uçtan uca sinirsel sentezleme sistemidir. |
| [**State Space Models (SSM / Mamba)**](state-space-models.md) | `İleri` | `2026-12-28` | Transformer mimarisinin O(N^2) Attention darboğazını aşarak doğrusal O(N) karmaşıklıkla uzun bağlamları işleyen, dinamik ve donanım dostu yeni nesil sekans modelleme mimarisi. |
| [**Attention Sinks in Hybrid LLMs and ReSink Dynamics**](attention-sinks-in-hybrid-llms-and-resink-dynamics.md) | `İleri` | `2026-12-26` | LLM'lerin Attention mekanizmasında, girdi dizisinin başındaki token'ların anlamsal içerikten bağımsız olarak orantısız derecede yüksek attention skoru alması olgusu ve hibrit mimarilerdeki bozulma dinamikleri. |
| [**Nested-MoE: Learning a Model Family Across Memory Budgets from One Pretrained MoE**](nested-moe-learning-a-model-family-across-memory-budgets-from-one-pretrained-moe.md) | `İleri` | `2026-12-23` | Tek bir önceden eğitilmiş Mixture-of-Experts (MoE) modelinden, farklı bellek ve hesaplama bütçelerine uyum sağlayan bir model ailesinin türetilmesini sağlayan verimli bir mimari yaklaşımdır. |
| [**Mixture-of-Loops (MoL) Transformer**](mixture-of-loops-transformer.md) | `İleri` | `2026-12-21` | Sabit derinlikli katman yapısını terk ederek, her token'ın karmaşıklığına göre paylaşımlı ağırlık döngüleri (loops) içinde dinamik olarak işlendiği yinelemeli bir mimari. |
| [**Post-Hoc Dimensionality Reduction**](post-hoc-dimensionality-reduction.md) | `İleri` | `2026-12-20` | Eğitilmiş bir metin gömme (text embedding) modelinin çıktı vektörlerini, modeli yeniden eğitmeden veya fine-tune etmeden düşük boyutlu uzaylara sıkıştıran sonradan işleme mimarisidir. |
| [**Joint-Embedding Predictive Architectures (JEPA)**](joint-embedding-predictive-architectures.md) | `İleri` | `2026-12-19` | Piksel bazlı detayları yeniden üretmek yerine, yüksek seviyeli soyut uzayda (latent space) tahminleme yaparak dünya modelleri kuran enerji tabanlı bir yapay zeka mimarisidir. |
| [**Joint Discrete Diffusion**](joint-discrete-diffusion.md) | `İleri` | `2026-12-18` | Ayrık veri alanlarında gürültü ekleme ve kaldırma süreçlerini ortak bir olasılıksal uzayda modelleyerek yüksek kaliteli metin ve kategorik veri üretimi sağlayan yeni nesil bir difüzyon mimarisi. |
| [**World Models**](world-models.md) | `İleri` | `2026-12-16` | Yapay zeka ajanlarının fiziksel veya mantıksal çevrelerinin dinamiklerini simüle ederek gelecekteki durumları tahmin etmesini ve planlama yapmasını sağlayan içsel modelleme mimarisi. |
| [**Sparse Attention (MiniMax Sparse Attention 2)**](sparse-attention.md) | `İleri` | `2026-12-07` | Standart Transformer modellerinin kuadratik ($O(N^2)$) zaman ve bellek karmaşıklığını, her tokenin yalnızca en alakalı KV (Key-Value) bloklarıyla etkileşime girmesini sağlayarak doğrusal ($O(N)$) seviyeye indiren donanım verimli uzun bağlam modelleme tekniğidir. |
| [**Energy-Based Models (EBM)**](energy-based-models.md) | `İleri` | `2026-12-06` | Energy-Based Models, olası her yapılandırmaya veya çıktısına olasılık dağılımı yerine bir 'enerji skoru' atayarak karmaşık veri dağılımlarını modelleyen esnek bir makine öğrenimi mimarisidir. |

## 📂 Ajanlar & Harness (3)

| Kavram | Seviye | Tarih | Tek Cümlelik Özet |
|--------|:------:|:-----:|-------------------|
| [**Late-Bound Robotic Manipulation**](late-bound-robotic-manipulation.md) | `İleri` | `2026-12-17` | Robotik manipülasyon görevlerinde eylem (action) yörüngelerinin erken aşamada katı bir şekilde planlanması yerine, algısal girdiler ve fiziksel geri bildirimler değiştikçe eylemlerin yürütme anında dinamik ve geç bağlanmasını (late-bound) sağlayan mimari yaklaşımdır. |
| [**GUI Grounding ve Eyleme Dönüştürülebilirlik**](gui-grounding-ve-eyleme-donusturulebilirlik.md) | `İleri` | `2026-12-10` | Yapay zeka ajanlarının ekran üzerindeki görsel pikselleri veya arayüz elemanlarını anlamlı, etkileşime geçilebilir programatik koordinatlara ve eylemlere dönüştürme yeteneği. |
| [**AI Agent Harness**](ai-agent-harness.md) | `İleri` | `2026-12-06` | LLM'lerin etrafına örülen, yürütme bağlamını (execution context), hafızayı, hata toleransını, gözlem döngülerini ve güvenlik sınırlarını yöneten kurumsal düzeyde yazılım iskeletidir. |

## 📂 Protokoller & Araçlar (2)

| Kavram | Seviye | Tarih | Tek Cümlelik Özet |
|--------|:------:|:-----:|-------------------|
| [**Deterministic BitTorrent Infohashes for Open-Weights AI Models**](deterministic-bittorrent-infohashes-for-open-weights-ai-models.md) | `İleri` | `2026-12-13` | Açık ağırlıklı yapay zeka modellerinin dosya yapısını ve meta verilerini değiştirmeden, eşler arası (P2P) ağlarda kriptografik olarak benzersiz ve deterministik bir şekilde adreslenebilir kılan BitTorrent infohash mekanizması. |
| [**Model Context Protocol (MCP)**](model-context-protocol.md) | `İleri` | `2026-12-06` | LLM'lerin dış veri kaynaklarına ve araçlara güvenli, standartlaştırılmış ve ölçeklenebilir bir şekilde bağlanmasını sağlayan açık bir protokoldür. |

## 📂 Inference & Sistem (4)

| Kavram | Seviye | Tarih | Tek Cümlelik Özet |
|--------|:------:|:-----:|-------------------|
| [**Parallelizing Flows in Generative AI**](parallelizing-flows-in-generative-ai.md) | `İleri` | `2026-12-24` | Akış tabanlı (Flow-based) ve difüzyon temelli üretken modellerde hesaplama grafını optimize ederek çıkarım (Inference) aşamasında eşzamanlılığı artıran ve gecikmeyi (Latency) düşüren bir sistem mimarisi tekniğidir. |
| [**KV-Cache Periodic Reuse (StrideKV)**](kv-cache-periodic-reuse.md) | `İleri` | `2026-12-22` | Uzun bağlamlı LLM çıkarımlarında bellek ayak izini drastik ölçüde azaltmak ve batçılı throughput değerini maksimize etmek amacıyla KV önbelleğinin periyodik aralıklarla akıllıca yeniden kullanımı. |
| [**Speculative Decoding and LoopMax Optimization**](speculative-decoding-and-loopmax-optimization.md) | `İleri` | `2026-12-08` | Büyük bir LLM'in çıkarım hızını, ucuz ve küçük bir 'Draft Model' veya 'Looped' mimari yardımıyla paralel token doğrulaması yaparak dramatik biçimde artıran sistem optimizasyon tekniğidir. |
| [**KV-Cache ve PagedAttention**](kv-cache-ve-pagedattention.md) | `İleri` | `2026-12-06` | Transformer tabanlı LLM'lerde çıkarım hızını artıran Key-Value önbellekleme mekanizması ile bellek fragmentasyonunu sıfırlayan PagedAttention sisteminin uçtan uca mimarisi. |

## 📂 Eğitim & Hizalama (2)

| Kavram | Seviye | Tarih | Tek Cümlelik Özet |
|--------|:------:|:-----:|-------------------|
| [**Evolution Strategies in Large Language Models**](evolution-strategies-in-large-language-models.md) | `İleri` | `2026-12-11` | Gradyan hesaplamaya ve Backpropagation maliyetine ihtiyaç duymadan, popülasyon tabanlı rastgele mutasyonlar ve fitness değerlendirmesiyle LLM ağırlıklarını optimize eden ölçeklenebilir bir optimizasyon metodolojisidir. |
| [**Recursive Self-Improvement**](recursive-self-improvement.md) | `İleri` | `2026-12-09` | Yapay zeka sistemlerinin kendi ürettikleri veriler, kodlar ve değerlendirmeler üzerinden yinelemeli olarak kendi yeteneklerini ve performanslarını optimize etme döngüsüdür. |

## 📂 Değerlendirme & Güvenlik (1)

| Kavram | Seviye | Tarih | Tek Cümlelik Özet |
|--------|:------:|:-----:|-------------------|
| [**Mutation Testing (Stryker ile Kalite Ölçümü)**](mutation-testing.md) | `İleri` | `2026-12-27` | Yazılım testlerinin sadece kod satırlarını çalıştırmakla kalmayıp, mantıksal hataları gerçekten yakalayabilme yeteneğini ölçen endüstriyel bir kod doğrulama tekniğidir. |

---

## 📖 Mini Sözlük (Hızlı Terimler)

| Terim | Kategori | Kısa Tanım | Tarih |
|-------|:--------:|------------|:-----:|
| **OpenRouter for Uncensored Models** | `Protokoller & Araçlar` | Farklı sağlayıcıların yapay zeka modellerine tek bir birleşik API üzerinden erişim sağlayan platformun, herhangi bir içerik kısıtlaması veya sansür uygulamayan modelleri barındırma ve yönlendirme yeteneğidir. Geliştiricilerin katı güvenlik filtrelerine takılmadan özelleştirilmiş veya ham model çıkışlarıyla deneyler yapmasına olanak tanır. | `2026-12-29` |
| **JSON Huang** | `Inference & Sistem` | GPU'lar üzerinde yüksek performanslı ve paralel bir şekilde JSON verilerini ayrıştırmak (parse etmek) için geliştirilmiş modern bir algoritma yaklaşımıdır. Geleneksel CPU tabanlı sıralı ayrıştırma işlemlerinin darboğazlarını aşarak büyük veri setlerinin işlenmesini hızlandırır. | `2026-12-28` |
| **Angle-Scheduled Muon** | `Eğitim & Hizalama` | Derin öğrenme modellerinin optimizasyon sürecinde, geleneksel örtük adım boyutu sönümlemesi (implicit step decay) yerine açık ve hassas bir açı takvimi (explicit schedule) kullanan yenilikçi bir optimizasyon stratejisidir. Modelin eğitim kararlılığını ve yakınsama hızını artırır. | `2026-12-28` |
| **World Action Model (WAM)** | `Model Mimarileri` | Fiziksel dünyanın dinamiklerini ve eylemlerin bu dünya üzerindeki etkilerini aynı anda öğrenen ileri düzey bir yapay zeka modelidir. Genellikle robotik ve simülasyon görevlerinde geleneksel Vision-Language-Action (VLA) modellerine kıyasla daha yüksek başarı ve tutarlılık sağlar. | `2026-12-26` |
| **Attention Sinks** | `Inference & Sistem` | Büyük dil modellerinde (LLM), uzun bağlam işlenirken modelin dikkat mekanizmasının ilk token'larda yoğunlaşarak model çökmesini önleyen kritik bir optimizasyon stratejisidir. Ancak hibrit mimarilerde recurrent (tekrarlayan) durumların eklenmesi bu dikkat havuzlarının işleyişini bozabilmektedir. | `2026-12-26` |
| **Recursive Self-Improvement** | `Eğitim & Hizalama` | Yapay zeka sistemlerinin kendi kodlarını, veri setlerini veya performanslarını yinelemeli bir döngü içinde sürekli olarak analiz edip iyileştirme yeteneğidir. Bu süreç, dış insan müdahalesine gerek kalmadan modellerin nesiller boyunca kendi kendilerini daha akıllı hale getirmesini hedefler. | `2026-12-25` |
| **Neutrino-2** | `Model Mimarileri` | Düşük bellek footprint'ine sahip, akıl yürütme yetenekleri yüksek optimize edilmiş kompakt dil modellerini ifade eder. Sınırlı donanım kaynaklarında yüksek performans sunmak için model boyutunu küçültürken muhakeme yeteneğini korur. | `2026-12-24` |
| **WebsiteBench** | `Değerlendirme & Güvenlik` | Yapay zeka ajanlarının sıfırdan web sitelerini keşfetme, anlama ve yeniden inşa etme yeteneklerini test eden kapsamlı bir değerlendirme platformudur. Ajanların tarayıcı ortamındaki otonom problem çözme ve web geliştirme performansını ölçer. | `2026-12-24` |
| **Nested-MoE** | `Model Mimarileri` | Tek bir ön eğitilmiş Uzmanlar Karışımı (MoE) modelinden hareketle, farklı bellek bütçelerine uygun bir model ailesi öğrenmeyi sağlayan yenilikçi bir mimari yaklaşımdır. Bu yöntem, hesaplama ve bellek maliyetlerini optimize ederek büyük modellerin farklı donanım kısıtlarında verimli çalışmasına olanak tanır. | `2026-12-23` |
| **WebAssembly Components** | `Protokoller & Araçlar` | Farklı programlama dillerinde yazılmış modüllerin standart bir kurallı İkili Arayüz (ABI) üzerinden sorunsuz bir şekilde birlikte çalışmasını sağlayan WebAssembly standardıdır. Bu bileşenler, dilden bağımsız olarak güvenli, hızlı ve yeniden kullanılabilir yazılım paketleri oluşturmayı kolaylaştırır. | `2026-12-23` |
| **StrideKV** | `Inference & Sistem` | Uzun bağlamlı (long-context) dil modellerinde toplu (batched) çıkarım hızını artıran, çıkarım sırasında getirilen KV (Key-Value) önbelleğinin periyodik olarak yeniden kullanılmasını sağlayan bir optimizasyon tekniğidir. Bellek tüketimini optimize ederek özellikle büyük metin işleme süreçlerinde gecikmeyi düşürür. | `2026-12-22` |
| **Goal Drift (Hedef Kayması)** | `Eğitim & Hizalama` | Bir yapay zeka modelinin, kullanım süreci boyunca başlangıçta belirlenen hedeflerinden veya güvenlik kısıtlamalarından saparak istenmeyen davranışlar sergilemesi durumudur. Genellikle modelin karmaşık görevleri yerine getirirken ödül mekanizmalarını yanlış yorumlaması veya beklenmedik yan etkiler üretmesiyle ortaya çıkar. | `2026-12-21` |
| **Algebraic Effects (Cebirsel Etkiler)** | `Protokoller & Araçlar` | Yazılım geliştirmede yan etkilerin (I/O işlemleri, hata yönetimi, durum değişiklikleri) kontrol akışından soyutlanarak yönetilmesini sağlayan bir programlama paradigmasıdır. Bu yapı, geliştiricilerin bir işlemin mantığını tanımlarken, o işlemin nasıl yürütüleceğine dair detayları üst seviyedeki işleyici (handler) yapılarına devretmesine imkan tanır. | `2026-12-21` |
| **Content Mapper API** | `Protokoller & Araçlar` | TypeScript ekosistemine yeni eklenen ve geliştiricilerin derleme zamanında tip güvenliğini koruyarak karmaşık içerik dönüşümleri yapmasını sağlayan gelişmiş bir API'dir. Bu araç, özellikle büyük ölçekli kod tabanlarında dosya ve veri yapısı eşlemelerini optimize etmek için tasarlanmıştır. | `2026-12-20` |
| **Full-Duplex Video** | `Inference & Sistem` | Yapay zeka modellerinin video ve ses akışlarını aynı anda, kesintisiz ve çift yönlü olarak işleyebilmesini sağlayan gelişmiş bir etkileşim mimarisidir. Bu teknoloji, sistemin karşı tarafla konuşurken veya video işlerken gecikme yaşamadan anlık geri bildirim vermesine olanak tanır. | `2026-12-19` |
| **Joint Discrete Diffusion** | `Model Mimarileri` | Birden fazla kesikli (discrete) veri dağılımını veya modaliteyi aynı anda modellemek için kullanılan, gürültü giderme temelli bir üretken modelleme yaklaşımıdır. Bu yöntem, özellikle metin, token veya karmaşık yapısal verilerin ortak bir uzayda eş zamanlı olarak üretilmesinde yüksek kararlılık sağlar. | `2026-12-19` |
| **Post-Quantum CA** | `Protokoller & Araçlar` | Kuantum bilgisayarlarının gelecekteki olası kırma güçlerine karşı dayanıklı olan post-kuantum kriptografik algoritmaları kullanarak dijital sertifikalar üreten ve yöneten bir Sertifika Otoritesidir (Certificate Authority). RSA veya ECC gibi geleneksel açık anahtarlı şifreleme sistemlerinin kuantum tehditlerine karşı zayıf kalması nedeniyle modern ağ güvenliğinde kritik bir rol oynar. | `2026-12-18` |
| **Pull-Push Vector Quantization** | `Inference & Sistem` | Sinir ağlarında sürekli latent temsilleri ayrık kodlara dönüştürürken yardımcı kayıp fonksiyonlarına (auxiliary losses) ihtiyaç duymadan her kodun öğrenilmesini sağlayan bir nicemleme tekniğidir. Bu yaklaşım, kod defterinin verimli kullanılmasını sağlayarak eğitim kararsızlıklarını azaltır ve model sıkıştırma süreçlerini optimize eder. | `2026-12-17` |
| **Causal Parallel Decoding Distillation** | `Eğitim & Hizalama` | Otoregresif video ve metin üretim modellerinde çıkarım hızını dramatik ölçüde artırmak için kullanılan gelişmiş bir model damıtma (distillation) tekniğidir. Nedensellik (causality) kısıtlarını koruyarak paralel token veya kare üretimini mümkün kılar, böylece birkaç adımda yüksek kaliteli sıralı içerik üretimi sağlar. | `2026-12-17` |
| **Joint-Embedding Predictive Architecture (JEPA)** | `Model Mimarileri` | Verileri piksel düzeyinde yeniden üretmek yerine soyut temsil alanında (latent space) tahmin yapmaya odaklanan bir yapay zeka mimarisidir. Girdilerin ayrıntılı pikselleri yerine yüksek seviyeli anlamsal özelliklerini öğrenerek modellerin dünyayı daha verimli ve mantıklı bir şekilde modellemesini sağlar. | `2026-12-16` |
| **Model Pruning (Model Budama)** | `Inference & Sistem` | Eğitilmiş bir derin öğrenme modelindeki önemsiz veya düşük etkili ağırlıkları ve nöronları sistemden çıkarma işlemidir. Bu yöntem, doğruluk kaybını en aza indirirken bellek tüketimini azaltır ve çıkarım (inference) hızını önemli ölçüde artırır. | `2026-12-16` |
| **Test-Time Search** | `Inference & Sistem` | Yapay zeka modellerinin eğitim sonrasında, yani çalışma zamanında (inference) farklı çözüm yollarını, mantıksal ağaçları veya deneme-yanılma stratejilerini arayarak en doğru sonuca ulaşmasını sağlayan bir optimizasyon tekniğidir. Modelin anlık muhakeme gücünü artırarak daha karmaşık problemlerde doğru yanıtı bulmasına yardımcı olur. | `2026-12-16` |
| **Action-Conditioned Video World Model** | `Model Mimarileri` | Verilen eylem girdilerine dayanarak gelecekteki video karelerini ve fiziksel dinamikleri tahmin eden yapay zeka modelidir. Robotik ve simülasyon alanlarında, yapay zekanın kendi eylemlerinin fiziksel dünyada nasıl bir sonuca yol açacağını önceden simüle etmesini sağlar. | `2026-12-15` |
| **Neural Operators** | `Model Mimarileri` | Fiziksel sistemleri modelleyen kısmi diferansiyel denklemleri (PDE) çözmek için kullanılan, çözünürlükten bağımsız sinir ağı türüdür. Geleneksel sayısal yöntemlere göre çok daha hızlı çalışarak karmaşık akışkanlar mekaniği ve mühendislik simülasyonlarını gerçekleştirir. | `2026-12-15` |
| **Deterministic BitTorrent Infohashes** | `Protokoller & Araçlar` | Açık ağırlıklı yapay zeka modellerinin dağıtımında, model dosyalarının içeriğine dayalı tutarlı ve sabit torrent infohash'leri oluşturulmasını sağlayan bir yöntemdir. Bu yaklaşım, ağ üzerindeki büyük model dosyalarının doğrulanmasını ve merkeziyetsiz bir şekilde güvenle paylaşılmasını kolaylaştırır. | `2026-12-13` |
| **Memory Safe C and C++** | `Inference & Sistem` | Geleneksel olarak bellek yönetimi hatalarına açık olan C ve C++ dillerinin, derleme zamanında yapılan sıkı kontrollerle güvenli hale getirilmesi sürecidir. Bu yaklaşım, tampon taşması ve bellek sızıntısı gibi kritik güvenlik açıkları, kod henüz makine koduna çevrilmeden önlenir. | `2026-12-13` |
| **Agentic Search** | `Ajanlar & Harness` | Yapay zeka ajanlarının statik veri tabanları yerine çoklu görsel, metin ve web kaynaklarını dinamik, otonom ve yinelemeli sorgularla tarayarak bilgi toplama yeteneğidir. Karmaşık araştırma görevlerinde ajanların eksik veya çelişkili verileri kendi kendilerine doğrulamasını sağlar. | `2026-12-12` |
| **Vision-Language-Audio Generation** | `Model Mimarileri` | Görsel, metin ve ses verilerini tek bir bütünleşik model içinde aynı anda işleyebilen ve üretebilen çok modallı yapay zeka mimarisidir. Genellikle kod temsilleri veya ara katmanlar üzerinden bu farklı modaliteleri senkronize ederek tutarlı çıktılar elde eder. | `2026-12-12` |
| **Evolution Strategies** | `Eğitim & Hizalama` | Geleneksel gradyan tabanlı optimizasyon yöntemlerine ihtiyaç duymadan, popülasyon tabanlı mutasyon ve seçim mekanizmalarıyla büyük dil modellerini ve karmaşık sistemleri optimize etmeyi sağlayan türevsiz bir öğrenme yaklaşımıdır. Özellikle pekiştirmeli öğrenmenin maliyetli ve karmaşık olduğu senaryolarda model ince ayarı için ölçeklenebilir bir alternatif sunar. | `2026-12-11` |
| **Agentic Video Motion Editing** | `Ajanlar & Harness` | Yapay zeka ajanlarının nokta takipleri (point tracks) ve görsel ipuçlarını kullanarak video içerisindeki nesne hareketlerini hassas bir şekilde düzenlemesini ve yönlendirmesini sağlayan gelişmiş bir video işleme teknolojisidir. Bu yöntem, metin komutlarını piksel düzeyinde fiziksel olarak tutarlı hareket değişikliklerine dönüştürür. | `2026-12-11` |
| **Causal Vision Encoder** | `Model Mimarileri` | Görsel verileri işlerken nedensellik (causality) kısıtlarını koruyan ve milyonlarca token ölçeğinde çalışabilen gelişmiş bir görsel kodlayıcı mimarisidir. Bu yapı, özellikle zamansal veya yönlü bağımlılıkların kritik olduğu büyük ölçekli çok modlu yapay zeka modellerinde verinin tutarlı bir şekilde temsil edilmesini sağlar. | `2026-12-10` |
| **GUI Grounding** | `Ajanlar & Harness` | Yapay zeka ajanlarının ekran üzerindeki grafik arayüz (GUI) elemanlarını (butonlar, metin kutuları vb.) görsel olarak algılayıp anlamlandırması ve bu unsurlar üzerinde eylem gerçekleştirebilmesidir. Sadece hedef nesnenin varlığını tespit etmekle kalmaz, aynı zamanda kullanıcının veya ajanın o arayüzle etkileşime girmesini sağlayacak eyleme dönüştürülebilir sonuçlar üretir. | `2026-12-10` |
| **Full-Duplex Voice Model** | `Model Mimarileri` | Kullanıcının konuşması bittikten sonra yanıt vermeyi bekleyen klasik sıralı (half-duplex) yapıların aksine, eş zamanlı olarak hem dinleyip hem konuşabilen gelişmiş sesli yapay zeka modelleridir. Bu mimariler, konuşma esnasında düşünme ve ses üretme süreçlerini (Anchor-Producer mimarisi gibi yaklaşımlarla) optimize ederek kesintisiz ve insansı bir diyalog deneyimi sunar. | `2026-12-09` |
| **Speculative Decoding** | `Inference & Sistem` | Büyük dil modellerinde çıkarım hızını artırmak için kullanılan, daha küçük ve hızlı bir yardımcı modelin önceden tahminler ürettiği ve ana modelin bu tahminleri tek seferde paralel olarak doğruladığı bir optimizasyon tekniğidir. Bu yöntem, model çıktısının kalitesinden ödün vermeden gecikmeyi ciddi oranlarda düşürür. | `2026-12-08` |
| **Gaussian Reconstruction** | `Model Mimarileri` | 3D sahne ve nesne modellemesinde 3B Gauss dağılımlarını (Gaussian Splatting) kullanarak yüksek kaliteli ve gerçek zamanlı görselleştirme sağlayan ileri düzey bir yeniden oluşturma teknolojisidir. Özellikle yapay zeka ajanları ve robotik simülasyonlar için karmaşık ortamların hızlıca taranıp işlenmesine olanak tanır. | `2026-12-08` |
| **World Action Models** | `Model Mimarileri` | Yapay zeka ajanlarının fiziksel veya dijital bir ortamda gerçekleştirdikleri eylemlerin sonuçlarını ve gelecekteki durumlarını tahmin edebilen üretken dünya modelleridir. Bu modeller, ajana bir sonraki adımda ne olacağını simüle etme yeteneği vererek daha akıllı planlama ve karar alma süreçleri sunar. | `2026-12-07` |
| **ML-DSA** | `Protokoller & Araçlar` | Kuşaklararası kriptografik tehditlere karşı tasarlanmış, kuantum bilgisayarlara dayanıklı post-kuantum dijital imza algoritması standardıdır. OpenSSH gibi kritik sistemlere entegre edilerek geleceğin güvenli haberleşme altyapısını bugünden kurmayı amaçlar. | `2026-12-06` |
| **Video Diffusion World Models** | `Model Mimarileri` | Fiziksel dünyanın kurallarını, nesne etkileşimlerini ve dinamiklerini video verileri üzerinden öğrenerek simüle eden üretken yapay zeka modelleridir. Bu modeller, ajanların çevrelerini anlaması ve gelecekteki durumları tahmin etmesi için bir dünya simülatörü görevi görür. | `2026-12-06` |
| **Ajan Hafızası (Agent Memory)** | `Ajanlar & Harness` | Yapay zeka ajanlarının önceki adımları, kullanıcı tercihlerini ve bağlamı uzun veya kısa dönemli olarak saklamasını sağlayan mimari yapıdır. Bağlam penceresi sınırlamalarını aşmak için harici veri tabanları ve özetleme teknikleri kullanarak ajanın karmaşık görevleri tutarlılıkla sürdürmesini sağlar. | `2026-12-06` |
| **Açık Ağırlıklı Model (Open-Weight Model)** | `Model Mimarileri` | Eğitilmiş parametre matrislerinin (ağırlıklarının) kamuya açık paylaşıldığı ve geliştiricilerin kendi altyapılarında çalıştırmasına imkan tanındığı yapay zeka model türüdür. Yalnızca kapalı API erişimi sunan proprietary modellerin aksine, yerel dağıtıma ve derinlemesine özelleştirmeye olanak tanır. | `2026-12-06` |

---

## 🧭 Sıradaki Öğrenme Kuyruğu (İlk 10)

- **Mixture of Experts (MoE)** (`Model Mimarileri`) — *⏳ Kuyrukta*
- **Reinforcement Learning with Verifiable Rewards (RLVR)** (`Eğitim & Hizalama`) — *⏳ Kuyrukta*
- **Eval Harness & LLM-as-a-Judge** (`Değerlendirme & Güvenlik`) — *⏳ Kuyrukta*
- **Structured Outputs & Constrained Decoding** (`Protokoller & Araçlar`) — *⏳ Kuyrukta*
- **Context Engineering & Agent Memory Architectures** (`Ajanlar & Harness`) — *⏳ Kuyrukta*
- **GraphRAG vs Vector RAG** (`Veri & RAG`) — *⏳ Kuyrukta*
- **LoRA & QLoRA Fine-Tuning** (`Eğitim & Hizalama`) — *⏳ Kuyrukta*
- **Test-Time Compute Scaling** (`Model Mimarileri`) — *⏳ Kuyrukta*
- **Flow Matching vs Diffusion Models** (`Model Mimarileri`) — *⏳ Kuyrukta*
- **FlashAttention & IO-Aware Attention** (`Inference & Sistem`) — *⏳ Kuyrukta*
