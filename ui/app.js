const STORAGE_KEYS = {
  lang: "sisregina_lang",
  started: "sisregina_started",
  mixedIndex: "sisregina_demo_mixed_index",
};

const SUPPORTED_LANGS = ["en", "pt-BR"];
const DEFAULT_LANG = "en";
const REWRITE_PREVIEW_LIMIT = 700;
const INTRO_TABS = ["problem", "specialty", "methodology", "solution"];

const I18N = {
  en: {
    brand_tagline: "Clinical Regulation Copilot",
    nav_intro: "Intro",
    nav_demo: "Demo",
    nav_roadmap: "Roadmap",
    ai_ready: "AI ready",
    ai_active: "AI mode active",
    ai_fallback: "AI unavailable — fallback active",
    ai_tooltip_title: "AI Mode",
    ai_tooltip_p1:
      "Uses MedGemma, a medical language model optimized to run locally on consumer devices.",
    ai_tooltip_p2:
      "AI mode assists rewriting clinical justifications while preserving regulatory completeness.",
    ai_tooltip_p3:
      "If AI becomes unavailable, SISREGINA automatically switches to a deterministic rules engine, ensuring safe and reliable operation without blocking workflow.",
    ai_tooltip_p4: "No patient data leaves the device.",
    fallback_reassurance:
      "Offline fallback active — deterministic checklist is running. You can proceed safely.",

    intro_prev_title: "Previous step",
    intro_next_title: "Next step",
    intro_dot_problem: "The Problem",
    intro_dot_specialty: "Specialty",
    intro_dot_methodology: "Methodology",
    intro_dot_solution: "The Solution",
    intro_tab_problem_title: "The Problem",
    intro_tab_specialty_title: "Specialty",
    intro_tab_methodology_title: "Methodology",
    intro_tab_solution_title: "The Solution",
    intro_global_title: "SISREGINA",
    intro_global_subtitle: "Clinical Regulation Copilot",
    intro_global_value:
      "AI-assisted preparation of structured clinical referrals that reduces avoidable returns by validating regulatory completeness at the point of care.",
    intro_problem_p1: "Brazil’s public health system coordinates specialist access through SISREG.",
    intro_problem_p2:
      "A significant portion of referrals are returned not because of lack of capacity — but because clinical justification is incomplete.",
    intro_problem_p3:
      "Public studies indicate that more than 60% of returned referrals are associated with missing mandatory clinical information.",
    intro_problem_p4: "This creates an invisible backlog:",
    intro_problem_p5: "not a shortage of appointments — but a loop of correction and delay.",
    intro_problem_consequences_label: "Consequences:",
    intro_problem_c1: "longer waiting times",
    intro_problem_c2: "unnecessary administrative workload",
    intro_problem_c3: "avoidable disease progression",
    intro_problem_p6:
      "SISREGINA acts before referrals reach the queue — validating regulatory completeness at the point of care.",
    intro_specialty_p1:
      "The pilot starts with Ophthalmology because it combines high referral volume with highly structured regulatory criteria.",
    intro_specialty_p2:
      "Public regulatory documentation shows that more than 60% of SISREG referral returns are caused by missing Minimum Descriptive Content (MDC) — objective clinical data required for triage such as visual acuity, intraocular pressure, laterality, and evolution time.",
    intro_specialty_p3: "Ophthalmology is particularly suitable for assisted validation because:",
    intro_specialty_c1: "regulatory decisions rely on measurable variables",
    intro_specialty_c2: "protocols clearly define mandatory data",
    intro_specialty_c3: "checklists can be derived directly from normative sources",
    intro_specialty_c4: "the main failure is data completeness, not clinical diagnosis",
    intro_methodology_p1: "SISREGINA follows a normative-first approach:",
    intro_methodology_c1: "official documents define ground truth",
    intro_methodology_c2: "criteria become structured checklists",
    intro_methodology_c3: "supervised synthetic datasets simulate complete and incomplete referrals",
    intro_methodology_c4: "the system validates information presence and consistency before submission",
    intro_methodology_p2:
      "The goal is not clinical decision replacement, but information quality assurance, reducing avoidable returns and accelerating access to specialized care.",
    intro_methodology_p3:
      "The same methodology can scale to other specialties with structured regulatory criteria.",
    intro_solution_summary:
      "SISREGINA improves referral preparation by combining structured regulatory validation with optional AI assistance — ensuring clarity, completeness, and safe decision support without replacing clinical judgment.",
    intro_solution_b1: "Improves referral quality for specialist triage",
    intro_solution_b2: "Combines AI rewrite support with deterministic checklist safety",
    intro_solution_b3: "Supports clear and auditable clinical communication",
    intro_solution_trust_1: "Clinical authority remains with healthcare professionals.",
    intro_solution_trust_2:
      "SISREGINA supports regulatory quality — it does not replace medical judgment.",
    intro_cta_demo: "Start demo",
    intro_cta_roadmap: "View roadmap",

    demo_title: "Clinical Referral Preparation",
    queue_label: "Queue",
    queue_placeholder: "Select a queue...",
    queue_hint:
      "Queue = Brazilian regulatory specialty queue used for deterministic checklist matching.",
    input_label: "Clinical justification",
    input_placeholder:
      "Paste the clinical justification here (without personal identifiers). Example:\n\nPatient 72 years old. Suspected diagnosis: cataract. Visual acuity 20/60 right eye for 2 months. Laterality right eye. Clinical justification: progressive worsening with functional impact.",
    style_label: "Rewrite style",
    style_concise: "Concise",
    style_detailed: "Detailed",
    btn_analyze: "Analyze",
    btn_rewrite: "Generate rewrite",
    btn_reset: "Reset",

    demo_cases_title: "Demo cases",
    demo_cases_subtitle: "Synthetic dataset for demonstration purposes.",
    demo_btn_baseline: "Baseline",
    demo_btn_adversarial: "Adversarial",
    demo_btn_mixed: "Mixed",
    demo_helper: "Fills queue and text only. Results are cleared before loading.",

    result_title: "Checklist review",
    empty_text: "Select a queue, paste text, and run Analyze.",
    score_label: "Completeness",
    missing_title: "Missing checklist items",
    feedback_title: "Feedback",
    rewrite_title: "Suggested rewrite",
    show_more: "Show more",
    show_less: "Show less",
    btn_copy: "Copy",
    copy_tooltip: "Copy",

    action_approve: "Suitable for regulation",
    action_return: "Return likely",
    missing_none: "None. Required checklist items were detected.",
    feedback_approved: "Request appears complete for the selected queue.",
    feedback_missing_count: "{{count}} required checklist item(s) were not identified.",
    feedback_review: "Review required fields before submission.",
    rewrite_note_ai: "AI-enhanced rewrite generated.",
    rewrite_note_fallback: "Fallback rewrite used due to model unavailability.",
    rewrite_note_ready: "Rewrite generated.",

    status_ready: "Ready.",
    status_reset_done: "Form cleared.",
    status_loading_analyze: "Analyzing checklist...",
    status_loading_rewrite: "Generating AI rewrite...",
    status_loading_demo: "Loading {{kind}} demo case...",
    status_analyze_done: "Analysis completed.",
    status_rewrite_done: "Rewrite generated.",
    status_demo_loaded: "Demo case loaded.",
    status_need_queue_text: "Select a queue and add clinical text before analyzing.",
    status_need_rewrite: "Analyze the text before requesting a rewrite.",
    status_error_analyze: "Could not analyze this request. Please try again.",
    status_error_rewrite: "Could not generate rewrite. Please try again.",
    status_copy_empty: "No rewrite text to copy.",
    status_copy_done: "Copied.",
    status_copy_failed: "Could not copy rewrite text.",

    toast_demo_loaded: "Demo case loaded",
    toast_copied: "Copied",

    demo_kind_baseline: "baseline",
    demo_kind_adversarial: "adversarial",
    demo_kind_mixed: "mixed",

    queue_CATARATA: "Cataract",
    queue_GLAUCOMA: "Glaucoma",
    queue_RETINA_DM: "Retina — Diabetes",
    queue_PEDIATRIA: "Pediatrics",
    queue_DMRI: "DMRI",

    roadmap_title: "SISREGINA Evolution",
    roadmap_subtitle:
      "Next capabilities designed to strengthen reliability, speed, and regulatory clarity.",
    roadmap_tech_note: "Technical note",
    roadmap_back: "Back to demo",
    rm1_title: "Structured Extraction",
    rm1_benefit: "Faster and more consistent triage preparation from free-text referrals.",
    rm1_note: "Schema-safe repair layer ensures stable key normalization before rule validation.",
    rm2_title: "Multimodal Expansion",
    rm2_benefit: "Richer clinical evidence through audio capture and multimodal inputs.",
    rm2_note:
      "Future integration of consultation audio transcription to pre-fill regulatory fields while preserving clinician review authority.",
    rm3_title: "SISREG Integration Path",
    rm3_benefit: "Seamless integration with existing regulatory infrastructure.",
    rm3_note: "API-gateway ready architecture compatible with municipal SISREG deployments.",
    rm4_title: "Quality Monitoring",
    rm4_benefit: "Transparent operational monitoring for regulatory reliability.",
    rm4_note: "Telemetry loop tracks latency, request_id and fallback events for auditing.",
    rm5_title: "Continuous Learning Layer",
    rm5_benefit: "Professional development through feedback and regulatory pattern reinforcement.",
    rm5_note:
      "Gamified compliance signals and longitudinal performance feedback encourage structured referral improvement.",
    rm6_title: "Multi‑Specialty Expansion",
    rm6_benefit: "Scalable expansion to additional clinical specialties using the same regulatory validation core.",
    rm6_note: "Checklist-driven architecture allows rapid onboarding of new specialty rule sets.",

    footer_privacy: "Do not use real personal data.",
    footer_api: "API:",
  },
  "pt-BR": {
    brand_tagline: "Copiloto para Regulação Clínica",
    nav_intro: "Intro",
    nav_demo: "Demonstração",
    nav_roadmap: "Roadmap",
    ai_ready: "IA pronta",
    ai_active: "AI ativo",
    ai_fallback: "IA indisponível — fallback ativo",
    ai_tooltip_title: "Modo IA",
    ai_tooltip_p1:
      "Utiliza o MedGemma, um modelo de linguagem médica otimizado para rodar localmente em dispositivos de consumo.",
    ai_tooltip_p2:
      "O modo IA auxilia na reescrita de justificativas clínicas preservando a completude regulatória.",
    ai_tooltip_p3:
      "Se a IA não estiver disponível, o SISREGINA alterna automaticamente para um mecanismo determinístico baseado em regras, garantindo operação segura sem interromper o fluxo.",
    ai_tooltip_p4: "Nenhum dado do paciente sai do dispositivo.",
    fallback_reassurance:
      "Modo offline ativo — checklist determinístico em execução. Você pode prosseguir com segurança.",

    intro_prev_title: "Etapa anterior",
    intro_next_title: "Próxima etapa",
    intro_dot_problem: "O Problema",
    intro_dot_specialty: "Especialidade",
    intro_dot_methodology: "Metodologia",
    intro_dot_solution: "A solução",
    intro_tab_problem_title: "O Problema",
    intro_tab_specialty_title: "Especialidade",
    intro_tab_methodology_title: "Metodologia",
    intro_tab_solution_title: "A solução",
    intro_global_title: "SISREGINA",
    intro_global_subtitle: "Copiloto para Regulação Clínica",
    intro_global_value:
      "Assistência por IA para preparar encaminhamentos clínicos estruturados e reduzir devoluções evitáveis validando a completude regulatória no ponto de cuidado.",
    intro_problem_p1:
      "O Sistema Único de Saúde organiza o acesso à atenção especializada por meio do SISREG.",
    intro_problem_p2:
      "Uma parcela significativa dos encaminhamentos é devolvida não por falta de vaga — mas por insuficiência de justificativa clínica.",
    intro_problem_p3:
      "Estudos públicos indicam que mais de 60% das devoluções estão associadas à ausência de informações clínicas obrigatórias.",
    intro_problem_p4: "Isso cria uma fila invisível:",
    intro_problem_p5: "não é escassez — é retrabalho.",
    intro_problem_consequences_label: "Consequências:",
    intro_problem_c1: "aumento do tempo de espera",
    intro_problem_c2: "sobrecarga administrativa",
    intro_problem_c3: "progressão evitável de doenças",
    intro_problem_p6:
      "O SISREGINA atua antes da fila — validando a completude regulatória no ponto de cuidado.",
    intro_specialty_p1:
      "O piloto começa pela Oftalmologia por ser uma especialidade de alto volume e alta estruturação regulatória.",
    intro_specialty_p2:
      "Estudos e documentos normativos mostram que mais de 60% das devoluções no SISREG ocorrem por ausência de Conteúdo Descritivo Mínimo (CDM) — dados clínicos objetivos necessários para a triagem, como acuidade visual, pressão intraocular, lateralidade e tempo de evolução.",
    intro_specialty_p3: "A Oftalmologia é especialmente adequada para validação assistida porque:",
    intro_specialty_c1: "decisões regulatórias dependem de variáveis mensuráveis",
    intro_specialty_c2: "protocolos definem claramente os dados obrigatórios",
    intro_specialty_c3: "checklists podem ser derivados diretamente da base normativa",
    intro_specialty_c4: "a falha mais comum é completude informacional, não diagnóstico clínico",
    intro_methodology_p1: "O SISREGINA foi construído a partir de uma abordagem normative-first, em que:",
    intro_methodology_c1: "documentos oficiais (PCDTs, manuais de regulação e protocolos de Telessaúde) definem o ground truth",
    intro_methodology_c2: "esses critérios são convertidos em checklists estruturados",
    intro_methodology_c3: "datasets sintéticos supervisionados simulam solicitações completas e incompletas",
    intro_methodology_c4: "o sistema valida presença e consistência das informações antes da submissão",
    intro_methodology_p2:
      "Assim, o foco não é substituir decisão clínica, mas garantir qualidade informacional da solicitação, reduzindo devoluções evitáveis e acelerando o acesso ao cuidado especializado.",
    intro_methodology_p3:
      "A mesma abordagem é replicável para outras especialidades com critérios regulatórios definidos.",
    intro_solution_summary:
      "O SISREGINA aprimora a preparação dos encaminhamentos ao combinar validação regulatória estruturada com assistência opcional por IA — garantindo clareza, completude e suporte seguro à decisão sem substituir o julgamento clínico.",
    intro_solution_b1: "Melhora a qualidade do encaminhamento para triagem especializada",
    intro_solution_b2: "Combina apoio de reescrita por IA com segurança determinística",
    intro_solution_b3: "Suporta comunicação clínica clara e auditável",
    intro_solution_trust_1: "A autoridade clínica permanece com o profissional de saúde.",
    intro_solution_trust_2:
      "O SISREGINA apoia a qualidade regulatória — não substitui decisão médica.",
    intro_cta_demo: "Iniciar demonstração",
    intro_cta_roadmap: "Ver roadmap",

    demo_title: "Preparação do Encaminhamento Clínico",
    queue_label: "Fila",
    queue_placeholder: "Selecione uma fila...",
    queue_hint:
      "Fila = categoria brasileira de regulação usada para aplicar o checklist determinístico.",
    input_label: "Justificativa clínica",
    input_placeholder:
      "Cole a justificativa clínica aqui (sem dados identificáveis). Exemplo:\n\nPaciente 72 anos. Hipótese diagnóstica: catarata. Acuidade visual 20/60 OD há 2 meses. Lateralidade OD. Justificativa clínica: piora progressiva com impacto funcional.",
    style_label: "Estilo de reescrita",
    style_concise: "Conciso",
    style_detailed: "Detalhado",
    btn_analyze: "Analisar",
    btn_rewrite: "Gerar reescrita",
    btn_reset: "Limpar",

    demo_cases_title: "Casos demo",
    demo_cases_subtitle: "Datasets sintéticos para fins de demonstração.",
    demo_btn_baseline: "Baseline",
    demo_btn_adversarial: "Adversarial",
    demo_btn_mixed: "Misto",
    demo_helper: "Preenche apenas fila e texto. Resultados são limpos antes de carregar.",

    result_title: "Revisão do checklist",
    empty_text: "Selecione uma fila, cole o texto e execute Analisar.",
    score_label: "Completude",
    missing_title: "Itens obrigatórios faltantes",
    feedback_title: "Feedback",
    rewrite_title: "Reescrita sugerida",
    show_more: "Mostrar mais",
    show_less: "Mostrar menos",
    btn_copy: "Copiar",
    copy_tooltip: "Copiar",

    action_approve: "Solicitação adequada",
    action_return: "Passível de devolução",
    missing_none: "Nenhum. Itens obrigatórios foram detectados.",
    feedback_approved: "Solicitação parece completa para a fila selecionada.",
    feedback_missing_count: "{{count}} item(ns) obrigatório(s) não foram identificados.",
    feedback_review: "Revise os campos obrigatórios antes de enviar.",
    rewrite_note_ai: "Reescrita aprimorada por IA gerada.",
    rewrite_note_fallback: "Reescrita de fallback usada por indisponibilidade do modelo.",
    rewrite_note_ready: "Reescrita gerada.",

    status_ready: "Pronto.",
    status_reset_done: "Formulário limpo.",
    status_loading_analyze: "Analisando checklist...",
    status_loading_rewrite: "Gerando reescrita com IA...",
    status_loading_demo: "Carregando caso {{kind}}...",
    status_analyze_done: "Análise concluída.",
    status_rewrite_done: "Reescrita gerada.",
    status_demo_loaded: "Caso de demonstração carregado.",
    status_need_queue_text: "Selecione uma fila e inclua texto clínico antes de analisar.",
    status_need_rewrite: "Analise o texto antes de solicitar reescrita.",
    status_error_analyze: "Não foi possível analisar esta solicitação. Tente novamente.",
    status_error_rewrite: "Não foi possível gerar a reescrita. Tente novamente.",
    status_copy_empty: "Não há texto de reescrita para copiar.",
    status_copy_done: "Copiado.",
    status_copy_failed: "Não foi possível copiar o texto da reescrita.",

    toast_demo_loaded: "Caso de demonstração carregado",
    toast_copied: "Copiado",

    demo_kind_baseline: "baseline",
    demo_kind_adversarial: "adversarial",
    demo_kind_mixed: "misto",

    queue_CATARATA: "Catarata",
    queue_GLAUCOMA: "Glaucoma",
    queue_RETINA_DM: "Retina — Diabetes",
    queue_PEDIATRIA: "Pediatria",
    queue_DMRI: "DMRI",

    roadmap_title: "Evolução da SISREGINA",
    roadmap_subtitle:
      "Próximas capacidades para fortalecer confiabilidade, velocidade e clareza regulatória.",
    roadmap_tech_note: "Nota técnica",
    roadmap_back: "Voltar para demonstração",
    rm1_title: "Structured Extraction",
    rm1_benefit: "Preparação de triagem mais rápida e consistente a partir de texto livre.",
    rm1_note: "Camada de reparo semântico garante normalização estável antes da validação por regras.",
    rm2_title: "Multimodal Expansion",
    rm2_benefit: "Evidência clínica ampliada por captura de áudio e entradas multimodais.",
    rm2_note:
      "Integração futura de transcrição de consulta para pré-preenchimento regulatório com validação pelo profissional.",
    rm3_title: "SISREG Integration Path",
    rm3_benefit: "Integração fluida com a infraestrutura regulatória existente.",
    rm3_note: "Arquitetura preparada para integração via API com implantações municipais do SISREG.",
    rm4_title: "Quality Monitoring",
    rm4_benefit: "Monitoramento transparente para confiabilidade regulatória.",
    rm4_note: "Loop de telemetria registra latência, request_id e eventos de fallback para auditoria.",
    rm5_title: "Continuous Learning Layer",
    rm5_benefit: "Aprendizado contínuo do profissional por meio de reforço regulatório.",
    rm5_note:
      "Sinais gamificados de conformidade e feedback longitudinal estimulam melhoria estruturada dos encaminhamentos.",
    rm6_title: "Multi‑Specialty Expansion",
    rm6_benefit: "Expansão escalável para novas especialidades clínicas com o mesmo núcleo regulatório.",
    rm6_note: "Arquitetura baseada em checklist permite rápida incorporação de novos conjuntos de regras.",

    footer_privacy: "Não use dados pessoais reais.",
    footer_api: "API:",
  },
};

