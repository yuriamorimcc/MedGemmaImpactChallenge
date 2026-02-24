# **MINI MANUAL DE MARCA — SISREGINA**

**Diretrizes Visuais para UI/UX (MVP Hackathon)**

---

## **1\) Visão da marca**

O SISREGINA representa a intersecção entre memória institucional (o elefante), cuidado clínico (o laço de conscientização) e precisão tecnológica (os nós de circuito), operando como um auditor cognitivo silencioso e eficiente. A personalidade da marca é calma, confiável, precisa e estritamente pedagógica (nunca punitiva), transmitindo uma sensação de *“quiet confidence”* que respeita a autoridade médica e reduz o ruído visual em um ambiente de alta carga cognitiva.

---

## **2\) Logo (regras de uso)**

* **Versão primária:** O símbolo isolado do elefante em outline (marca principal para avatares, *loading states* e cabeçalhos compactos).  
* **Versão secundária:** Símbolo acompanhado do *wordmark* "SISREGINA" à direita, em tipografia sem serifa geométrica e peso médio (usar apenas em telas de login, *splash screens* ou *footers* institucionais).  
* **Versão avatar/persona:** O próprio símbolo primário inserido em um contêiner circular com fundo leve (Accent), usado exclusivamente para assinar os *feedbacks* de reescrita do assistente na interface.  
* **Área de proteção (*clear space*):** A margem ao redor do logo deve ser equivalente à largura da "orelha" do elefante, garantindo respiro e legibilidade.  
* **Tamanho mínimo recomendado:** Favicon (16px), UI badge/Avatar (32px), Header lockup (48px de altura), Slide de apresentação (120px).  
* **O que NÃO fazer:**  
  1. Não distorcer as proporções (esticar ou amassar).  
  2. Não aplicar *drop shadows*, brilhos ou efeitos 3D.  
  3. Não alterar a espessura do traço original do ícone.  
  4. Não aplicar gradientes no traço (manter cor sólida).  
  5. Não utilizar sobre fundos fotográficos complexos (usar apenas fundos sólidos ou *patterns* muito sutis).  
  6. Não cortar pedaços do símbolo ou remover o laço/circuitos.

---

## **3\) Cores (paleta para UI minimalista)**

A paleta é extraída diretamente do tom institucional do logo, equilibrada com cinzas neutros para criar uma interface clínica, limpa e de alto contraste.

| Nome | HEX | Intenção | Casos de uso |
| :---- | :---- | :---- | :---- |
| **Primary (Teal)** | \#1B8787 | Transmite saúde, inovação e calma. | Ícone do logo, botões primários de ação, *toggles* ativos. |
| **Primary-dark** | \#125A5A | Garante contraste acessível e estado de foco. | Texto sobre fundos Primary, *hover* de botões primários. |
| **Accent (Light)** | \#E6F2F2 | Cria hierarquia sem pesar visualmente. | Fundo de *badges*, contêiner do avatar SISREGINA, linhas de tabela. |
| **Neutral-900** | \#1A1A1A | Proporciona máxima legibilidade para leitura densa. | Títulos, textos de laudos e conteúdo principal. |
| **Neutral-600** | \#666666 | Reduz a carga cognitiva em metadados. | *Labels* de formulário, *placeholders*, *captions* auxiliares. |
| **Neutral-100** | \#F5F5F5 | Separa seções suavemente sem uso de linhas pesadas. | Fundo de *cards*, área de painel secundário. |
| **Background** | \#FFFFFF | Mantém a interface higiênica e focada. | Fundo global da aplicação e áreas de edição de texto. |

