[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=model-context-protocol)

# Model Context Protocol (MCP)

> **Kategori:** `Protokoller & Araçlar` | **Seviye:** `İleri` | **Tarih:** `2026-12-06` | **Kaynak:** 🎯 Özel İstek ('Bunu Öğret')

> 💡 **Tek Cümlede:** LLM'lerin dış veri kaynaklarına ve araçlara güvenli, standartlaştırılmış ve ölçeklenebilir bir şekilde bağlanmasını sağlayan açık bir protokoldür.

*Bağlam: Kullanıcı isteği ('Bunu Öğret')*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Yazılım dünyasında USB standardı çıkmadan önce her cihazın (fare, klavye, yazıcı) kendine has, üreticiye özel portları ve kabloları olduğunu hayal edin. Yeni bir cihaz bağlamak için özel bir adaptör yazmanız gerekirdi; bu da tam bir entegrasyon cehennemi yaratırdı. Model Context Protocol (MCP), LLM ekosistemi için tam anlamıyla evrensel bir USB-C portu görevi görür. Nasıl ki USB-C standardı sayesinde herhangi bir çevre birimini herhangi bir bilgisayara takıp çalıştırabiliyorsanız, MCP de Claude, GPT veya yerel open-source modeller gibi herhangi bir LLM'in (Host), veritabanlarından dosya sistemlerine, GitHub'dan Slack'e kadar her türlü dış servisle (Client/Server mimarisiyle) tek ve ortak bir protokol üzerinden konuşmasını sağlar.

---

## ⚙️ Derinlemesine Mühendislik Özeti