const QUEUE_LABEL_KEYS = {
  "": "queue_placeholder",
  CATARATA: "queue_CATARATA",
  GLAUCOMA: "queue_GLAUCOMA",
  RETINA_DM: "queue_RETINA_DM",
  PEDIATRIA: "queue_PEDIATRIA",
  DMRI: "queue_DMRI",
};

const FIELD_LABELS = {
  idade: {
    en: "Patient age",
    "pt-BR": "Idade do paciente",
  },
  hipotese_diagnostica: {
    en: "Diagnostic hypothesis",
    "pt-BR": "Hipótese diagnóstica",
  },
  tempo_evolucao: {
    en: "Time course / duration",
    "pt-BR": "Tempo de evolução",
  },
  acuidade_visual: {
    en: "Visual acuity",
    "pt-BR": "Acuidade visual",
  },
  lateralidade: {
    en: "Laterality (R/L/Both)",
    "pt-BR": "Lateralidade (OD/OE/AO)",
  },
  justificativa: {
    en: "Clinical justification",
    "pt-BR": "Justificativa clínica",
  },
  fundoscopia_descricao: {
    en: "Fundoscopy description",
    "pt-BR": "Fundoscopia (descrição)",
  },
  pio_mmhg: {
    en: "Intraocular pressure (IOP)",
    "pt-BR": "Pressão intraocular (PIO)",
  },
  teste_olhinho_reflexo_vermelho: {
    en: "Red reflex screening",
    "pt-BR": "Teste do olhinho / reflexo vermelho",
  },
};

