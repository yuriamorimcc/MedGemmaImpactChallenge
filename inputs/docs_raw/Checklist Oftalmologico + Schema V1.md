Fechado. Vou “congelar” agora o **Checklist Oftalmológico (MVP)** diretamente do seu Deep Research e propor um **Schema V1 (JSONL)** \+ **10 exemplos prontos** (5 bons, 5 adversariais) para você já plugar na pipeline.

---

## **1\) Checklist Oftalmológico (MVP) — versão implementável já**

### **1.1 Checklist Geral (sempre roda)**

Este checklist está literalmente descrito no relatório como “Checklist Normativo Inicial (Oftalmologia Geral \- MVP)”. 

1. **Validação de sintaxe**: justificativa com **≥ 20 caracteres** (evitar “teste”, “.” etc.). 

2. **Acuidade Visual (AV) quantitativa**: detectar padrões numéricos (Snellen “20/xx”, decimal “0,x”). 

3. **Lateralidade**: OD / OE / AO. 

4. **Tempo de evolução (cronicidade)**: “há X dias/meses/anos”, etc. 

### **1.2 Regras condicionais (hard gates por gatilho)**

5. **Regra Glaucoma/Pressão**: se texto contém “glaucoma” ou “pressão”, exigir **PIO numérica (mmHg)**. 

6. **Regra Diabetes/HAS/Baixa visão sem causa**: exigir **fundoscopia/mapeamento** quando houver esses gatilhos. 

7. **Pediatria (\< 3 anos)**: exigir **Teste do Olhinho / Reflexo Vermelho** (alta criticidade). 

Nota metodológica (importante): o relatório amarra o “CDM” da oftalmo em variáveis cardinais como AV, PIO, Fundoscopia e tempo de evolução — e que o foco do sistema deve ser **completude informacional**, não diagnóstico.   
---

## **2\) “Required fields” por fila (para dataset \+ regras)**

Aqui eu proponho um conjunto **mínimo e defensável** de campos obrigatórios por fila, alinhado ao relatório.

### **2.1 Catarata (cirúrgica / baixa visão por catarata)**

Obrigatórios:

* AV quantitativa 

* Lateralidade 

* Tempo de evolução 

* Refração / correção (para diferenciar erro refrativo vs doença) 

* “Não melhora com correção” (refratariedade) 

* Impacto funcional (AVDs: ler/dirigir/reconhecer rostos) 

   Condicional:

* Se “pós-catarata / opacidade de cápsula”: data e local da cirurgia prévia 

### **2.2 Glaucoma (suspeita ou doença estabelecida)**

Obrigatórios:

* PIO numérica atualizada 

* Fundoscopia/disco óptico (escavação ou assimetria) 

* Terapêutica atual (colírios, se usa) 

* (Recomendável) histórico familiar 

* (sempre no geral) lateralidade e tempo 

### **2.3 Retina – Retinopatia diabética / DMRI**

Retinopatia diabética — obrigatórios:

* Status do diabetes (tempo de doença, insulinização, HbA1c recente se houver) 

* Fundoscopia prévia com achados (exsudatos/hemorragias etc.) — sem isso, devolve para triagem na rede 

   DMRI/Geral — obrigatórios:

* Metamorfopsia (sinal relevante) 

* Lateralidade 

### **2.4 Oftalmologia Pediátrica**

Obrigatórios:

* Teste do Olhinho/Reflexo Vermelho (\<3 anos): “alterado/ausente/duvidoso” 

* (quando aplicável) lateralidade e tempo 

---

## **3\) Proposta de Schema V1 (JSONL)**

Objetivo do schema: **treinar e avaliar** o modelo para (a) extrair campos e (b) gerar feedback/checklist e (c) reescrever justificativa, enquanto a decisão final é determinística (regras).

### **3.1 Estrutura (mínima e auditável)**

