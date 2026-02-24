---

# **MAPA DA MINA (Execução até submissão)**

## **Visão geral dos “pilares” do que precisa existir**

1. **Demo funcionando** (mesmo que simples): texto → extração → checklist → feedback → reescrita

2. **Regras/checklist documentados** (o que você já tem)

3. **Dataset sintético mínimo \+ pipeline** (nem que seja 200–400 exemplos)

4. **Uso do MedGemma no core** (sem isso, não vale)

5. **Notebook/Repo reprodutível** (Kaggle Notebook ou GitHub \+ instruções)

6. **Vídeo** mostrando: problema → solução → demo → impacto → ética

---

# **FASE 0 — Preparação de ambiente (2–4h)**

### **0.1 Criar/confirmar contas e acessos (20–40 min)**

* Conta Kaggle (se ainda não tiver)

* Confirmar acesso à competição MedGemma Impact Challenge (clicar “Join”)

* Verificar permissões de notebook (internet, GPU) — Kaggle muda isso por competição

   **Saída:** você consegue abrir um notebook e rodar um “hello world”.

### **0.2 Escolher “onde roda o quê” (decisão simples, 15 min)**

**Recomendação (prazo):**

* **Kaggle Notebook**: fine-tuning (se rolar), e principalmente **inference demo com MedGemma** (porque fica “nativo” do desafio)

* **VPS**: scraping/geração de dataset/QA e dev do protótipo web/local

* **Local (Mac)**: gravação do vídeo \+ edição básica

OpenClaw: ótimo se ajudar; **mas não pode ser dependência**. Use como turbo, não como base.

### **0.3 Criar um repositório “submission-ready” (30–60 min)**

Estrutura mínima:

* README.md (setup \+ como rodar)

* notebooks/ (Kaggle notebook exportado ou link)

* data/ (se puder publicar; se não, gera on-the-fly)

* checklist\_v1.yaml

* schema\_v1.json

* rules\_engine.py

* app.py (demo simples)

* requirements.txt

**Saída:** repo “limpo” e organizável.

---

# **FASE 1 — Congelar checklist \+ regras (1–2h)**

### **1.1 Consolidar artefatos em arquivos (45–90 min)**

* checklist\_v1.yaml (já geramos)

* schema\_v1.json (já geramos)

* rules\_engine.py (transformar pseudo-código em código real mínimo)

* examples/dataset\_seed.jsonl (os 10 exemplos)

**Saída:** motor de regras rodando localmente com os 10 exemplos.

### **1.2 Teste rápido “de sanidade” (15–30 min)**

* Rodar 10 exemplos → garantir:

  * score de completude

  * missing\_fields

  * ação APROVAR/DEVOLVER

     **Saída:** prints/JSON bonitos (isso vira frame do vídeo).

---

# **FASE 2 — Dataset sintético (4–8h)** 

# **alto impacto**

### **2.1 Gerar dataset V1 (2–4h)**

Meta realista pra hackathon:

* **N=300** exemplos

  * 150 completos

  * 150 incompletos (adversariais)

* Distribuição:

  * 40% Catarata

  * 25% Glaucoma

  * 25% Retina\_DM

  * 10% Pediatria/DMRI

Como gerar (rápido):

* Template por fila \+ variações de linguagem

* Misturar “texto bom” \+ “texto bagunçado”

* O motor de regras calcula rótulos (missing\_fields, score)

**Ferramentas:**

* VPS \+ python script

* Antigravity \+ Opus para gerar blocos de textos (batch)

* OpenClaw se estiver estável

**Saída:** dataset\_v1.jsonl validado pelo schema.

### **2.2 QA automático do dataset (1–2h)**

* Validar JSON Schema (jsonschema)

* Estatísticas rápidas:

  * média do score

  * top missing fields

  * distribuição por fila

* Garantir que exemplos incompletos são realmente incompletos (nada de “label leak”)

**Saída:** qa\_report.md (pode ser simples) \+ gráfico/tabela (opcional).

---

# **FASE 3 — MedGemma no loop (3–8h)**

Aqui tem duas trilhas: **A (obrigatória)** e **B (nice-to-have)**.

## **3A — Inference com MedGemma (obrigatório) (2–4h)**

Objetivo: provar que o modelo está sendo usado para:

* extrair campos estruturados (JSON)

* sugerir rewrite

* ou ambos

**Plano mínimo:**

