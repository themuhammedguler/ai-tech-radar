[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=ai-agent-harness)

# AI Agent Harness

> **Kategori:** `Ajanlar & Harness` | **Seviye:** `İleri` | **Tarih:** `2026-12-06` | **Kaynak:** 🎯 Özel İstek ('Bunu Öğret')

> 💡 **Tek Cümlede:** LLM'lerin etrafına örülen, yürütme bağlamını (execution context), hafızayı, hata toleransını, gözlem döngülerini ve güvenlik sınırlarını yöneten kurumsal düzeyde yazılım iskeletidir.

*Bağlam: Kullanıcı isteği ('Bunu Öğret')*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Bir Büyük Dil Modeli (LLM), muazzam bir potansiyele sahip ancak kendi başına yürüyemeyen, elleri ve ayakları olmayan dahi bir beyin gibidir. AI Agent Harness ise o beyne takılan gelişmiş bir dış iskelet (exoskeleton), hidrolik bacaklar, sensörler ve emniyet kemerleridir. Beyin (Model) ne yapması gerektiğini düşünür; ancak dış dünyaya dokunmak, bir aracı tetiklemek, hata yaptığında geri adımlamak, yorulduğunda molası vermek veya tehlikeli bir komut verdiğinde sigortayı attırmak tamamen bu harness'ın (koşum takımının) sorumluluğundadır.

Geleneksel bir yazılım mimarisinde bu yapı, iş mantığı (business logic) ile altyapı servisleri (ortam, veritabanı, loglama) arasındaki orkestrasyon katmanına denk gelir. Harness olmadan LLM yalnızca metin üreten bir kehanet makinesidir; harness ile birlikte ise somut iş süreçlerini otonom yürüten, hata denetimli bir sisteme dönüşür.

---

## ⚙️ Derinlemesine Mühendislik Özeti

AI Agent Harness mimarisi, LLM'in çıkarım (inference) motoru ile dış dünya arasındaki köprüyü kurar. Model eğitimi (training) aşamasında bu yapı mevcut değildir; çünkü modeller saf metin girdisinden sonraki token'ı tahmin etmek üzere eğitilir. Çalışma zamanında (runtime) ise Agent Harness devreye girerek modelin her bir çıktı üretimini (generation step) durdurur, çıktıyı parse eder, Tool Calling isteklerini yakalar, bu istekleri güvenli bir ortamda (sandbox) yürütür ve elde edilen sonuçları (observation) KV-Cache mekanizmasını da optimize ederek tekrar modelin bağlam penceresine (context window) enjekte eder.

Sistem bellek (Memory), durum yönetimi (State Management) ve güvenlik (Guardrails) olmak üzere üç ana eksende çalışır. Gecikme (Latency) ve maliyet (Cost) dinamikleri açısından harness, LLM'e yapılan her gidiş-dönüş (round-trip) çağrısının sayısını doğrudan etkiler. Kötü tasarlanmış bir harness sonsuz döngülere (infinite tool-call loops) girerek token maliyetlerini katlayabilir, Token Throughput değerini düşürebilir ve rate limit darboğazlarına yol açabilir. Bu nedenle harness katmanı; maksimum adım sayısı (max steps), bellek budama (memory pruning) ve deterministik durum makineleri (finite state machines) ile güçlendirilmelidir.

Dağıtık sistemlerde Agent Harness, asenkron kuyruklar (RabbitMQ/Kafka) ve state store'lar (Redis/PostgreSQL) üzerinden ölçeklenir. Her bir agent turu (agent turn), modelin reasoning (düşünce zinciri - Chain of Thought) ve action (eylem) fazlarını izole eden transaksiyonel bir döngü olarak ele alınır. Bu sayede agent çöktüğünde veya ağ hatası alındığında sistem kaldığı duruma (checkpoint) geri dönebilir.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

Endüstriyel uygulamalarda ham LLM çıktıları güvenilmezdir, halüsinasyon görür ve deterministik değildir. AI Agent Harness, mühendislerin otonom sistemler üzerine deterministik sınırlar (guardrails), hata kurtarma mekanizmaları (fallback ve retry) ve izlenebilirlik (observability) koymasını sağlayarak prototip aşamasındaki agent'ları kurumsal üretime taşır.

---

## 🧩 Temel Yapı Taşları (Core Components)