const FIELD_ALIAS_MAP = {
  pio: "pio_mmhg",
  pio_mmhg: "pio_mmhg",
  pio_mm_hg: "pio_mmhg",
  pio_mmhg: "pio_mmhg",
  pressao_intraocular: "pio_mmhg",
  pressao_intra_ocular: "pio_mmhg",
  intraocular_pressure: "pio_mmhg",
  laterality: "lateralidade",
  fundoscopy_description: "fundoscopia_descricao",
};

const DEMO_CASES = {
  baseline: [
    {
      id: "b1",
      queue: "CATARATA",
      text: {
        en: "Patient 72 years old with progressive visual decline for 2 months. Suspected cataract. Visual acuity 20/60 right eye, 20/80 left eye. Laterality bilateral. Clinical justification: functional impact for reading and mobility.",
        "pt-BR": "Paciente 72 anos com piora visual progressiva há 2 meses. Hipótese de catarata. Acuidade visual 20/60 OD, 20/80 OE. Lateralidade bilateral. Justificativa clínica: impacto funcional para leitura e mobilidade.",
      },
    },
    {
      id: "b2",
      queue: "GLAUCOMA",
      text: {
        en: "Patient 65 years old with suspected glaucoma and progressive visual worsening for 6 months. Visual acuity 20/40 in right eye. Intraocular pressure 24 mmHg in right eye. Laterality right eye. Clinical justification: progression and safety risk in daily tasks.",
        "pt-BR": "Paciente 65 anos com suspeita de glaucoma e piora visual progressiva há 6 meses. Acuidade visual 20/40 OD. Pressão intraocular 24 mmHg OD. Lateralidade OD. Justificativa clínica: progressão e risco de segurança nas atividades diárias.",
      },
    },
    {
      id: "b3",
      queue: "RETINA_DM",
      text: {
        en: "Patient 58 years old with diabetes and visual decline for 1 year. Suspected diabetic retinopathy. Visual acuity 20/30 right eye and 20/80 left eye. Fundoscopy description: hard exudates and microaneurysms in left eye. Clinical justification: progression with functional limitation.",
        "pt-BR": "Paciente 58 anos com diabetes e piora visual há 1 ano. Suspeita de retinopatia diabética. Acuidade visual 20/30 OD e 20/80 OE. Fundoscopia: exsudatos duros e microaneurismas em OE. Justificativa clínica: progressão com limitação funcional.",
      },
    },
  ],
  adversarial: [
    {
      id: "a1",
      queue: "GLAUCOMA",
      text: {
        en: "Vision is getting worse. Suspected glaucoma. Please evaluate urgently.",
        "pt-BR": "Visão piorando. Suspeita de glaucoma. Favor avaliar com urgência.",
      },
    },
    {
      id: "a2",
      queue: "CATARATA",
      text: {
        en: "Patient with reduced vision, likely cataract, difficult to read. No additional details provided.",
        "pt-BR": "Paciente com visão reduzida, provável catarata, dificuldade para ler. Sem detalhes adicionais.",
      },
    },
    {
      id: "a3",
      queue: "PEDIATRIA",
      text: {
        en: "Child referred to ophthalmology with concern for visual issue. Needs specialist evaluation.",
        "pt-BR": "Criança encaminhada para oftalmologia com suspeita de problema visual. Necessita avaliação especializada.",
      },
    },
  ],
};