{  
  "id": "oph\_v1\_000001",  
  "locale": "pt-BR",  
  "context": {  
    "system": "SISREG",  
    "country": "BR",  
    "municipality\_hint": "Rio de Janeiro",  
    "care\_level": "APS"  
  },  
  "input": {  
    "texto\_solicitacao": ""  
  },  
  "targets": {  
    "target\_queue": "CATARATA | GLAUCOMA | RETINA\_DM | DMRI | PEDIATRIA",  
    "priority\_hint": "rotina | preferencial | urgente"  
  },  
  "extracted": {  
    "lateralidade": "OD|OE|AO|null",  
    "tempo\_evolucao": "string|null",  
    "acuidade\_visual": {  
      "od": "string|null",  
      "oe": "string|null",  
      "tipo": "snellen|decimal|outro|null",  
      "com\_correcao": "boolean|null"  
    },  
    "refracao\_mencao": "boolean|null",  
    "refratariedade\_nao\_melhora\_com\_oculos": "boolean|null",  
    "impacto\_funcional": \["ler","dirigir","reconhecer\_rostos","quedas","outro"\],  
    "pio\_mmHg": {  
      "od": "number|null",  
      "oe": "number|null"  
    },  
    "fundoscopia": {  
      "mencao": "boolean|null",  
      "achados": \["exsudatos","hemorragias","escavacao","assimetria","outro"\]  
    },  
    "diabetes\_status": {  
      "mencao": "boolean|null",  
      "tempo\_doenca": "string|null",  
      "hba1c": "string|null",  
      "insulina": "boolean|null"  
    },  
    "metamorfopsia": "boolean|null",  
    "teste\_olhinho\_reflexo\_vermelho": "alterado|ausente|duvidoso|normal|null"  
  },  
  "rules\_eval": {  
    "min\_length\_ok": true,  
    "has\_av": true,  
    "has\_lateralidade": true,  
    "has\_tempo": true,  
    "requires\_pio": false,  
    "has\_pio": false,  
    "requires\_fundoscopia": false,  
    "has\_fundoscopia": false,  
    "requires\_teste\_olhinho": false,  
    "has\_teste\_olhinho": false  
  },  
  "labels": {  
    "missing\_fields": \["acuidade\_visual", "tempo\_evolucao"\],  
    "completeness": { "present": 2, "required": 4, "ratio": 0.5 },  
    "regulatory\_action": "APROVAR | DEVOLVER\_PENDENCIA",  
    "devolucao\_motivo\_texto": "string"  
  },  
  "gold": {  
    "rewrite\_justificativa": "string",  
    "feedback\_para\_solicitante": \["string","string"\]  
  }  
}

**Por que esse formato é aderente ao seu caso?**

Porque ele operacionaliza o papel do modelo como “tradutor semântico” e deixa o “gate” no checklist determinístico, que é justamente o que os relatórios recomendam (completude e CDM). 

---

## **4\) 10 exemplos JSONL prontos (5 completos \+ 5 incompletos)**

Observação: tudo abaixo é **sintético supervisionado**, feito para treinar “completude” e “reescrita normativa”, sem dados pessoais.

Copie/cole como dataset\_v1.jsonl.