Model Context Protocol (MCP), Anthropic tarafından geliştirilen ve LLM uygulamalarının dış dünya ile iletişim kurma biçimini kökten değiştiren istemci-sunucu (Client-Server) tabanlı bir iletişim standardıdır. Geleneksel yaklaşımlarda her LLM sağlayıcısı (OpenAI, Anthropic, Google) kendi Tool Calling API spesifikasyonlarını, JSON şema formatlarını ve fonksiyon yürütme döngülerini dayatır. Bu durum, geliştiricilerin her model değişimi veya yeni veri kaynağı entegrasyonu için özel sarmalayıcılar (wrappers) ve köprü yazılımlar yazmasını zorunlu kılar. MCP ise bu karmaşıklığı soyutlayarak Host (LLM'i çalıştıran uygulama), Client (protokolü yöneten aracı katman) ve Server (veriyi veya aracı sunan mikroservis) katmanları arasında standartlaştırılmış JSON-RPC tabanlı bir mesajlaşma katmanı kurar.

Çalışma zamanı (Inference/Runtime) aşamasında, bir LLM kullanıcının girdisini işlerken dış bir kaynağa ihtiyaç duyduğunda, istek Host tarafından MCP Client'a yönlendirilir. Client, hedef MCP Server ile kurduğu standart bağlantı (genellikle Stdio veya SSE - Server-Sent Events üzerinden) vasıtasıyla dinamik olarak veri, kaynak (Resources) veya çalıştırılabilir araç (Tools) listesini sorgular. Model, bu standart şemaları doğrudan bağlam penceresine (Context Window) dahil ederek bir Tool Call tetikler. MCP Sunucusu bu isteği alır, güvenli bir sandviç (sandbox) veya yetkilendirilmiş ortamda çalıştırır ve çıktıyı yine standart MCP formatında geri döndürür. Bu mimari, eğitim (Training) aşamasından tamamen bağımsızdır; tamamen çıkarım anındaki (Inference) bağlam zenginleştirme (Context Augmentation) ve Retrieval-Augmented Generation (RAG) süreçlerini standardize eder.

Bellek, gecikme (Latency) ve maliyet dinamikleri açısından MCP, monolitik ve hantal ajan mimarilerine kıyasla devasa avantajlar sunar. Her veri kaynağı için ayrı API istemcileri yazmak yerine, hafif ve modüler MCP sunucuları ayağa kaldırılır. Bu sunucular, KV-Cache optimizasyonunu bozmadan, modelin bağlam penceresine sadece gerektiği an nokta atışı veri beslemesi yapar. Gecikme, yerel süreçlerde (stdio) milisaniyelere indirgenirken, ağ tabanlı SSE bağlantılarında ise mimari esneklik kazanır. Güvenlik açısından, her MCP sunucusu izole bir süreçte çalıştığı için LLM'in doğrudan ana bilgisayarın dosya sistemine veya veritabanına sınırsız erişimini engeller; yetkilendirme sınırları protokol katmanında kesin olarak çizilir.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

Endüstrideki en büyük darboğaz, her yeni LLM uygulamasının veri silolarına (Slack, PostgreSQL, Jira, File System) erişmesi için özel entegrasyon kodları yazma zorunluluğudur (N x M entegrasyon karmaşıklığı). MCP, bu karmaşıklığı N+M maliyetine indirgeyerek geliştiricilerin ajan tabanlı sistemleri haftalar değil dakikalar içinde kurmasını ve ölçeklemesini sağlar.

---

## 🧩 Temel Yapı Taşları (Core Components)

### 🔹 MCP Host
- **Rolü:** LLM'i barındıran ve kullanıcı etkileşimini yöneten ana uygulama katmanı.
- **Detay:** Claude Desktop veya özel bir LLM uygulaması gibi, kullanıcı girdilerini alan, modelin çıkarım döngüsünü yürüten ve MCP Client'ları koordine eden ana süreçtir.

### 🔹 MCP Client
- **Rolü:** Host ile MCP Server arasında köprü kuran iletişim ve güvenlik yöneticisi.
- **Detay:** Sunucularla olan bağlantıları (stdio veya HTTP/SSE) yönetir, yetkilendirme kurallarını uygular ve modelin talep ettiği araç çağrılarını ilgili sunucuya iletir.

### 🔹 MCP Server
- **Rolü:** Dış veri kaynaklarını veya araçları standart MCP protokolüyle dışarı açan servis.
- **Detay:** Belirli bir yeteneği (örn. PostgreSQL veritabanı sorgulama veya yerel dosya okuma) sarmalayan, JSON-RPC üzerinden istekleri dinleyen hafif ve bağımsız bir süreçtir.

### 🔹 Resources
- **Rolü:** LLM'e okunabilir veri akışı sağlayan statik veya dinamik içerik birimleri.
- **Detay:** Dosyalar, API yanıtları veya veritabanı kayıtları gibi modelin bağlamına (context) eklenebilecek URI tabanlı veri kaynaklarını temsil eder.

### 🔹 Tools
- **Rolü:** LLM'in dış dünyada eylem gerçekleştirmesini sağlayan çalıştırılabilir fonksiyonlar.
- **Detay:** Modelin argüman üreterek tetiklediği, yan etki (side-effect) yaratabilen (örn. e-posta göndermek, veritabanına kayıt atmak) yürütülebilir kod bloklarıdır.

### 🔹 Prompts
- **Rolü:** Sunucu tarafından önceden tanımlanmış ve istemciye sunulan şablon komutlar.
- **Detay:** Kullanıcıların veya modellerin belirli iş akışlarını standartlaştırmak için sunucudan çekebileceği tekrar kullanılabilir prompt şablonlarıdır.

---

## 🔄 Adım Adım Çalışma Akışı

1. Adım 1: Kullanıcı, MCP Host (örn. Claude Desktop) üzerinde bir istek başlatır.
2. Adım 2: Host, konfigüre edilmiş MCP Client'lar aracılığıyla bağlı olan tüm MCP Server'lardan mevcut Tools ve Resources listesini keşfeder (Discovery).
3. Adım 3: LLM, kullanıcının girdisini ve keşfedilen bu araçların şemalarını analiz ederek bir Tool Call (Araç Çağrısı) kararı verir.
4. Adım 4: MCP Client, modelin ürettiği JSON-RPC isteğini alır ve ilgili MCP Server'a güvenli kanal (stdio/SSE) üzerinden iletir.
5. Adım 5: MCP Server isteği çalıştırır (örn. SQL sorgusu atar veya dosya okur) ve sonucu JSON-RPC yanıtı olarak Client'a geri döndürür.
6. Adım 6: Client veriyi Host'a iletir, LLM sonucu bağlama ekleyerek son kullanıcı yanıtını sentezler.

---

## 📐 Mekanik & Matematiksel Sezgi

Model Context Protocol'ün arkasındaki temel sistemsel sezgi, 'Separation of Concerns' (Sorumlulukların Ayrılması) prensibinin LLM ajan mimarilerine uygulanmasıdır. Geleneksel yaklaşımlarda LLM, hem mantık yürütme motoru hem de entegrasyon katmanı olarak görev yapar; bu da bağlam penceresinin (Context Window) gereksiz API dökümantasyonları ve özel kod sarmalayıcılarıyla kirletilmesine, dolayısıyla dikkat mekanizmasının (Attention Mechanism) performansının düşmesine yol açar.

MCP, veri ve araç mantığını LLM'in zihninden fiziksel olarak izole eder. Model, sadece 'ne yapmak istediğini' (Intent) belirten soyut bir JSON şeması üretir; protokol katmanı bu niyeti alır, harici sunucularda çalıştırır ve sadece saf 'sonucu' modele geri verir. Bu mekanizma, modelin token maliyetini düşürür, halüsinasyon riskini azaltır ve sistemin genel gecikmesini (Latency) optimize eder çünkü model her veri kaynağının tüm iç yapısını bilmek zorunda kalmaz, sadece arayüzü (Interface) bilir.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  A["User Input"] --> B["MCP Host (LLM App)"]
  B --> C["MCP Client"]
  C --> D["stdio / SSE Transport"]
  D --> E["MCP Server 1 (Database)"]
  D --> F["MCP Server 2 (FileSystem)"]
  E --> G["Execute SQL"]
  F --> H["Read File"]
  G --> C
  H --> C
  C --> B
  B --> I["Final LLM Response"]
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **OpenAI Function Calling / Tool Use API** | OpenAI API'ye özeldir ve model sağlayıcıya bağımlıdır (Vendor Lock-in). MCP ise ekosistemden bağımsız, açık bir protokoldür ve herhangi bir modelle (yerel veya bulut) çalışabilir. | Tek bir sağlayıcının (örn. sadece OpenAI) modelleriyle hızlı bir prototip yapıyorsanız Function Calling yeterlidir; ancak çoklu model desteği ve standartlaştırılmış yerel/uzak veri entegrasyonu gerekiyorsa kesinlikle MCP seçilmelidir. |
| **Traditional LangChain / LlamaIndex Tools** | LangChain araçları Python kodunun içine sıkıca gömülüdür (Monolithic Python process). MCP ise araçları dışsal, dile ve ortama bağımsız mikroservisler (Node.js, Python, Go vb.) olarak çalıştırır. | Python ekosisteminde hızlıca tekil ajanlar geliştirirken LangChain araçları kullanılabilir; ancak çoklu dil desteği, güvenlik izolasyonu ve kurumsal düzeyde yeniden kullanılabilir servis mimarisi için MCP şarttır. |
| **Direct REST API / OpenAPI Integration** | REST API'ler statiktir ve LLM'lerin dinamik olarak keşfetmesi için ek kodlama (RAG over docs) gerektirir. MCP ise araç ve kaynak keşfini (Discovery) protokole natif olarak entegre eder. | Sabit ve bilinen birkaç uç noktaya istek atılacaksa REST API yeterlidir; modelin dinamik olarak yetenek keşfetmesi ve bağlam güncellemesi yapması isteniyorsa MCP tercih edilmelidir. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
import asyncio
from mcp.server import Server
import mcp.server.stdio
import mcp.types as types

# MCP Sunucu örneğini başlatıyoruz
app = Server("enterprise-system-metrics-server")

@app.list_resources()
async def handle_list_resources() -> list[types.Resource]:
    """Modelin erişebileceği statik veya dinamik veri kaynaklarını listeler."""
    return [
        types.Resource(
            uri="metrics://system/cpu_load",
            name="CPU Load Metrics",
            description="Real-time server CPU utilization percentage",
            mimeType="application/json"
        )
    ]

@app.read_resource()
async def handle_read_resource(uri: str) -> str:
    """Belirtilen URI'ye ait gerçek veriyi döndürür."""
    if uri == "metrics://system/cpu_load":
        # Gerçek bir sistemde burada psutil veya veritabanı sorgusu olur
        return '{"cpu_usage_percent": 42.5, "status": "healthy"}'
    raise ValueError(f"Resource not found: {uri}")

@app.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """Modelin tetikleyebileceği çalıştırılabilir araçları tanımlar."""
    return [
        types.Tool(
            name="restart_service",
            description="Restarts a designated backend microservice securely.",
            inputSchema={
                "type": "object",
                "properties": {
                    "service_name": {
                        "type": "string",
                        "description": "The name of the service to restart"
                    }
                },
                "required": ["service_name"]
            }
        )
    ]

@app.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """Araç çağrıldığında çalışacak iş mantığı."""
    if name == "restart_service":
        svc = arguments.get("service_name")
        # Güvenlik ve yetkilendirme kontrolleri burada yapılır
        return [types.TextContent(type="text", text=f"Successfully restarted service: {svc}")]
    raise ValueError(f"Tool not found: {name}")

async def main():
    # Stdio transport üzerinden Host ile haberleşmeyi başlat
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    async asyncio.run(main())
```

Yukarıdaki Python kodu, resmi `mcp` SDK'sını kullanarak sıfırdan tam teşekküllü bir MCP Sunucusunun nasıl yazılacağını gösterir. Kodun ilk bölümünde, `Server` nesnesi tanımlanarak sunucuya benzersiz bir kimlik atanır. `@app.list_resources` ve `@app.read_resource` dekoratörleri, LLM'in sistem metrikleri gibi verilere güvenli bir URI şeması (`metrics://system/cpu_load`) üzerinden nasıl erişebileceğini standartlaştırır.

İkinci bölümde ise `@app.list_tools` ve `@app.call_tool` dekoratörleri kullanılarak modelin dış dünyada eylem gerçekleştirmesi (bu örnekte bir servisi yeniden başlatması) sağlanmıştır. `inputSchema` alanı, JSON Schema standardına uygun olarak modelin hangi argümanları üretmesi gerektiğini kesin bir şekilde sınırlar. `main` fonksiyonu içerisindeki `stdio_server` mekanizması, sunucunun ana LLM Host uygulamasıyla standart Girdi/Çıktı akışları üzerinden sıfır ağ gecikmesiyle, güvenli bir alt süreç (subprocess) olarak haberleşmesini temin eder.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Kurumsal veri ambarlarına (Snowflake, PostgreSQL) güvenli ve doğrudan LLM tabanlı analitik sorgular atılması.
- Yerel dosya sistemlerinde (Local File System) geliştiricinin izniyle kod tabanı tarama ve refactoring işlemleri yapılması.
- GitHub, Jira ve Slack gibi popüler geliştirici araçlarının tek bir MCP Host (Claude Desktop vb.) altında birleştirilmesi.
- Bulut altyapı (AWS/K8s) loglarının dinamik olarak toplanıp model bağlamına beslenerek hata ayıklama (Debugging) otomasyonu.

### ⚠️ Ne Zaman Seçilmemeli?
- Yüksek frekanslı ve düşük gecikmeli milisaniye altı gerçek zamanlı veri akış gereksinimleri (örn. yüksek frekanslı finansal borsa trading sistemleri).
- LLM kullanımının tamamen devre dışı olduğu, saf kural tabanlı deterministik otomasyon scriptleri.
- Çok kısıtlı kaynaklara sahip gömülü sistemler (Embedded Systems) üzerinde ağır protokol katmanları çalıştırmak maliyetli olabilir.

---

## 🚨 Üretim Ortamı Tuzakları & Çözümleri

- **Tuzak:** Yetkilendirme ve Güvenlik Sınırlarının İhmal Edilmesi  
  **Çözüm:** MCP sunucularının çalıştığı süreçlere (processes) kati işletim sistemi düzeyinde kullanıcı yetkileri (RBAC) ve sandboxing (Docker/Container) uygulanmalıdır. Modelin her aracı çalıştırmasına körü körüne izin verilmemeli, kritik araçlar için insan onay mekanizması (Human-in-the-loop) konulmalıdır.

- **Tuzak:** stdio Transport Kullanırken Hatalı Loglama Yapılması  
  **Çözüm:** stdio tabanlı MCP sunucularında standart çıktı (`stdout`) kanalı sadece JSON-RPC protokol mesajları için rezerve edilmelidir. Kod içinde `print()` veya debug logları doğrudan stdout'a basılırsa protokol bozulur; tüm loglamalar `stderr` kanalına yönlendirilmelidir.

- **Tuzak:** Bağlam Penceresinin (Context Window) Kaynak Verileriyle şişirilmesi  
  **Çözüm:** Resources üzerinden çekilen büyük veri setleri doğrudan model bağlamına basılmamalıdır. Özetleme (Summarization), paginasyon veya vektör arama katmanları araya konularak sadece ilgili chunk'lar modele sunulmalıdır.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** Bir geliştirici, MCP sunucusunda `print('Debug message')` komutunu kullanarak hata ayıklama yapmaktadır ve Claude Desktop istemcisi sunucuyla bağlantı hatası vermektedir. Bu sorunun kök nedeni nedir?

<details>
<summary>💡 Cevabı Gör</summary>

stdio tabanlı MCP iletişiminde `stdout` kanalı tamamen JSON-RPC protokol mesajlaşması için kullanılır. Standart `print()` fonksiyonu çıktıyı `stdout`'a bastığı için protokol akışı bozulmuştur. Çözüm, tüm logların `sys.stderr` kanalına yazılmasıdır.

</details>

**Soru 2:** MCP mimarisinde 'Resources' ve 'Tools' arasındaki temel mimari fark nedir?

<details>
<summary>💡 Cevabı Gör</summary>

Resources, modelin salt okunur (read-only) veri akışları veya dosyalar elde etmesi için URI tabanlı kaynaklardır (veri çekme). Tools ise modelin parametre vererek çalıştırdığı ve dış dünyada yan etki (side-effect) yaratabilen yürütülebilir fonksiyonlardır (eylem gerçekleştirme).

</details>

**Soru 3:** Neden her veritabanı veya API için özel bir LLM entegrasyon kodu yazmak yerine MCP tercih edilmelidir?

<details>
<summary>💡 Cevabı Gör</summary>

Özel entegrasyonlar N x M karmaşıklığı yaratır ve model sağlayıcıya bağımlılık (vendor lock-in) oluşturur. MCP, standartlaştırılmış bir protokol sunarak herhangi bir MCP Sunucusunun herhangi bir MCP Host/Client ile ek kod yazmadan çalışmasını sağlar (N+M maliyeti).

</details>

**Soru 4:** Üretim ortamında bir MCP sunucusu üzerinden dosya silme aracı (Tool) sunulurken karşılaşılan en büyük güvenlik riski nedir ve nasıl mitigation yapılır?

<details>
<summary>💡 Cevabı Gör</summary>

En büyük risk Prompt Injection saldırılarıdır; kötü niyetli bir kullanıcı girdisi modelin kandırılarak izinsiz dosya silme aracını tetiklemesine yol açabilir. Çözüm, araç içinde katı girdi validasyonu yapmak, dosya yollarını sandbox içinde sınırlamak ve kritik araçlar için mutlaka 'Human-in-the-loop' onay mekanizması zorunlu kılmaktır.

</details>

---

## 📚 Derinleşmek İçin Temel Kaynaklar

- **Model Context Protocol Official Specification** `Dokümantasyon` — Protokolün tüm mimari detaylarını, JSON-RPC şemalarını ve taşıma katmanı (Transport Layer) kurallarını kaynağından öğrenmek için temel kılavuzdur.
- **Anthropic MCP GitHub Organization (Official SDKs & Servers)** `Açık Kaynak Repo` — Python, TypeScript ve popüler servisler (PostgreSQL, Slack, GitHub) için yazılmış resmi referans sunucu implementasyonlarını incelemek için en iyi kaynaktır.
- **Building Effective Agents (Anthropic Research)** `Makale` — Modern ajan mimarilerinde modülerliğin, araç kullanımının ve protokollerin ajan performansına etkisini derinlemesine ele alır.

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **Tool Calling & Function Calling** *(Öğrenme Kuyruğuna Eklendi)*
- **Agentic Workflows & Harness** *(Öğrenme Kuyruğuna Eklendi)*
- **Retrieval-Augmented Generation (RAG)** *(Öğrenme Kuyruğuna Eklendi)*
- **JSON-RPC Protocol** *(Öğrenme Kuyruğuna Eklendi)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