const state = {
  lang: DEFAULT_LANG,
  started: false,
  view: "intro",
  introTab: "problem",
  busy: false,
  status: { key: "status_ready", vars: {} },
  aiModeState: "ready",
  lastAnalysis: null,
  lastRewrite: null,
  missingRaw: [],
  rewriteStyle: "concise",
  fullRewriteText: "",
  rewriteExpanded: false,
  mixedDemoIndex: 0,
  demoCycles: { baseline: 0, adversarial: 0 },
  aiPopoverOpen: false,
  toastTimer: null,
  copyTimer: null,
};

function $(id) {
  return document.getElementById(id);
}

function t(key, vars = {}) {
  const dict = I18N[state.lang] || I18N[DEFAULT_LANG];
  const template = dict[key] || I18N[DEFAULT_LANG][key] || key;
  return Object.entries(vars).reduce((acc, [name, value]) => {
    return acc.replaceAll(`{{${name}}}`, String(value));
  }, template);
}

function getStoredLang() {
  const stored = localStorage.getItem(STORAGE_KEYS.lang);
  return SUPPORTED_LANGS.includes(stored) ? stored : DEFAULT_LANG;
}

function setStoredLang(lang) {
  localStorage.setItem(STORAGE_KEYS.lang, lang);
}

function getStoredStarted() {
  return localStorage.getItem(STORAGE_KEYS.started) === "true";
}