### 🔹 Orchestration Engine
- **Rolü:** Agent döngüsünün (Reasoning-Acting-Observing) akışını ve durdurma koşullarını yönetir.
- **Detay:** Modelin çıktısını parse eder, sıradaki adımı belirler ve sonsuz döngüleri önlemek için maksimum adım limitlerini ve bütçe sınırlarını denetler.

### 🔹 Tool & Sandbox Registry
- **Rolü:** Modelin dış dünya ile güvenli etkileşim kurmasını sağlayan araç havuzudur.
- **Detay:** API'leri, veritabanı sorgularını ve kod yürütme ortamlarını (Docker/Pyodide sandbox) tip güvenli şemalarla (JSON Schema/Pydantic) modele sunar ve yetkilendirme yapar.

### 🔹 Memory & State Manager
- **Rolü:** Agent'ın kısa vadeli bağlamını ve uzun vadeli kalıcı hafızasını yönetir.
- **Detay:** Bağlam penceresi taşmalarını önlemek için eski mesajları özetler, vektör veritabanları üzerinden RAG entegrasyonu sağlar ve işlem durumunu kaydeder.

### 🔹 Guardrail & Safety Filter
- **Rolü:** Modelin ve araçların ürettiği girdi/çıktıları denetleyen güvenlik duvarıdır.
- **Detay:** Prompt injection saldırılarını engeller, PII (kişisel veri) sızıntılarını filtreler ve zararlı komutların yürütülmesini engeller.

---

## 🔄 Adım Adım Çalışma Akışı

1. Adım 1: Kullanıcı isteği Agent Harness'a ulaşır ve Harness durumu (State) başlatarak hafızaya kaydeder.
2. Adım 2: Harness, sistem promptu, geçmiş mesajlar ve mevcut araç tanımlarını birleştirerek LLM'e gönderir.
3. Adım 3: LLM yanıt üretir; Harness bu yanıtı parse ederek bir 'Tool Call' isteği mi yoksa son kullanıcı yanıtı mı olduğunu analiz eder.
4. Adım 4: Eğer Tool Call varsa, Guardrail bileşeni isteğin güvenliğini onaylar ve istek Sandbox/API ortamında yürütülür.
5. Adım 5: Elde edilen gözlem (Observation) sonucu alınır ve Harness tarafından modelin bağlam geçmişine eklenir.
6. Adım 6: Görev tamamlanana veya maksimum adım sınırına ulaşılana kadar Adım 2 ile Adım 5 arasındaki döngü tekrarlanır.
7. Adım 7: Nihai sonuç kullanıcıya döner ve tüm oturum durumu veritabanına kaydedilerek kapatılır.

---

## 📐 Mekanik & Matematiksel Sezgi

AI Agent Harness'ın arkasındaki temel matematiksel ve sistemsel sezgi, bir Markov Karar Sürecinin (Markov Decision Process - MDP) deterministik bir dış iskeletle sınırlandırılmasıdır. LLM, olasılıksal bir politika (probabilistic policy $\pi(a|s)$) ile durumdan ($s$) eyleme ($a$) geçiş üretir. Ancak bu olasılıksal uzay, serbest bırakıldığında hataya çok açıktır.

Harness, bu uzayın üzerine sert kurallar (hard constraints) ve durum makineleri (finite state machines) giydirerek entropiyi düşürür. Matematiksel olarak, harness bir filtre fonksiyonu $F(a, s)$ tanımlar; eğer modelin önerdiği eylem $a$ izin verilen eylem uzayının dışındaysa veya güvenlik sınırlarını ihlal ediyorsa $F$ eylemi reddeder ve modele düzeltme sinyali (error feedback) gönderir. Bu mekanizma, açık uçlu üretimi kontrollü bir optimizasyon sürecine dönüştürür.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  A["Kullanici Istegi"] --> B["Agent Harness"]
  B --> C["LLM (Inference)"]
  C --> D{"Tool Call mi?"}
  D -- Evet --> E["Guardrail & Sandbox"]
  E --> F["Observation / Sonuc"]
  F --> B
  D -- Hayir --> G["Nihai Yanit"]
  G --> H["Kullaniciya Donus"]
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Plain LLM API Call (Saf API Çağrısı)** | Saf API tek yönlü yanıt üretirken, Harness çok turlu döngüleri, araç kullanımını ve hata yönetimini otonom yürütür. | Basit metin özetleme veya sınıflandırma işlerinde saf API; karmaşık iş akışları ve veri işleme için Harness seçilmelidir. |
| **Traditional Workflow Engine (Airflow / Temporal)** | Geleneksel motorlar tamamen deterministiktir ve önceden kodlanmış dallanmalar kullanır; Agent Harness ise LLM kararlarıyla dinamik dallanma yapar. | Adımları kesin olarak bilinen işlerde Workflow Engine; kararın verilere göre dinamik alınması gereken durumlarda Agent Harness seçilmelidir. |
| **Hardcoded Scripting (Geleneksel Kod)** | Kod esnektir ancak belirsiz doğal dil girdilerini işleyemez; Harness ise doğal dili yapılandırılmış kod yürütmeye çevirir. | Kuralları net yazılımlarda geleneksel kod; belirsiz kullanıcı niyetlerinin çözülmesi gereken alanlarda Agent Harness seçilmelidir. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
import json
from typing import List, Dict, Any

