[← AI Kavramlar Ansiklopedisi](README.md) · [🌐 İnteraktif Öğrenme Portalı](https://themuhammedguler.github.io/ai-tech-radar/#concept=ai-agent-harness)

# AI Agent Harness

> **Kategori:** `Ajanlar & Harness` | **Seviye:** `Orta` | **Tarih:** `2026-12-06` | **Kaynak:** 🎯 Özel İstek ('Bunu Öğret')

> 💡 **Tek Cümlede:** LLM'leri bağımsız, güvenli ve döngüsel çalışan otonom yazılım ajanlarına dönüştüren kontrol, bağlam ve araç (Tool Calling) yönetim katmanıdır.

*Bağlam: Kullanıcı isteği ('Bunu Öğret')*

---

## 🎯 Sezgisel Analoji (Hiç Bilmeyene)

Düşünün ki elinizde son derece güçlü ama sadece anlık komutlarla çalışan, hafızası zayıf ve dış dünya ile doğrudan bağlantısı olmayan dahi bir beyin (LLM) var. AI Agent Harness, bu beyne bir vücut, eller (Tool Calling), kısa/uzun süreli hafıza, bir koç (State Management) ve güvenlik sınırları giydiren otonom bir araba şasisidir. Beyin sadece 'ne' yapılacağını söyler, Harness ise direksiyonu kırar, gazı ayarlar ve yolu kontrol eder.

---

## ⚙️ Derinlemesine Mühendislik Özeti

AI Agent Harness, LLM'in tek yönlü text-in/text-out döngüsünü kırarak onu otonom bir ReAct (Reason+Act) döngüsüne sokan yazılım mimarisidir. Temelde modelin çıktısını parse eder, fonksiyona dönüştürür (Tool Calling), dönen çıktıyı tekrar modelin Context Window'una enjekte eder ve bir sonraki adıma karar vermesini sağlar. Bu süreçte Loop Detection, Cost Tracking, Memory Management ve Sandboxed Execution gibi kritik mühendislik bileşenlerini yönetir.

Sistem mimari olarak State Machine mantığıyla çalışır. LLM sonsuz bir döngüye girmesin diye maksimum adım sayısı (Max Iterations) belirlenir, hata durumlarında Exception Handling mekanizmaları devreye girer ve modelin dış dünya ile etkileşimi sıkı bir şekilde kısıtlanır. Harness, saf yapay zeka modelini kurumsal seviyede güvenilir bir yazılım bileşenine dönüştüren köprüdür.

---

## 🚀 Neden Önemli? Hangi Problemi Çözer?

Bugün hiçbir LLM ham haliyle bir veritabanını güncelleyemez, unit test yazıp çalıştıramaz veya bir API'yi güvenle çağıramaz. AI Agent Harness, yapay zekanın hallucination (varsayım) yapmasını engelleyen, maliyeti kontrol altında tutan ve deterministik olmayan çıktıları deterministik yazılım iş akışlarına bağlayan vazgeçilmez bir mühendislik katmanıdır.

---

## 🗺️ Mimari & Akış Diyagramı

```mermaid
flowchart TD
  A["User Prompt"] --> B["Agent Harness (Loop)"]
  B --> C["LLM (Reasoning)"]
  C --> D{"Tool Calling?"}
  D -- Evet --> E["Tool Execution (Sandboxed)"]
  E --> B
  D -- Hayır --> F["Final Response to User"]
```

---

## ⚖️ Alternatiflerle Karşılaştırma

| Alternatif | Temel Fark | Ne Zaman Hangisi Seçilmeli? |
|------------|------------|-----------------------------|
| **Klasik LLM API Çağrısı (Zero-Shot / Few-Shot)** | Tek seferlik request-response mantığıyla çalışır; döngü, hafıza ve otomatik hata düzeltme (Self-Correction) yoktur. | Basit metin üretimi, çeviri veya özetleme gibi durumlarda tercih edilmelidir. |
| **LangChain / LlamaIndex Hazır Agent Framework'leri** | Çok genel amaçlıdır ve genellikle abstraction leak (soyutlama sızıntısı) sorunlarına yol açar. Agent Harness ise özel iş mantığına göre sıfırdan yazılan kontrollü bir yapıdır. | Kurumsal düzeyde düşük Latency, yüksek güvenlik ve tam kontrol gerektiğinde özel Harness yazılmalıdır. |

---

## 💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)

```python
import json

class SimpleAgentHarness:
    def __init__(self, model, tools, max_iterations=5):
        self.model = model
        self.tools = tools
        self.max_iterations = max_iterations

    def run(self, prompt):
        messages = [{"role": "user", "content": prompt}]
        for _ in range(self.max_iterations):
            response = self.model.generate(messages)
            messages.append(response)
            
            if not response.get("tool_call"):
                return response["content"]
                
            tool_name = response["tool_call"]["name"]
            tool_args = response["tool_call"]["args"]
            
            # Tool execution in harness control
            result = self.tools[tool_name](**tool_args)
            messages.append({"role": "tool", "content": json.dumps(result)})
            
        return "Max iterations reached without completion."
```

Yukarıdaki kod, temel bir Agent Harness'ın ReAct döngüsünü simüle eder. Model her adımda bir Tool Calling isteyip istemediğini söyler, Harness bu isteği alır, güvenli bir şekilde Python fonksiyonunu çalıştırır ve sonucu tekrar modele vererek döngüyü sürdürür.

---

## 🌍 Gerçek Dünya Kullanımı & Trade-off'lar

### ✅ Nerede Kullanılır?
- Otonom Yazılım Mühendisliği (Örn. GitHub PR inceleyen ve bug çözen ajanlar)
- Kurumsal RAG ve Veritabanı Sorgulama Asistanları
- Otomatik QA ve Test Koşturan E2E Test Ajanları

### ⚠️ Ne Zaman Seçilmemeli?
- Çok basit ve statik veri işleme süreçlerinde aşırı mühendislik (over-engineering) yaratır.
- Gerçek zamanlı (<100ms) yanıt süresi gereken sistemlerde loop maliyeti nedeniyle kullanılmaz.

---

## 🧪 Kendini Test Et (Senaryo Soruları)

**Soru 1:** AI Agent Harness kullanmanın en temel güvenlik ve mimari avantajı nedir?

<details>
<summary>💡 Cevabı Gör</summary>

LLM'in sonsuz döngüye girmesini (Infinite Loop) önlemek, Context Window şişmesini yönetmek ve dış dünya ile etkileşimleri (Tool Calling) kontrollü bir Sandbox içinde çalıştırmaktır.

</details>

**Soru 2:** Klasik bir API çağrısı ile Agent Harness arasındaki en belirgin akış farkı nedir?

<details>
<summary>💡 Cevabı Gör</summary>

Klasik API tek yönlüdür (Request -> Response). Agent Harness ise çok adımlı bir ReAct döngüsüdür; modelin çıktısına göre araçlar çalıştırılır ve sonuçlar modele geri beslenerek süreç sonuca ulaşana kadar tekrarlanır.

</details>

---

## 🔗 Sırada Ne Var? (Bağlantılı Kavramlar)

- **ReAct Pattern** *(Öğrenme Kuyruğuna Eklendi)*
- **Tool Calling** *(Öğrenme Kuyruğuna Eklendi)*
- **Context Window Management** *(Öğrenme Kuyruğuna Eklendi)*

---
*Bu rehber `AI & Tech Daily Radar` otonom öğrenme motoru tarafından Masterclass AI Mühendisi seviyesinde üretilmiştir.*