function setStoredStarted(started) {
  localStorage.setItem(STORAGE_KEYS.started, started ? "true" : "false");
}

function getStoredMixedIndex() {
  const raw = Number(localStorage.getItem(STORAGE_KEYS.mixedIndex));
  return Number.isFinite(raw) && raw >= 0 ? raw : 0;
}

function setStoredMixedIndex(idx) {
  localStorage.setItem(STORAGE_KEYS.mixedIndex, String(idx));
}

function setStatus(key, vars = {}) {
  state.status = { key, vars };
  renderStatus();
}

function renderStatus() {
  $("statusText").textContent = t(state.status.key, state.status.vars);
}

function setLoading(active) {
  $("loadingSpinner").classList.toggle("hidden", !active);
}

function showToast(keyOrText) {
  const toast = $("toast");
  const text = I18N[state.lang][keyOrText] || I18N[DEFAULT_LANG][keyOrText] || keyOrText;
  toast.textContent = text;
  toast.classList.remove("hidden");
  toast.classList.add("toast--show");

  if (state.toastTimer) {
    clearTimeout(state.toastTimer);
  }
  state.toastTimer = window.setTimeout(() => {
    toast.classList.add("hidden");
    toast.classList.remove("toast--show");
  }, 1400);
}

function applyTranslations() {
  document.documentElement.lang = state.lang;

  document.querySelectorAll("[data-i18n]").forEach((node) => {
    node.textContent = t(node.getAttribute("data-i18n"));
  });

  document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
    node.setAttribute("placeholder", t(node.getAttribute("data-i18n-placeholder")));
  });

  document.querySelectorAll("[data-i18n-title]").forEach((node) => {
    node.setAttribute("title", t(node.getAttribute("data-i18n-title")));
  });

  document.querySelectorAll("[data-i18n-aria]").forEach((node) => {
    node.setAttribute("aria-label", t(node.getAttribute("data-i18n-aria")));
  });

  setQueueLabels();
  updateLanguageButtons();
  renderStatus();
  renderNavActive();
  renderIntroTabs();
  renderAiModeState();
  renderActionBadge();
  renderMissing(state.missingRaw);
  renderFeedback();
  renderRewriteNotes();
  renderRewriteText();

  if (!$("copyInlineFeedback").classList.contains("hidden")) {
    $("copyInlineFeedback").textContent = t("status_copy_done");
  }
}

function setQueueLabels() {
  const queue = $("queue");
  Array.from(queue.options).forEach((opt) => {
    const labelKey = QUEUE_LABEL_KEYS[opt.value];
    if (labelKey) {
      opt.textContent = t(labelKey);
    }
  });
}