{"id":"oph\_v1\_000001","locale":"pt-BR","context":{"system":"SISREG","country":"BR","municipality\_hint":"Rio de Janeiro","care\_level":"APS"},"input":{"texto\_solicitacao":"Paciente 72a, baixa visão progressiva há 3 anos. AV c/c OD 20/60, OE 20/200. Refração atualizada sem melhora significativa. Dificulta ler e dirigir. Suspeita de catarata bilateral."},"targets":{"target\_queue":"CATARATA","priority\_hint":"rotina"},"extracted":{"lateralidade":"AO","tempo\_evolucao":"3 anos","acuidade\_visual":{"od":"20/60","oe":"20/200","tipo":"snellen","com\_correcao":true},"refracao\_mencao":true,"refratariedade\_nao\_melhora\_com\_oculos":true,"impacto\_funcional":\["ler","dirigir"\],"pio\_mmHg":{"od":null,"oe":null},"fundoscopia":{"mencao":null,"achados":\[\]},"diabetes\_status":{"mencao":false,"tempo\_doenca":null,"hba1c":null,"insulina":null},"metamorfopsia":null,"teste\_olhinho\_reflexo\_vermelho":null},"rules\_eval":{"min\_length\_ok":true,"has\_av":true,"has\_lateralidade":true,"has\_tempo":true,"requires\_pio":false,"has\_pio":false,"requires\_fundoscopia":false,"has\_fundoscopia":false,"requires\_teste\_olhinho":false,"has\_teste\_olhinho":false},"labels":{"missing\_fields":\[\],"completeness":{"present":4,"required":4,"ratio":1.0},"regulatory\_action":"APROVAR","devolucao\_motivo\_texto":""},"gold":{"rewrite\_justificativa":"Paciente 72 anos com baixa visão progressiva há 3 anos. Acuidade visual com correção: OD 20/60 e OE 20/200. Refração atualizada sem melhora clínica. Impacto funcional com dificuldade para leitura e direção. Suspeita de catarata bilateral; solicita avaliação/cirurgia conforme protocolo.","feedback\_para\_solicitante":\["OK: AV quantitativa informada","OK: lateralidade e tempo de evolução informados","OK: refração e impacto funcional descritos"\]}}  
{"id":"oph\_v1\_000002","locale":"pt-BR","context":{"system":"SISREG","country":"BR","municipality\_hint":"Rio de Janeiro","care\_level":"APS"},"input":{"texto\_solicitacao":"Paciente 58a com glaucoma. Há 6 meses com piora. PIO OD 28 mmHg, OE 22 mmHg. Disco óptico com escavação 0,7 em OD. Em uso de latanoprosta. Solicito avaliação especializada."},"targets":{"target\_queue":"GLAUCOMA","priority\_hint":"preferencial"},"extracted":{"lateralidade":"OD","tempo\_evolucao":"6 meses","acuidade\_visual":{"od":null,"oe":null,"tipo":null,"com\_correcao":null},"refracao\_mencao":null,"refratariedade\_nao\_melhora\_com\_oculos":null,"impacto\_funcional":\[\],"pio\_mmHg":{"od":28,"oe":22},"fundoscopia":{"mencao":true,"achados":\["escavacao"\]},"diabetes\_status":{"mencao":false,"tempo\_doenca":null,"hba1c":null,"insulina":null},"metamorfopsia":null,"teste\_olhinho\_reflexo\_vermelho":null},"rules\_eval":{"min\_length\_ok":true,"has\_av":false,"has\_lateralidade":true,"has\_tempo":true,"requires\_pio":true,"has\_pio":true,"requires\_fundoscopia":false,"has\_fundoscopia":true,"requires\_teste\_olhinho":false,"has\_teste\_olhinho":false},"labels":{"missing\_fields":\["acuidade\_visual"\],"completeness":{"present":3,"required":4,"ratio":0.75},"regulatory\_action":"DEVOLVER\_PENDENCIA","devolucao\_motivo\_texto":"Informar acuidade visual quantitativa."},"gold":{"rewrite\_justificativa":"Paciente 58 anos com glaucoma e piora há 6 meses. Pressão intraocular: OD 28 mmHg, OE 22 mmHg. Fundoscopia/disco óptico: escavação 0,7 em OD. Em uso de latanoprosta. Solicita avaliação especializada. PENDÊNCIA: informar acuidade visual quantitativa (OD/OE) para priorização.","feedback\_para\_solicitante":\["Falta: acuidade visual quantitativa (OD/OE)","OK: PIO numérica informada","OK: fundoscopia/disco óptico e terapêutica descritos"\]}}  
{"id":"oph\_v1\_000003","locale":"pt-BR","context":{"system":"SISREG","country":"BR","municipality\_hint":"Rio de Janeiro","care\_level":"APS"},"input":{"texto\_solicitacao":"Paciente 64a, diabetes há 15 anos, em insulina. Queixa de baixa visão há 4 meses. Fundoscopia: exsudatos e hemorragias puntiformes em OE. AV c/c OD 20/30, OE 20/80. Solicito retina para retinopatia diabética."},"targets":{"target\_queue":"RETINA\_DM","priority\_hint":"preferencial"},"extracted":{"lateralidade":"OE","tempo\_evolucao":"4 meses","acuidade\_visual":{"od":"20/30","oe":"20/80","tipo":"snellen","com\_correcao":true},"refracao\_mencao":null,"refratariedade\_nao\_melhora\_com\_oculos":null,"impacto\_funcional":\[\],"pio\_mmHg":{"od":null,"oe":null},"fundoscopia":{"mencao":true,"achados":\["exsudatos","hemorragias"\]},"diabetes\_status":{"mencao":true,"tempo\_doenca":"15 anos","hba1c":null,"insulina":true},"metamorfopsia":false,"teste\_olhinho\_reflexo\_vermelho":null},"rules\_eval":{"min\_length\_ok":true,"has\_av":true,"has\_lateralidade":true,"has\_tempo":true,"requires\_pio":false,"has\_pio":false,"requires\_fundoscopia":true,"has\_fundoscopia":true,"requires\_teste\_olhinho":false,"has\_teste\_olhinho":false},"labels":{"missing\_fields":\[\],"completeness":{"present":4,"required":4,"ratio":1.0},"regulatory\_action":"APROVAR","devolucao\_motivo\_texto":""},"gold":{"rewrite\_justificativa":"Paciente 64 anos, DM há 15 anos (em uso de insulina), com baixa visão há 4 meses. Acuidade visual com correção: OD 20/30 e OE 20/80. Fundoscopia prévia com exsudatos e hemorragias puntiformes em OE, compatível com retinopatia diabética. Solicita avaliação/tratamento em retina.","feedback\_para\_solicitante":\["OK: DM e status informados","OK: fundoscopia com achados descritos","OK: AV, lateralidade e tempo de evolução informados"\]}}  
{"id":"oph\_v1\_000004","locale":"pt-BR","context":{"system":"SISREG","country":"BR","municipality\_hint":"Rio de Janeiro","care\_level":"APS"},"input":{"texto\_solicitacao":"Paciente 70a com baixa visão central aguda há 10 dias em OD e metamorfopsia. AV c/c OD 20/200, OE 20/30. Suspeita de DMRI neovascular. Solicito retina."},"targets":{"target\_queue":"DMRI","priority\_hint":"urgente"},"extracted":{"lateralidade":"OD","tempo\_evolucao":"10 dias","acuidade\_visual":{"od":"20/200","oe":"20/30","tipo":"snellen","com\_correcao":true},"refracao\_mencao":null,"refratariedade\_nao\_melhora\_com\_oculos":null,"impacto\_funcional":\[\],"pio\_mmHg":{"od":null,"oe":null},"fundoscopia":{"mencao":null,"achados":\[\]},"diabetes\_status":{"mencao":false,"tempo\_doenca":null,"hba1c":null,"insulina":null},"metamorfopsia":true,"teste\_olhinho\_reflexo\_vermelho":null},"rules\_eval":{"min\_length\_ok":true,"has\_av":true,"has\_lateralidade":true,"has\_tempo":true,"requires\_pio":false,"has\_pio":false,"requires\_fundoscopia":false,"has\_fundoscopia":false,"requires\_teste\_olhinho":false,"has\_teste\_olhinho":false},"labels":{"missing\_fields":\[\],"completeness":{"present":3,"required":3,"ratio":1.0},"regulatory\_action":"APROVAR","devolucao\_motivo\_texto":""},"gold":{"rewrite\_justificativa":"Paciente 70 anos com baixa visão central aguda há 10 dias em OD, com metamorfopsia. Acuidade visual com correção: OD 20/200 e OE 20/30. Suspeita de DMRI neovascular; solicita avaliação em retina.","feedback\_para\_solicitante":\["OK: metamorfopsia descrita","OK: lateralidade, tempo e AV informados"\]}}  
{"id":"oph\_v1\_000005","locale":"pt-BR","context":{"system":"SISREG","country":"BR","municipality\_hint":"Rio de Janeiro","care\_level":"APS"},"input":{"texto\_solicitacao":"Criança 2 anos. Reflexo vermelho duvidoso em OE no teste do olhinho. Encaminho com prioridade para oftalmopediatria."},"targets":{"target\_queue":"PEDIATRIA","priority\_hint":"urgente"},"extracted":{"lateralidade":"OE","tempo\_evolucao":null,"acuidade\_visual":{"od":null,"oe":null,"tipo":null,"com\_correcao":null},"refracao\_mencao":null,"refratariedade\_nao\_melhora\_com\_oculos":null,"impacto\_funcional":\[\],"pio\_mmHg":{"od":null,"oe":null},"fundoscopia":{"mencao":null,"achados":\[\]},"diabetes\_status":{"mencao":false,"tempo\_doenca":null,"hba1c":null,"insulina":null},"metamorfopsia":null,"teste\_olhinho\_reflexo\_vermelho":"duvidoso"},"rules\_eval":{"min\_length\_ok":true,"has\_av":false,"has\_lateralidade":true,"has\_tempo":false,"requires\_pio":false,"has\_pio":false,"requires\_fundoscopia":false,"has\_fundoscopia":false,"requires\_teste\_olhinho":true,"has\_teste\_olhinho":true},"labels":{"missing\_fields":\[\],"completeness":{"present":2,"required":2,"ratio":1.0},"regulatory\_action":"APROVAR","devolucao\_motivo\_texto":""},"gold":{"rewrite\_justificativa":"Criança 2 anos com teste do olhinho (reflexo vermelho) duvidoso em OE. Encaminhamento prioritário para avaliação em oftalmologia pediátrica.","feedback\_para\_solicitante":\["OK: teste do olhinho descrito e lateralidade informada"\]}}  
{"id":"oph\_v1\_000006","locale":"pt-BR","context":{"system":"SISREG","country":"BR","municipality\_hint":"Rio de Janeiro","care\_level":"APS"},"input":{"texto\_solicitacao":"Paciente com catarata, visão ruim, encaminhar."},"targets":{"target\_queue":"CATARATA","priority\_hint":"rotina"},"extracted":{"lateralidade":null,"tempo\_evolucao":null,"acuidade\_visual":{"od":null,"oe":null,"tipo":null,"com\_correcao":null},"refracao\_mencao":null,"refratariedade\_nao\_melhora\_com\_oculos":null,"impacto\_funcional":\[\],"pio\_mmHg":{"od":null,"oe":null},"fundoscopia":{"mencao":null,"achados":\[\]},"diabetes\_status":{"mencao":null,"tempo\_doenca":null,"hba1c":null,"insulina":null},"metamorfopsia":null,"teste\_olhinho\_reflexo\_vermelho":null},"rules\_eval":{"min\_length\_ok":true,"has\_av":false,"has\_lateralidade":false,"has\_tempo":false,"requires\_pio":false,"has\_pio":false,"requires\_fundoscopia":false,"has\_fundoscopia":false,"requires\_teste\_olhinho":false,"has\_teste\_olhinho":false},"labels":{"missing\_fields":\["acuidade\_visual","lateralidade","tempo\_evolucao","refracao\_mencao","impacto\_funcional","refratariedade\_nao\_melhora\_com\_oculos"\],"completeness":{"present":0,"required":6,"ratio":0.0},"regulatory\_action":"DEVOLVER\_PENDENCIA","devolucao\_motivo\_texto":"Informações clínicas incompletas (CDM insuficiente). Informar AV quantitativa, lateralidade, tempo de evolução, refração/sem melhora com correção e impacto funcional."},"gold":{"rewrite\_justificativa":"PENDÊNCIA: Solicitação insuficiente. Para catarata, informar acuidade visual quantitativa (OD/OE), lateralidade, tempo de evolução, refração/uso de correção e se há refratariedade (não melhora com óculos), além do impacto funcional (ler/dirigir/AVDs).","feedback\_para\_solicitante":\["Falta: AV quantitativa","Falta: lateralidade (OD/OE/AO)","Falta: tempo de evolução","Falta: refração e refratariedade","Falta: impacto funcional (AVDs)"\]}}  
{"id":"oph\_v1\_000007","locale":"pt-BR","context":{"system":"SISREG","country":"BR","municipality\_hint":"Rio de Janeiro","care\_level":"APS"},"input":{"texto\_solicitacao":"Paciente com glaucoma, PIO alta, encaminho para avaliação."},"targets":{"target\_queue":"GLAUCOMA","priority\_hint":"preferencial"},"extracted":{"lateralidade":null,"tempo\_evolucao":null,"acuidade\_visual":{"od":null,"oe":null,"tipo":null,"com\_correcao":null},"refracao\_mencao":null,"refratariedade\_nao\_melhora\_com\_oculos":null,"impacto\_funcional":\[\],"pio\_mmHg":{"od":null,"oe":null},"fundoscopia":{"mencao":null,"achados":\[\]},"diabetes\_status":{"mencao":false,"tempo\_doenca":null,"hba1c":null,"insulina":null},"metamorfopsia":null,"teste\_olhinho\_reflexo\_vermelho":null},"rules\_eval":{"min\_length\_ok":true,"has\_av":false,"has\_lateralidade":false,"has\_tempo":false,"requires\_pio":true,"has\_pio":false,"requires\_fundoscopia":false,"has\_fundoscopia":false,"requires\_teste\_olhinho":false,"has\_teste\_olhinho":false},"labels":{"missing\_fields":\["pio\_mmHg","acuidade\_visual","lateralidade","tempo\_evolucao"\],"completeness":{"present":0,"required":4,"ratio":0.0},"regulatory\_action":"DEVOLVER\_PENDENCIA","devolucao\_motivo\_texto":"Suspeita de glaucoma requer PIO numérica (mmHg). Informar também AV quantitativa, lateralidade e tempo de evolução."},"gold":{"rewrite\_justificativa":"PENDÊNCIA: Em suspeita de glaucoma/pressão ocular, informar valor numérico de PIO (mmHg) por olho (OD/OE), além de acuidade visual quantitativa, lateralidade e tempo de evolução.","feedback\_para\_solicitante":\["Falta: PIO numérica (mmHg)","Falta: AV quantitativa","Falta: lateralidade","Falta: tempo de evolução"\]}}  
{"id":"oph\_v1\_000008","locale":"pt-BR","context":{"system":"SISREG","country":"BR","municipality\_hint":"Rio de Janeiro","care\_level":"APS"},"input":{"texto\_solicitacao":"Paciente diabético, encaminhar para retina para rastreio."},"targets":{"target\_queue":"RETINA\_DM","priority\_hint":"rotina"},"extracted":{"lateralidade":null,"tempo\_evolucao":null,"acuidade\_visual":{"od":null,"oe":null,"tipo":null,"com\_correcao":null},"refracao\_mencao":null,"refratariedade\_nao\_melhora\_com\_oculos":null,"impacto\_funcional":\[\],"pio\_mmHg":{"od":null,"oe":null},"fundoscopia":{"mencao":false,"achados":\[\]},"diabetes\_status":{"mencao":true,"tempo\_doenca":null,"hba1c":null,"insulina":null},"metamorfopsia":false,"teste\_olhinho\_reflexo\_vermelho":null},"rules\_eval":{"min\_length\_ok":true,"has\_av":false,"has\_lateralidade":false,"has\_tempo":false,"requires\_pio":false,"has\_pio":false,"requires\_fundoscopia":true,"has\_fundoscopia":false,"requires\_teste\_olhinho":false,"has\_teste\_olhinho":false},"labels":{"missing\_fields":\["fundoscopia","diabetes\_status.tempo\_doenca","acuidade\_visual","tempo\_evolucao","lateralidade"\],"completeness":{"present":1,"required":5,"ratio":0.2},"regulatory\_action":"DEVOLVER\_PENDENCIA","devolucao\_motivo\_texto":"Encaminhamento para retina por DM requer fundoscopia prévia com achados (triagem), além de AV, lateralidade e tempo."},"gold":{"rewrite\_justificativa":"PENDÊNCIA: Para retinopatia diabética, descrever fundoscopia prévia (achados como exsudatos/hemorragias) e status do diabetes (tempo de doença/controle se disponível). Informar acuidade visual quantitativa, lateralidade e tempo de evolução.","feedback\_para\_solicitante":\["Falta: fundoscopia prévia com achados","Falta: AV quantitativa","Falta: lateralidade","Falta: tempo de evolução","Desejável: status do DM (tempo/HbA1c/insulina)"\]}}  
{"id":"oph\_v1\_000009","locale":"pt-BR","context":{"system":"SISREG","country":"BR","municipality\_hint":"Rio de Janeiro","care\_level":"APS"},"input":{"texto\_solicitacao":"Paciente 70a com suspeita de catarata. AV OD 20/25 OE 20/20 com correção. Encaminhar para cirurgia."},"targets":{"target\_queue":"CATARATA","priority\_hint":"rotina"},"extracted":{"lateralidade":"AO","tempo\_evolucao":null,"acuidade\_visual":{"od":"20/25","oe":"20/20","tipo":"snellen","com\_correcao":true},"refracao\_mencao":true,"refratariedade\_nao\_melhora\_com\_oculos":null,"impacto\_funcional":\[\],"pio\_mmHg":{"od":null,"oe":null},"fundoscopia":{"mencao":null,"achados":\[\]},"diabetes\_status":{"mencao":false,"tempo\_doenca":null,"hba1c":null,"insulina":null},"metamorfopsia":null,"teste\_olhinho\_reflexo\_vermelho":null},"rules\_eval":{"min\_length\_ok":true,"has\_av":true,"has\_lateralidade":true,"has\_tempo":false,"requires\_pio":false,"has\_pio":false,"requires\_fundoscopia":false,"has\_fundoscopia":false,"requires\_teste\_olhinho":false,"has\_teste\_olhinho":false},"labels":{"missing\_fields":\["tempo\_evolucao","impacto\_funcional","refratariedade\_nao\_melhora\_com\_oculos"\],"completeness":{"present":2,"required":5,"ratio":0.4},"regulatory\_action":"DEVOLVER\_PENDENCIA","devolucao\_motivo\_texto":"Para catarata cirúrgica, descrever tempo de evolução, impacto funcional e refratariedade. Valores de AV apresentados não sustentam indicação sem contexto."},"gold":{"rewrite\_justificativa":"PENDÊNCIA: Informar tempo de evolução da queixa e impacto funcional (AVDs). Descrever se há refratariedade (não melhora com correção/refração). Os valores de acuidade visual atuais, isoladamente, não caracterizam indicação cirúrgica sem critérios adicionais.","feedback\_para\_solicitante":\["Falta: tempo de evolução","Falta: impacto funcional (AVDs)","Falta: refratariedade (não melhora com correção)"\]}}  
{"id":"oph\_v1\_000010","locale":"pt-BR","context":{"system":"SISREG","country":"BR","municipality\_hint":"Rio de Janeiro","care\_level":"APS"},"input":{"texto\_solicitacao":"Criança 1 ano encaminhada para pediatria por avaliação oftalmológica. Sem descrição do teste do olhinho."},"targets":{"target\_queue":"PEDIATRIA","priority\_hint":"urgente"},"extracted":{"lateralidade":null,"tempo\_evolucao":null,"acuidade\_visual":{"od":null,"oe":null,"tipo":null,"com\_correcao":null},"refracao\_mencao":null,"refratariedade\_nao\_melhora\_com\_oculos":null,"impacto\_funcional":\[\],"pio\_mmHg":{"od":null,"oe":null},"fundoscopia":{"mencao":null,"achados":\[\]},"diabetes\_status":{"mencao":false,"tempo\_doenca":null,"hba1c":null,"insulina":null},"metamorfopsia":null,"teste\_olhinho\_reflexo\_vermelho":null},"rules\_eval":{"min\_length\_ok":true,"has\_av":false,"has\_lateralidade":false,"has\_tempo":false,"requires\_pio":false,"has\_pio":false,"requires\_fundoscopia":false,"has\_fundoscopia":false,"requires\_teste\_olhinho":true,"has\_teste\_olhinho":false},"labels":{"missing\_fields":\["teste\_olhinho\_reflexo\_vermelho"\],"completeness":{"present":0,"required":1,"ratio":0.0},"regulatory\_action":"DEVOLVER\_PENDENCIA","devolucao\_motivo\_texto":"Em \<3 anos, informar resultado do teste do olhinho (reflexo vermelho): alterado/ausente/duvidoso/normal."},"gold":{"rewrite\_justificativa":"PENDÊNCIA: Para criança \< 3 anos, informar resultado do teste do olhinho (reflexo vermelho) — normal, alterado, ausente ou duvidoso — e lateralidade se aplicável.","feedback\_para\_solicitante":\["Falta: teste do olhinho/reflexo vermelho (obrigatório \<3 anos)"\]}}  
---

## **5\) Próximo “micro-passinho” (pra amanhã render)**

Agora que você deu “OK, pode seguir”, o próximo passo executável é:

1. **Congelar esse checklist \+ required fields** como checklist\_v1.yaml

2. Gerar **\+240 exemplos** seguindo as mesmas regras (metade completos, metade incompletos)

3. Rodar baseline do MedGemma 4B e medir aderência

Se você quiser, eu já te devolvo na próxima mensagem:

* um checklist\_v1.yaml pronto

* e um “gerador” em pseudocódigo (ou Python) que cria variações sintéticas a partir dessas regras (sem você virar especialista em ML).