* Kaggle notebook que:

  1. carrega MedGemma 4B (ou a variante indicada pela competição)

  2. recebe texto\_solicitacao

  3. pede ao modelo um JSON extracted no formato do schema (ou parcial)

  4. roda rules\_engine no output e gera checklist \+ feedback

  5. pede ao modelo “rewrite justificativa” usando missing\_fields

**Saída:** Notebook rodando “fim a fim” em 2–3 exemplos.

## **3B — Fine-tuning (opcional) (6–12h, pode estourar)**

Se você fizer, faça de forma **minimamente invasiva**:

* LoRA/QLoRA

* dataset pequeno (200–400)

* objetivo: melhorar “extração JSON” e “seguimento do checklist”

**Gatilho de decisão (prazo):**

* Se até **21/02 18:00** você não tiver inference estável, **cancele fine-tuning**.

* Se inference estiver ok e sobrar tempo, tenta.

**Saída:** pesos LoRA \+ comparação antes/depois em 10 prompts.

---

# **FASE 4 — Protótipo (UI) (2–6h)**

### **4.1 UI mínima (1–2h)**

Pode ser:

* Streamlit

* Gradio

* Next.js simples

* até uma página HTML \+ fetch

Mas o que importa é mostrar:

* entrada do texto

* checklist (7/10)

* missing\_fields

* rewrite final

**Saída:** demo rodando no VPS (ou local) e gravável.

### **4.2 “Modo vídeo” (1–2h)**

Adicionar:

* botão “carregar exemplo incompleto”

* botão “corrigir automaticamente”

* output bem legível

Isso vale ouro no vídeo.

---

# **FASE 5 — Documentação e submissão (3–6h)**

### **5.1 README e “narrativa de jurado” (1–2h)**

Incluir:

* problema real (devolução por CDM)

* por que Oftalmo

* arquitetura híbrida (LLM extrai, regras validam)

* por que **score de completude** e não “probabilidade”

* ética (não diagnostica, não decide)

* como rodar

* limitações \+ próximos passos (áudio/transcrição como visão)

### **5.2 Vídeo (2–4h)**

Estrutura “impossível dar errado” (3–5 min):

1. O problema (SISREG devolve por falta de info)

2. O insight (regulação ≠ diagnóstico)

3. A solução (copiloto que garante CDM \+ treina protocolo)

4. Demo (antes/depois com 2 exemplos)

5. Impacto (menos retrabalho, menos fila perdida)

6. Responsabilidade (humano no controle \+ regras transparentes)

### **5.3 Submissão (30–60 min)**

* Confirmar exigências (arquivo, link, notebook, vídeo)

* Verificar “uso de MedGemma” explicitamente

* Enviar com folga (não no último minuto)

---

# **Duas estratégias possíveis (pra você escolher sem travar)**

## **Estratégia 1 — “Entrega garantida” (recomendada)**

* Sem fine-tuning

* Inference MedGemma \+ regras \+ dataset \+ UI \+ vídeo

* Tudo demonstrável e reprodutível

**Tempo mínimo total:** \~14–22h de execução focada

## **Estratégia 2 — “Ambiciosa” (só se tudo estiver estável)**

* Tudo acima \+ LoRA rápido

* Comparativo antes/depois

**Tempo mínimo total:** \~22–34h (risco alto)

---

# **Como usar OpenClaw / Antigravity sem travar**

### **Use OpenClaw para tarefas “lote e pipeline”**

* gerar variações de textos (batch)

* validar schema \+ gerar QA report

* produzir README draft

* criar scripts

### **Use Antigravity/Opus como “IDE humana”**

* quando o OpenClaw estiver bugado

* para depurar erros e ver histórico

* para iterar rápido em código

Regra prática: se uma tarefa emperrar **\>20 minutos** numa ferramenta, troca de ferramenta.  
---

# **Próximo passo imediato (agora, de madrugada)**

Sem exagero: faça só isso agora:

1. **Criar o repo e a estrutura** (15 min)

2. **Salvar checklist/schema/rules\_engine skeleton** (30–45 min)

3. **Rodar os 10 exemplos** e salvar o output (15 min)

Depois dorme. Amanhã você acorda com “sistema vivo”.

---

Se você quiser, eu posso te devolver já no próximo turno:

* um rules\_engine.py “de verdade” (não pseudo), pronto pra rodar

* um generate\_dataset.py que cria 300 exemplos usando templates \+ ruído

* um validate\_dataset.py (jsonschema \+ stats)

Você me diz qual desses três você quer primeiro e eu te entrego na ordem mais eficiente.