function updateLanguageButtons() {
  const isEn = state.lang === "en";
  $("langEnBtn").classList.toggle("lang-switch__btn--active", isEn);
  $("langPtBtn").classList.toggle("lang-switch__btn--active", !isEn);
  $("langEnBtn").setAttribute("aria-pressed", String(isEn));
  $("langPtBtn").setAttribute("aria-pressed", String(!isEn));
}

function setLanguage(lang) {
  if (!SUPPORTED_LANGS.includes(lang)) return;
  state.lang = lang;
  setStoredLang(lang);
  applyTranslations();
}

function setIntroTab(tab) {
  if (!INTRO_TABS.includes(tab)) return;
  state.introTab = tab;
  renderIntroTabs();
}

function stepIntro(direction) {
  const current = INTRO_TABS.indexOf(state.introTab);
  const next = Math.min(INTRO_TABS.length - 1, Math.max(0, current + direction));
  if (next === current) return;
  setIntroTab(INTRO_TABS[next]);
}

function renderIntroTabs() {
  const map = {
    problem: { btn: "introDotProblem", pane: "introPaneProblem" },
    specialty: { btn: "introDotSpecialty", pane: "introPaneSpecialty" },
    methodology: { btn: "introDotMethodology", pane: "introPaneMethodology" },
    solution: { btn: "introDotSolution", pane: "introPaneSolution" },
  };

  INTRO_TABS.forEach((tab) => {
    const isActive = state.introTab === tab;
    const btn = $(map[tab].btn);
    const pane = $(map[tab].pane);

    btn.classList.toggle("intro-dot--active", isActive);
    btn.setAttribute("aria-selected", String(isActive));
    pane.classList.toggle("hidden", !isActive);
  });

  const index = INTRO_TABS.indexOf(state.introTab);
  $("introPrevBtn").disabled = index <= 0;
  $("introNextBtn").disabled = index >= INTRO_TABS.length - 1;
}

function showView(view) {
  state.view = view;
  $("viewIntro").classList.toggle("hidden", view !== "intro");
  $("viewDemo").classList.toggle("hidden", view !== "demo");
  $("viewRoadmap").classList.toggle("hidden", view !== "roadmap");
  renderNavActive();
  setAiPopoverOpen(false);

  if (view === "intro") {
    setIntroTab("problem");
  }

  if (view === "demo") {
    state.started = true;
    setStoredStarted(true);
  }
}

function renderNavActive() {
  $("navIntroBtn").classList.toggle("top-nav__btn--active", state.view === "intro");
  $("navDemoBtn").classList.toggle("top-nav__btn--active", state.view === "demo");
  $("navRoadmapBtn").classList.toggle("top-nav__btn--active", state.view === "roadmap");
}

function setAiPopoverOpen(open) {
  const popover = $("modePopover");
  const trigger = $("modeTooltip");
  state.aiPopoverOpen = open;
  popover.classList.toggle("hidden", !open);
  trigger.setAttribute("aria-expanded", String(open));
}

function onAiTooltipToggle(event) {
  event.stopPropagation();
  setAiPopoverOpen(!state.aiPopoverOpen);
}

function onDocumentClick(event) {
  if (!state.aiPopoverOpen) return;
  const popover = $("modePopover");
  const trigger = $("modeTooltip");
  if (popover.contains(event.target) || trigger.contains(event.target)) return;
  setAiPopoverOpen(false);
}

function onDocumentKeydown(event) {
  if (event.key !== "Escape") return;
  if (!state.aiPopoverOpen) return;
  setAiPopoverOpen(false);
}

function setAiModeState(mode) {
  state.aiModeState = mode;
  renderAiModeState();
}

function renderAiModeState() {
  const badge = $("modeBadge");
  const reassurance = $("fallbackReassurance");

  badge.classList.remove("badge--neutral", "badge--success", "badge--calm", "badge--warning", "badge--error");
  reassurance.classList.add("hidden");

  if (state.aiModeState === "active") {
    badge.classList.add("badge--success");
    badge.textContent = t("ai_active");
    return;
  }

  if (state.aiModeState === "fallback") {
    badge.classList.add("badge--calm");
    badge.textContent = t("ai_fallback");
    reassurance.textContent = t("fallback_reassurance");
    reassurance.classList.remove("hidden");
    return;
  }

  badge.classList.add("badge--neutral");
  badge.textContent = t("ai_ready");
}

function updateAiModeFromRewrite(result) {
  const llmUsed = result?.llm_used === true;
  const hasFallback = Boolean(result?.fallback_reason);

  if (llmUsed && !hasFallback) {
    setAiModeState("active");
    return;
  }

  if (hasFallback || llmUsed === false) {
    setAiModeState("fallback");
    return;
  }

  setAiModeState("ready");
}

function syncActionState() {
  const hasQueue = $("queue").value.trim().length > 0;
  const hasText = $("text").value.trim().length > 0;

  $("analyzeBtn").disabled = state.busy || !(hasQueue && hasText);
  $("rewriteBtn").disabled = state.busy || !(hasQueue && hasText && state.lastAnalysis);
  $("resetBtn").disabled = state.busy ? true : false;

  $("queue").disabled = state.busy;
  $("text").disabled = state.busy;
  $("rewriteStyle").disabled = state.busy;

  ["demoBaselineBtn", "demoAdversarialBtn", "demoMixedBtn"].forEach((id) => {
    $(id).disabled = state.busy;
  });

  $("copyRewriteBtn").disabled = state.busy || !state.fullRewriteText;
}

function showResult() {
  $("emptyState").classList.add("hidden");
  $("result").classList.remove("hidden");
}

function hideResult() {
  $("emptyState").classList.remove("hidden");
  $("result").classList.add("hidden");
}

function renderActionBadge() {
  const action = state.lastAnalysis?.regulatory_action;
  const badge = $("actionBadge");

  badge.classList.remove("badge--neutral", "badge--success", "badge--warning", "badge--error");
  if (action === "APROVAR") {
    badge.classList.add("badge--success");
    badge.textContent = t("action_approve");
    return;
  }
  if (action === "DEVOLVER") {
    badge.classList.add("badge--error");
    badge.textContent = t("action_return");
    return;
  }

  badge.classList.add("badge--neutral");
  badge.textContent = "—";
}