class SimpleAgentHarness:
    def __init__(self, model_client, max_steps: int = 3):
        self.client = model_client
        self.max_steps = max_steps
        self.memory: List[Dict[str, Any]] = []

    def run(self, user_prompt: str) -> str:
        # Adim 1: Kullanici girdisini hafizmiza ekleyelim
        self.memory.append({"role": "user", "content": user_prompt})
        step_count = 0

        while step_count < self.max_steps:
            step_count += 1
            print(f"--- Agent Turu: {step_count} ---")
            
            # Adim 2: LLM cagirisi yap (Mock client varsayilmistir)
            response = self.client.generate(self.memory)
            
            # Adim 3: Modelin yanitini hafizaya kaydet
            self.memory.append({"role": "assistant", "content": response})

            # Adim 4: Arac cagrisi (Tool Call) kontrolu
            if "<TOOL_CALL>" in response:
                tool_name, tool_arg = self._parse_tool(response)
                print(f"[Harness] Arac calistiriliyor: {tool_name}({tool_arg})")
                
                # Adim 5: Guvenli calistirma ve gozlem toplama
                observation = self._execute_safe_tool(tool_name, tool_arg)
                
                # Adim 6: Gozlemi modelin baglamina besle
                self.memory.append({"role": "system", "content": f"Observation: {observation}"})
            else:
                # Arac cagrisi yoksa gorev bitmistir
                return response

        return "Maksimum adim sinirina ulasildi, gorev tamamlanamadi."

    def _parse_tool(self, text: str):
        # Basit parse mantigi
        return "calculator", "2 + 2"

    def _execute_safe_tool(self, tool_name: str, arg: str) -> str:
        if tool_name == "calculator":
            return str(eval(arg)) # Guvenli ortam simulasyonu
        return "Bilinmeyen arac"
