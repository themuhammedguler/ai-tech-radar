# 🧠 AI Kavramlar Bilgi Bankası (Ansiklopedi)

> **Toplam Derin Rehber:** `5` | **Mini Sözlük Terimi:** `5` | **Sıradaki Kuyruk:** `32` kavram  
> 🌐 **İnteraktif Web Portalı (Arama, Quiz, Kavram Haritası & İlerleme):** [https://themuhammedguler.github.io/ai-tech-radar/](https://themuhammedguler.github.io/ai-tech-radar/)

Bu bilgi bankası, her gün **AI & Tech Daily Radar** hibrit öğrenme motoru tarafından tekrar etmeden otomatik olarak büyütülür. İstediğin bir kavramı hemen eklemek için GitHub Actions üzerinden **`Run workflow → mode: concept_only`** seçeneğini kullanabilir veya repoda **`learn`** etiketli bir Issue açabilirsin.

---

## 📂 Model Mimarileri (2)

| Kavram | Seviye | Tarih | Tek Cümlelik Özet |
|--------|:------:|:-----:|-------------------|
| [**Sparse Attention (MiniMax Sparse Attention 2)**](sparse-attention.md) | `İleri` | `2026-12-07` | Standart Transformer modellerinin kuadratik ($O(N^2)$) zaman ve bellek karmaşıklığını, her tokenin yalnızca en alakalı KV (Key-Value) bloklarıyla etkileşime girmesini sağlayarak doğrusal ($O(N)$) seviyeye indiren donanım verimli uzun bağlam modelleme tekniğidir. |
| [**Energy-Based Models (EBM)**](energy-based-models.md) | `İleri` | `2026-12-06` | Energy-Based Models, olası her yapılandırmaya veya çıktısına olasılık dağılımı yerine bir 'enerji skoru' atayarak karmaşık veri dağılımlarını modelleyen esnek bir makine öğrenimi mimarisidir. |

## 📂 Ajanlar & Harness (1)

| Kavram | Seviye | Tarih | Tek Cümlelik Özet |
|--------|:------:|:-----:|-------------------|
| [**AI Agent Harness**](ai-agent-harness.md) | `İleri` | `2026-12-06` | LLM'lerin etrafına örülen, yürütme bağlamını (execution context), hafızayı, hata toleransını, gözlem döngülerini ve güvenlik sınırlarını yöneten kurumsal düzeyde yazılım iskeletidir. |

## 📂 Protokoller & Araçlar (1)

| Kavram | Seviye | Tarih | Tek Cümlelik Özet |
|--------|:------:|:-----:|-------------------|
| [**Model Context Protocol (MCP)**](model-context-protocol.md) | `İleri` | `2026-12-06` | LLM'lerin dış veri kaynaklarına ve araçlara güvenli, standartlaştırılmış ve ölçeklenebilir bir şekilde bağlanmasını sağlayan açık bir protokoldür. |

## 📂 Inference & Sistem (1)

| Kavram | Seviye | Tarih | Tek Cümlelik Özet |
|--------|:------:|:-----:|-------------------|
| [**KV-Cache ve PagedAttention**](kv-cache-ve-pagedattention.md) | `İleri` | `2026-12-06` | Transformer tabanlı LLM'lerde çıkarım hızını artıran Key-Value önbellekleme mekanizması ile bellek fragmentasyonunu sıfırlayan PagedAttention sisteminin uçtan uca mimarisi. |

---

## 📖 Mini Sözlük (Hızlı Terimler)

| Terim | Kategori | Kısa Tanım | Tarih |
|-------|:--------:|------------|:-----:|
| **World Action Models** | `Model Mimarileri` | Yapay zeka ajanlarının fiziksel veya dijital bir ortamda gerçekleştirdikleri eylemlerin sonuçlarını ve gelecekteki durumlarını tahmin edebilen üretken dünya modelleridir. Bu modeller, ajana bir sonraki adımda ne olacağını simüle etme yeteneği vererek daha akıllı planlama ve karar alma süreçleri sunar. | `2026-12-07` |
| **ML-DSA** | `Protokoller & Araçlar` | Kuşaklararası kriptografik tehditlere karşı tasarlanmış, kuantum bilgisayarlara dayanıklı post-kuantum dijital imza algoritması standardıdır. OpenSSH gibi kritik sistemlere entegre edilerek geleceğin güvenli haberleşme altyapısını bugünden kurmayı amaçlar. | `2026-12-06` |
| **Video Diffusion World Models** | `Model Mimarileri` | Fiziksel dünyanın kurallarını, nesne etkileşimlerini ve dinamiklerini video verileri üzerinden öğrenerek simüle eden üretken yapay zeka modelleridir. Bu modeller, ajanların çevrelerini anlaması ve gelecekteki durumları tahmin etmesi için bir dünya simülatörü görevi görür. | `2026-12-06` |
| **Ajan Hafızası (Agent Memory)** | `Ajanlar & Harness` | Yapay zeka ajanlarının önceki adımları, kullanıcı tercihlerini ve bağlamı uzun veya kısa dönemli olarak saklamasını sağlayan mimari yapıdır. Bağlam penceresi sınırlamalarını aşmak için harici veri tabanları ve özetleme teknikleri kullanarak ajanın karmaşık görevleri tutarlılıkla sürdürmesini sağlar. | `2026-12-06` |
| **Açık Ağırlıklı Model (Open-Weight Model)** | `Model Mimarileri` | Eğitilmiş parametre matrislerinin (ağırlıklarının) kamuya açık paylaşıldığı ve geliştiricilerin kendi altyapılarında çalıştırmasına imkan tanındığı yapay zeka model türüdür. Yalnızca kapalı API erişimi sunan proprietary modellerin aksine, yerel dağıtıma ve derinlemesine özelleştirmeye olanak tanır. | `2026-12-06` |

---

## 🧭 Sıradaki Öğrenme Kuyruğu (İlk 10)

- **Speculative Decoding** (`Inference & Sistem`) — *⏳ Kuyrukta*
- **State Space Models (SSM / Mamba)** (`Model Mimarileri`) — *⏳ Kuyrukta*
- **Mixture of Experts (MoE)** (`Model Mimarileri`) — *⏳ Kuyrukta*
- **Reinforcement Learning with Verifiable Rewards (RLVR)** (`Eğitim & Hizalama`) — *⏳ Kuyrukta*
- **Eval Harness & LLM-as-a-Judge** (`Değerlendirme & Güvenlik`) — *⏳ Kuyrukta*
- **Structured Outputs & Constrained Decoding** (`Protokoller & Araçlar`) — *⏳ Kuyrukta*
- **Context Engineering & Agent Memory Architectures** (`Ajanlar & Harness`) — *⏳ Kuyrukta*
- **GraphRAG vs Vector RAG** (`Veri & RAG`) — *⏳ Kuyrukta*
- **LoRA & QLoRA Fine-Tuning** (`Eğitim & Hizalama`) — *⏳ Kuyrukta*
- **Test-Time Compute Scaling** (`Model Mimarileri`) — *⏳ Kuyrukta*