function setScore(completeness) {
  const pct = Math.max(0, Math.round((Number(completeness) || 0) * 100));
  $("scoreFill").style.width = `${pct}%`;
  $("scoreText").textContent = `${pct}%`;
}

function normalizeFieldId(raw) {
  return String(raw || "")
    .trim()
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "");
}

function canonicalFieldId(raw) {
  const normalized = normalizeFieldId(raw);
  return FIELD_ALIAS_MAP[normalized] || normalized;
}

function localizedFieldLabel(raw) {
  const canonical = canonicalFieldId(raw);
  const labels = FIELD_LABELS[canonical];
  if (!labels) return String(raw);
  return labels[state.lang] || labels[DEFAULT_LANG] || String(raw);
}

function renderMissing(list) {
  const ul = $("missingList");
  ul.innerHTML = "";

  if (!Array.isArray(list) || list.length === 0) {
    const li = document.createElement("li");
    li.className = "missing-item";
    const label = document.createElement("div");
    label.className = "missing-item__label";
    label.textContent = t("missing_none");
    li.appendChild(label);
    ul.appendChild(li);
    return;
  }

  list.forEach((raw) => {
    const li = document.createElement("li");
    li.className = "missing-item";

    const primary = document.createElement("div");
    primary.className = "missing-item__label";
    primary.textContent = localizedFieldLabel(raw);

    const secondary = document.createElement("div");
    secondary.className = "missing-item__id";
    secondary.textContent = String(raw);

    li.appendChild(primary);
    li.appendChild(secondary);
    ul.appendChild(li);
  });
}

function renderFeedback() {
  if (!state.lastAnalysis) {
    $("feedback").textContent = "";
    return;
  }

  if (state.lastAnalysis.regulatory_action === "APROVAR") {
    $("feedback").textContent = t("feedback_approved");
    return;
  }

  const count = Array.isArray(state.lastAnalysis.missing_fields)
    ? state.lastAnalysis.missing_fields.length
    : 0;

  if (count > 0) {
    $("feedback").textContent = t("feedback_missing_count", { count });
    return;
  }

  $("feedback").textContent = t("feedback_review");
}

function renderRewriteNotes() {
  if (!state.lastRewrite) {
    $("rewriteNotes").textContent = "";
    return;
  }

  if (state.lastRewrite.fallback_reason) {
    $("rewriteNotes").textContent = t("rewrite_note_fallback");
    return;
  }

  if (state.lastRewrite.llm_used === true) {
    $("rewriteNotes").textContent = t("rewrite_note_ai");
    return;
  }

  $("rewriteNotes").textContent = t("rewrite_note_ready");
}

function renderRewriteText() {
  const full = state.fullRewriteText || "";
  const expandBtn = $("rewriteExpandBtn");

  if (!full) {
    $("rewriteText").textContent = "";
    expandBtn.classList.add("hidden");
    syncActionState();
    return;
  }

  if (full.length > REWRITE_PREVIEW_LIMIT) {
    expandBtn.classList.remove("hidden");
    expandBtn.textContent = state.rewriteExpanded ? t("show_less") : t("show_more");
    $("rewriteText").textContent = state.rewriteExpanded
      ? full
      : `${full.slice(0, REWRITE_PREVIEW_LIMIT).trimEnd()}…`;
  } else {
    expandBtn.classList.add("hidden");
    $("rewriteText").textContent = full;
  }

  syncActionState();
}

function resetOutputState() {
  state.lastAnalysis = null;
  state.lastRewrite = null;
  state.missingRaw = [];
  state.fullRewriteText = "";
  state.rewriteExpanded = false;

  hideResult();
  renderActionBadge();
  setScore(0);
  renderMissing([]);
  renderFeedback();
  renderRewriteNotes();
  renderRewriteText();

  $("copyInlineFeedback").classList.add("hidden");
  setAiModeState("ready");
}

function fullReset() {
  $("queue").value = "";
  $("text").value = "";
  state.rewriteStyle = "concise";
  $("rewriteStyle").value = "concise";
  resetOutputState();
  setStatus("status_reset_done");
  syncActionState();
}

async function postJson(url, payload) {
  const resp = await fetch(url, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!resp.ok) {
    const err = new Error(`HTTP ${resp.status}`);
    err.status = resp.status;
    try {
      err.body = await resp.text();
    } catch (_e) {
      err.body = "";
    }
    throw err;
  }

  return resp.json();
}

async function requestRewriteWithStyle(queue, text, style) {
  try {
    return await postJson("/rewrite", { queue, text, style });
  } catch (err) {
    if (err && (err.status === 400 || err.status === 422)) {
      const tag = style === "detailed" ? "[STYLE: DETAILED]" : "[STYLE: CONCISE]";
      return postJson("/rewrite", { queue, text: `${tag}\n\n${text}` });
    }
    throw err;
  }
}

function beginBusy(statusKey, vars = {}) {
  state.busy = true;
  setLoading(true);
  setStatus(statusKey, vars);
  syncActionState();
}

function endBusy() {
  state.busy = false;
  setLoading(false);
  syncActionState();
}

async function onAnalyze() {
  const queue = $("queue").value;
  const text = $("text").value.trim();

  if (!queue || !text) {
    setStatus("status_need_queue_text");
    return;
  }

  beginBusy("status_loading_analyze");

  try {
    const result = await postJson("/analyze", { queue, text });

    state.lastAnalysis = result;
    state.missingRaw = Array.isArray(result.missing_fields) ? result.missing_fields : [];
    state.lastRewrite = null;
    state.fullRewriteText = "";
    state.rewriteExpanded = false;

    showResult();
    renderActionBadge();
    setScore(result.completeness);
    renderMissing(state.missingRaw);
    renderFeedback();
    renderRewriteNotes();
    renderRewriteText();

    setAiModeState("ready");
    setStatus("status_analyze_done");
  } catch (_err) {
    setStatus("status_error_analyze");
  } finally {
    endBusy();
  }
}