*   
  **Acessibilidade:** Nunca utilize a cor Primary (\#1B8787) para textos corridos pequenos sobre fundo branco; reserve-a para elementos de interface e *badges*, utilizando Neutral-900 para garantir conformidade de contraste (WCAG AA).

---

## **4\) Tipografia**

A tipografia deve ser utilitária, rápida para carregar (apoiando o modelo *offline-first*) e altamente legível em telas de baixa resolução (comuns em unidades do SUS).

* **Opção A (Recomendada \- System UI):** system-ui, \-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif. *Carregamento instantâneo, sem dependência de rede, usando a fonte nativa mais otimizada do SO.*  
* **Opção B (Alternativa Google Font):** Inter. *Caso seja necessário parear design em apresentações, mantém o rigor geométrico e neutralidade.*

| Hierarquia | Estilo Sugerido | Intenção / Uso |
| :---- | :---- | :---- |
| **H1 (Header)** | 24px, Semi-Bold (600), Neutral-900 | Título da tela principal (ex.: "Nova Regulação \- Oftalmologia"). |
| **H2 (Section)** | 16px, Medium (500), Neutral-900 | Cabeçalhos de painéis ou seções de *cards* (ex.: "Checklist Normativo"). |
| **Body (Main)** | 14px, Regular (400), Neutral-900 | Textareas de justificativa clínica, resultados do assistente. |
| **Caption (Meta)** | 12px, Regular (400), Neutral-600 | Metadados, latency\_ms, *timestamp*, *hints* sob campos de formulário. |

---

## **5\) Iconografia e ilustração**

* **Regras para ícones UI:** Devem ser em formato *outline* (linha), com espessura constante de 1.5px a 2px, cantos arredondados, combinando com a suavidade do logotipo primário.  
* **Marca d'água:** O símbolo do elefante pode ser usado como marca d'água no centro da área de resultados (*empty state*) com opacidade de 3% e cor Neutral-900, preenchendo o vazio com elegância.  
* **Uso de mascote:** Não antropomorfizar o elefante (sem olhos piscando, sorrisos ou balões de fala em formato de HQ). A humanização vem do *tom do texto* gerado pela IA, não de animações infantis no logo.

---

## **6\) Componentes UI (design system mínimo)**

Os *design tokens* refletem um layout modular de "prontuário digital moderno".

* **Spacing:** Sistema de base 8 (8px, 16px, 24px, 32px). *Cria ritmo previsível e facilita a construção do grid CSS sem frameworks pesados.*  
* **Radius:** 8px universal para *cards*, botões e *inputs*. *Suaviza a interface médica, que historicamente é dura e pontiaguda, sem parecer um app social.*  
* **Border:** 1px sólido \#E0E0E0 (Neutral-200). *Delimita áreas de forma técnica e discreta.*  
* **Shadow:** 0 2px 4px rgba(0,0,0,0.04). *Apenas em modais e painéis flutuantes (como sugestão de reescrita), para destacar elevação leve.*  
* **Estados Semânticos (Cores Suaves para Badges/Alertas):**  
  * *Success:* Fundo \#E8F5E9, Texto \#2E7D32 (Critérios atendidos).  
  * *Warning:* Fundo \#FFF3E0, Texto \#E65100 (Faltam campos).  
  * *Error/Devolução:* Fundo \#FFEBEE, Texto \#C62828 (Ação bloqueada/Inadequado).  
  * *Info:* Fundo \#E3F2FD, Texto \#1565C0 (Dicas de preenchimento).  
* **Toggles:** O *toggle* de "IA Turbo" deve mudar de Neutral-200 (desligado) para Primary (ligado), com um *label* claro de estado.

---

## **7\) Motion e microinterações**

O movimento deve ser estritamente funcional, não decorativo.

* **Transições gerais:** 150ms ease-in-out para *hovers* de botões e *focus* de formulários. *Garante sensação de sistema responsivo e nativo.*  
* **Loading state (Analyze/Rewrite):** Uma pulsação muito suave de opacidade (100% para 40%) no símbolo do elefante, ou um *spinner* circular minimalista de 2px usando a cor Primary.

---

## **8\) Exemplos práticos aplicados ao MVP**

**Mockup 1: Tela de Análise (Layout Split-Screen Desktop)**

* **Lado Esquerdo (Entrada de Dados \- 60%):** Cabeçalho simples com o logo. Dropdown de "Fila" (ex.: Oftalmologia). Abaixo, um grande textarea limpo para a justificativa médica. Rodapé com *toggle* discreto \["Modo IA Turbo"\] e botão primário largo \["Analisar Justificativa"\].  
* **Lado Direito (Painel de Resultados \- 40%, Fundo Neutral-100):** Exibe o score\_0\_10 em uma *badge* no topo. Abaixo, uma lista de validação estilo *checklist* (ícones de *check* verde ou *alert* laranja) consumindo o missing\_fields. No final, um painel em destaque com o next\_best\_action e o botão secundário \["Gerar Sugestão de Reescrita"\].

**Mockup 2: Comportamento de Fallback / Modo Offline**

* **Cabeçalho da UI:** Exibe uma *badge* cinza elegante ao lado do logo escrito Modo Offline (Motor de Regras Ativo).  
* **Interação:** O *toggle* de "Modo IA Turbo" fica desabilitado (*greyed out*). Se o usuário clicar, um *tooltip* minimalista informa: *"Sem conexão. Utilizando análise determinística local."* O sistema processa o textarea normalmente, gerando os *flags* e *missing fields* sem latência visível, comprovando a robustez do *core*.

---

## **9\) Entregáveis de assets (checklist para exportação)**

Para garantir a implementação perfeita do front-end *vanilla*, produza e organize os seguintes arquivos:

* \[ \] logo-sisregina-mark-primary.svg (Símbolo oficial em HEX \#1B8787)  
* \[ \] logo-sisregina-mark-mono.svg (Versão toda em Neutral-900 para impressão/alto contraste)  
* \[ \] logo-sisregina-mark-white.svg (Versão 100% branca para fundos escuros, se necessário)  
* \[ \] logo-sisregina-lockup.svg (Símbolo \+ Texto lado a lado)  
* \[ \] favicon-16x16.png e favicon-32x32.png (Extraídos apenas da cabeça do elefante, simplificando o traço se necessário)  
* \[ \] app-icon-512x512.png (Ícone centralizado em fundo Primary, para *PWA add-to-homescreen*)  
* \[ \] avatar-sisregina.png (Símbolo em fundo Accent circular para respostas do chat/UI)

