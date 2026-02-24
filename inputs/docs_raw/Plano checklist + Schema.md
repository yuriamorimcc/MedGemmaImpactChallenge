## **1\) Checklist Oftalmológico V1 (MVP) — núcleo universal**

Esse é o checklist que deve rodar **sempre** no protótipo, independente da fila.

### **1.1 Validações universais (mínimo absoluto)**

1. **Sintaxe mínima**: justificativa clínica com um mínimo de conteúdo (ex.: “≥ 20 caracteres” para evitar lixo/placeholder). 

2. **Acuidade Visual (AV) quantitativa**: detectar padrão numérico compatível (Snellen “20/xx”, decimal “0,x” etc.). 

3. **Lateralidade**: OD / OE / AO. 

4. **Tempo de evolução (cronicidade)**: “há X dias/meses/anos”, “início súbito”, etc. 

### **1.2 Regras condicionais (gatilhos de completude)**

5. **Regra Glaucoma / Pressão**: se menciona “glaucoma” ou “pressão”, então exigir valor numérico de PIO (mmHg). 

6. **Regra Diabetes / DM**: se menciona “diabetes/DM”, então exigir achados de fundoscopia/retina (ou menção explícita de avaliação de fundo de olho). 

Observação importante: o relatório aponta que os itens “AV quantitativa”, “tempo de evolução” e “lateralidade” são justamente a base do CDM na oftalmo.   
---

## **2\) Checklist por fila (para gerar dataset bom)**

Aqui é onde você ganha “riqueza” e cria exemplos sintéticos supervisionados que fazem sentido.

### **2.1 Catarata (e pós-catarata)**

* AV quantitativa \+ lateralidade \+ tempo

* **Impacto funcional** (AVDs: ler/dirigir/reconhecer)

* **Não melhora com correção/refração**

* Se “pós-catarata”: data/local da cirurgia anterior (se estiver no texto)

   *(O relatório descreve omissão de AV e impacto funcional como motivo normativo de devolução em exemplos simulados.)* 

### **2.2 Glaucoma**

* AV \+ lateralidade \+ tempo

* **PIO numérica** (gatilho obrigatório) 

* **Disco óptico / escavação** (se presente)

* **Colírios em uso** (se presente)

### **2.3 Retina / Retinopatia diabética**

* AV \+ lateralidade \+ tempo

* Se DM: **mencionar fundo de olho / retina** (gatilho obrigatório) 

* Status do diabetes (tempo, HbA1c etc.) se o caso citar

### **2.4 Pediatria**

* AV (quando aplicável), lateralidade, tempo

* **Teste do olhinho (reflexo vermelho)** se \< 3 anos

* “leucocoria” como gatilho de urgência (se aparecer)

### **2.5 Pterígio / Plástica ocular**

* AV \+ lateralidade \+ tempo

* Critérios de “eixo visual”, inflamações recorrentes, etc. (se o texto trouxer)

---

## **3\) Taxonomia de falhas (ótima pra dataset adversarial)**

Isso é ouro para criar exemplos “incompletos” bem rotulados:

* **Omissão estrutural**: cita “catarata” mas omite AV/impacto funcional (principal causa de devolução). 

* **Vagueza semântica**: “visão muito ruim” sem número, “há algum tempo” sem tempo definido. 

* **Erro de fluxo**: pedir fila errada (ex.: presbiopia → retina). 

* **Justificativa burocrática vazia**: “a pedido”, “deseja avaliação de rotina”. 

---

## **4\) Schema do Dataset V1 (JSONL) — pro fine-tuning \+ avaliação**

A proposta abaixo é intencionalmente **simples e rastreável** ao que o relatório recomenda: texto livre \+ rótulos de fila \+ checklist \+ status regulatório \+ lista do que falta. 

### **4.1 Formato: 1 linha \= 1 solicitação (JSONL)**

{  
  "id": "sus\_oph\_v1\_000123",  
  "locale": "pt-BR",  
  "source\_type": "synthetic\_supervised",  
  "context": {  
    "system": "SISREG",  
    "country": "BR",  
    "municipality": "Rio de Janeiro",  
    "care\_level": "APS"  
  },  
  "input": {  
    "texto\_solicitacao": "Paciente 68a, queixa de baixa visão progressiva há 2 anos. AV c/c OD 20/80 OE 20/200. Não melhora com troca de óculos. Dificuldade para dirigir e ler. Suspeita de catarata bilateral."  
  },  
  "targets": {  
    "target\_specialty": "Catarata",  
    "suspected\_pathology": "cataract"  
  },  
  "extracted": {  
    "visual\_acuity": {  
      "od": "20/80",  
      "oe": "20/200",  
      "with\_correction": true,  
      "without\_correction": null  
    },  
    "lateralization": "AO",  
    "evolution\_time": "2 anos",  
    "tonometry\_mmHg": null,  
    "fundoscopy": null,  
    "red\_reflex\_test": null,  
    "comorbidities": \[\]  
  },  
  "checklist": {  
    "min\_length\_ok": true,  
    "has\_visual\_acuity": true,  
    "has\_lateralization": true,  
    "has\_evolution\_time": true,  
    "requires\_tonometry": false,  
    "has\_tonometry": false,  
    "requires\_fundoscopy": false,  
    "has\_fundoscopy": false  
  },  
  "labels": {  
    "is\_compliant": true,  
    "missing\_mandatory\_entities": \[\],  
    "regulatory\_status": "APROVADO",  
    "missing\_fields\_list": \[\],  
    "completeness\_score": {  
      "present": 3,  
      "required": 3,  
      "ratio": 1.0  
    }  
  },  
  "gold\_feedback\_to\_requester": \[  
    "OK: AV quantitativa presente",  
    "OK: lateralidade presente",  
    "OK: tempo de evolução presente"  
  \]  
}

### **4.2 Campos recomendados (mínimo para o MVP)**

**Obrigatórios no schema**

* input.texto\_solicitacao 

* targets.target\_specialty (categorias de fila) 

* checklist.has\_visual\_acuity / has\_lateralization / has\_evolution\_time 

* labels.regulatory\_status (APROVADO / DEVOLVER\_INFO\_INCOMPLETA / etc.) 

* labels.missing\_fields\_list (feedback direto) 

**Opcionais (mas muito úteis)**

* extracted.\* (JSON intermediário para auditoria) — ajuda a provar que o LLM está “só extraindo”

* gold\_feedback\_to\_requester (texto curto que o UI vai exibir)

* completeness\_score (o “7/10” que você quer)

---