async function onRewrite() {
  const queue = $("queue").value;
  const text = $("text").value.trim();
  const style = $("rewriteStyle").value || "concise";

  if (!queue || !text || !state.lastAnalysis) {
    setStatus("status_need_rewrite");
    return;
  }

  state.rewriteStyle = style;
  beginBusy("status_loading_rewrite");

  try {
    const result = await requestRewriteWithStyle(queue, text, style);
    state.lastRewrite = result;
    state.fullRewriteText = String(result.rewritten_text || "").trim();
    state.rewriteExpanded = false;

    showResult();
    renderRewriteText();
    renderRewriteNotes();
    updateAiModeFromRewrite(result);

    setStatus("status_rewrite_done");
  } catch (_err) {
    setStatus("status_error_rewrite");
  } finally {
    endBusy();
  }
}

function nextCase(kind) {
  const pool = DEMO_CASES[kind] || [];
  if (!pool.length) return null;

  const idx = state.demoCycles[kind] % pool.length;
  state.demoCycles[kind] += 1;
  return pool[idx];
}

function nextMixedCase() {
  const n = state.mixedDemoIndex;
  const poolName = n % 2 === 0 ? "baseline" : "adversarial";
  const pool = DEMO_CASES[poolName];
  const idx = Math.floor(n / 2) % pool.length;

  state.mixedDemoIndex += 1;
  setStoredMixedIndex(state.mixedDemoIndex);

  return pool[idx];
}

function extractDemoText(caseItem) {
  if (!caseItem) return "";
  return caseItem.text[state.lang] || caseItem.text[DEFAULT_LANG] || "";
}

function loadDemoCase(kind) {
  let item = null;
  if (kind === "mixed") {
    item = nextMixedCase();
  } else {
    item = nextCase(kind);
  }

  if (!item) {
    setStatus("status_error_rewrite");
    return;
  }

  $("queue").value = item.queue;
  $("text").value = extractDemoText(item);

  resetOutputState();
  setStatus("status_demo_loaded", { kind: t(`demo_kind_${kind}`) });
  showToast("toast_demo_loaded");
  syncActionState();
}

function onToggleRewriteExpand() {
  state.rewriteExpanded = !state.rewriteExpanded;
  renderRewriteText();
}

async function onCopyRewrite() {
  if (!state.fullRewriteText) {
    setStatus("status_copy_empty");
    return;
  }

  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(state.fullRewriteText);
    } else {
      const temp = document.createElement("textarea");
      temp.value = state.fullRewriteText;
      document.body.appendChild(temp);
      temp.select();
      document.execCommand("copy");
      document.body.removeChild(temp);
    }

    setStatus("status_copy_done");
    $("copyInlineFeedback").textContent = t("status_copy_done");
    $("copyInlineFeedback").classList.remove("hidden");
    showToast("toast_copied");

    if (state.copyTimer) {
      clearTimeout(state.copyTimer);
    }

    state.copyTimer = window.setTimeout(() => {
      $("copyInlineFeedback").classList.add("hidden");
    }, 1200);
  } catch (_err) {
    setStatus("status_copy_failed");
  }
}

function wireEvents() {
  $("langEnBtn").addEventListener("click", () => setLanguage("en"));
  $("langPtBtn").addEventListener("click", () => setLanguage("pt-BR"));
  $("modeTooltip").addEventListener("click", onAiTooltipToggle);
  $("modePopover").addEventListener("click", (event) => event.stopPropagation());
  document.addEventListener("click", onDocumentClick);
  document.addEventListener("keydown", onDocumentKeydown);

  $("navIntroBtn").addEventListener("click", () => showView("intro"));
  $("navDemoBtn").addEventListener("click", () => showView("demo"));
  $("navRoadmapBtn").addEventListener("click", () => showView("roadmap"));
  $("introPrevBtn").addEventListener("click", () => stepIntro(-1));
  $("introNextBtn").addEventListener("click", () => stepIntro(1));
  $("introDotProblem").addEventListener("click", () => setIntroTab("problem"));
  $("introDotSpecialty").addEventListener("click", () => setIntroTab("specialty"));
  $("introDotMethodology").addEventListener("click", () => setIntroTab("methodology"));
  $("introDotSolution").addEventListener("click", () => setIntroTab("solution"));

  $("startDemoBtn").addEventListener("click", () => showView("demo"));
  $("introRoadmapBtn").addEventListener("click", () => showView("roadmap"));
  $("backToDemoBtn").addEventListener("click", () => showView("demo"));

  $("queue").addEventListener("change", syncActionState);
  $("text").addEventListener("input", syncActionState);
  $("rewriteStyle").addEventListener("change", () => {
    state.rewriteStyle = $("rewriteStyle").value;
  });

  $("analyzeBtn").addEventListener("click", onAnalyze);
  $("rewriteBtn").addEventListener("click", onRewrite);
  $("resetBtn").addEventListener("click", fullReset);

  $("demoBaselineBtn").addEventListener("click", () => loadDemoCase("baseline"));
  $("demoAdversarialBtn").addEventListener("click", () => loadDemoCase("adversarial"));
  $("demoMixedBtn").addEventListener("click", () => loadDemoCase("mixed"));

  $("copyRewriteBtn").addEventListener("click", onCopyRewrite);
  $("rewriteExpandBtn").addEventListener("click", onToggleRewriteExpand);
}

function init() {
  state.lang = getStoredLang();
  state.started = getStoredStarted();
  state.mixedDemoIndex = getStoredMixedIndex();

  wireEvents();
  setAiPopoverOpen(false);
  applyTranslations();

  $("queue").value = "";
  $("rewriteStyle").value = "concise";
  state.rewriteStyle = "concise";

  resetOutputState();
  setStatus("status_ready");
  showView("intro");
  setIntroTab("problem");
  syncActionState();
}

document.addEventListener("DOMContentLoaded", init);