```

Yukarıdaki Pythonimplementasyonu, gerçek bir Agent Harness'ın iskeletini oluşturur. `SimpleAgentHarness` sınıfı, modelin durumunu (`memory`) yönetir ve her turda modelin çıktısını denetler.

Kodun kalbi olan `run` döngüsü, maksimum adım sayısı (`max_steps`) ile sınırlandırılmıştır; bu sayede modelin sonsuz döngüye girmesi engellenir. Model bir araç çağrısı (`<TOOL_CALL>`) talep ettiğinde, harness bu isteği yakalar, dış dünyada güvenli bir şekilde çalıştırır ve elde ettiği gözlemi sistemsel bir girdi olarak tekrar hafızaya ekleyerek döngünün akıllıca devam etmesini sağlar.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Otonom Yazılım Mühendisliği Ajanları (örneğin GitHub PR'lerini inceleyip hata düzelten sistemler)
- Kurumsal Müşteri Hizmetleri ve Veritabanı Sorgulama Asistanları
- Otomatik Güvenlik Açığı Tarama ve Sızma Testi (Pentest) Araçları
- Çok adımlı karmaşık veri analitiği ve raporlama boru hatları

### ⚠️ Ne Zaman Seçilmemeli?
- Basit metin sınıflandırma veya duygu analizi (Sentiment Analysis) projeleri
- Sıfır gecikmenin (ultra-low latency) kritik olduğu gerçek zamanlı sesli asistan sistemleri
- Deterministik ve hataya yer olmayan finansal işlem motorları (doğrudan kod tercih edilmelidir)

---

## 🚨 Üretim Ortamı Tuzakları & Çözümleri

- **Tuzak:** Sonsuz Döngü ve Token Maliyet Patlaması  
  **Çözüm:** Harness seviyesinde katı `max_steps` sınırları, toplam token bütçesi (token budget) ve erken durdurma (early stopping) mantığı kurun.

- **Tuzak:** Prompt Injection ve Yetki Aşımı  
  **Çözüm:** Modelin doğrudan ham veritabanına veya uç birimlere (shell) erişmesini engelleyin; her aracı kesin şemalar ve sandbox izolasyonu ile sınırlandırın.

- **Tuzak:** Bağlam Penceresi Şişmesi (Context Window Bloat)  
  **Çözüm:** Uzun soluklu görevlerde eski gözlem çıktılarını özetleyen (summarization memory) veya sliding-window kullanan bellek yöneticileri entegre edin.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** Bir AI Agent Harness mimarisinde model sürekli olarak aynı hatalı araç çağrısını (tool call) tekrarlıyorsa, hangi mühendislik bileşeni bu durumu en etkin şekilde çözer?

<details>
<summary>💡 Cevabı Gör</summary>

Orchestration Engine ve State Manager katmanında döngü tespiti (loop detection) mekanizması kurulmalı; aynı imza ile 2'den fazla çağrı yapıldığında harness süreci kesmeli veya modele hata mesajı (error feedback) enjekte etmelidir.

</details>

**Soru 2:** Neden agent harness'larda model çıktılarının doğrudan eval() gibi fonksiyonlarla çalıştırılması güvenlik açısından felakettir?

<details>
<summary>💡 Cevabı Gör</summary>

Çünkü LLM'ler prompt injection saldırılarına açıktır. Kötü niyetli bir kullanıcı girdisi modeli manipüle ederek harness üzerinden sunucuda istenmeyen sistem komutları (örn. 'rm -rf /') çalıştırmasını sağlayabilir. Çözüm olarak araçlar izole sandboks (Docker/Pyodide) içinde çalıştırılmalıdır.

</details>

**Soru 3:** Uzun süren çok adımlı bir agent görevinde bağlam penceresi dolduğunda performans düşüşü yaşanmaktadır. Bunu çözmek için harness mimarisinde ne tür bir strateji izlenmelidir?

<details>
<summary>💡 Cevabı Gör</summary>

Sliding window (kayan pencere) veya memory summarization (hafıza özetleme) stratejisi uygulanmalıdır. Eski detaylar silinerek veya vektör veritabanına (RAG) taşınarak özet metinler bağlamda tutulmalıdır.

</details>

**Soru 4:** Agent Harness ile geleneksel bir Workflow Engine (örn. Temporal) arasındaki temel mimari fark nedir?

<details>
<summary>💡 Cevabı Gör</summary>

Workflow Engine'ler tamamen deterministiktir ve dallanmalar önceden yazılımdadır. Agent Harness ise her adımda LLM'in olasılıksal kararlarına (Reasoning) dayanarak dinamik iş akışı üretir, ancak bu esnekliği güvenli tutmak için deterministik kurallarla sınırlandırır.

</details>

---

## 📚 Derinleşmek İçin Temel Kaynaklar

- **Building Effective Agents (Anthropic Engineering Blog)** `Dokümantasyon` — Ajans mimarileri ve harness desenleri üzerine endüstri standardı pratikleri ve tasarım kalıplarını açıklar.
- **LangChain / LangGraph Documentation & Architecture** `Açık Kaynak Repo` — Durum yönetimli (stateful) ve döngüsel agent harness'ların kod düzeyinde nasıl inşa edildiğini gösterir.
- **AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation** `Makale` — Birden fazla agent'ın bir harness altında nasıl koordine olacağını ve iletişim kuracağını akademik düzeyde inceler.

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **Tool Calling** *(Öğrenme Kuyruğuna Eklendi)*
- **Guardrails** *(Öğrenme Kuyruğuna Eklendi)*
- **[KV-Cache Optimization](kv-cache-ve-pagedattention.md)** *(Bilgi Bankasında Mevcut)*
- **State Management in LLMs** *(Öğrenme Kuyruğuna Eklendi)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
