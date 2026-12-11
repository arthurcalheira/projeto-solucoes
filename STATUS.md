# Status do projeto

> **Leia isto primeiro ao retomar o trabalho.** Atualizado em 11/12/2026, no
> fechamento da sessão após os 3 primeiros pedidos de demo e a validação da
> copy curta "Fura-Recepção". Atualize a cada sessão (decisões novas, o que
> mudou, próximos passos).

## Onde estamos, em uma frase

O agente é **multi-nicho** (**Energia Solar**, **Odontologia/Estética** e
**Advocacia Previdenciária**), com **transcrição de áudio**, **webhook de Voz IA
(`/webhook/voz`)**, **44 testes passando** e **Docker validado**; na frente
comercial na **RMS/BA** (41 alvos no CRM), já temos **3 pedidos de demo
recebidos** (**Camaçari Sol & Energia**, **PHD Energia Solar** e **Aline Andrade
Estética**), validando que a copy curta **"Fura-Recepção"** destravou clínicas
em 25 min. O próximo objetivo é converter esses leads quentes em reuniões de
15 min e fechar o 1º piloto pago (sem contrato jurídico formal na etapa piloto).

## Decisões tomadas

| Decisão | Escolha | Onde está |
|---|---|---|
| Nichos do Sprint comercial (RMS/BA) | **3 frentes em paralelo** (priorizando quem já paga equipe mensal de atendimento): **1º Clínicas odonto/estética**, **2º Integradoras de energia solar**, **3º Escritórios de advocacia** | [`03-comercial/oferta-e-escada.md`](03-comercial/oferta-e-escada.md) |
| Região e canal de ataque | **Salvador, Lauro de Freitas, Camaçari e Candeias (RMS/BA)** via **e-mail frio 1 a 1 + WhatsApp 1 a 1** | [`07-prospeccao/playbook-prospeccao-rms.md`](07-prospeccao/playbook-prospeccao-rms.md) |
| Oferta de entrada + Voz | **Piloto pago de 30 dias (R$ 1.000–1.500)** de atendimento no WhatsApp (texto, fotos/PDFs e áudio) + **upgrade para atendimento telefônico por voz com IA** | [`03-comercial/oferta-e-escada.md`](03-comercial/oferta-e-escada.md) |
| Marca | Pausada por enquanto (abordagem em primeira pessoa até validar os primeiros pilotos) | [`00-estrategia/marca.md`](00-estrategia/marca.md) |
| Modelo do agente | **Claude Haiku 5.5, esforço `high`** (~US$ 0,01 por triagem, estimativa). Comparar com o Opus 5.5 nas conversas de teste | [`agente/README.md`](agente/README.md) |
| Linguagem do agente | Python + FastAPI + SDK `anthropic` + SQLite WAL + Whisper/Groq + Webhook Voz IA | [`agente/`](agente/) |
| Assinatura do Claude para os sócios | **Plano Team, 2 assentos Standard**. Nunca compartilhar uma conta (proibido pelos termos) | [`00-estrategia/ferramentas-e-workflow.md`](00-estrategia/ferramentas-e-workflow.md) |
| Chave da API | Criada em `platform.claude.com/settings/keys`, **sempre com workspace**. Pessoal para testes; de **conta de serviço** em produção | seção "Chave da API" abaixo |

## O que existe

| Área | Situação | Arquivos |
|---|---|---|
| Estratégia e catálogo base | Pronto (material anterior preservado em `_arquivo/` onde foi substituído) | `00-estrategia/`, `01-catalogo/` |
| Kit comercial RMS/BA (oferta WhatsApp + Voz, diagnóstico, proposta 1 pág., objeções) | **Novo e pronto** para os 3 nichos | `03-comercial/` |
| Playbook + 41 prospects reais na RMS/BA + 17 e-mails frios + 34 scripts WhatsApp + CRM | **Em execução** (Lote 1 WhatsApp enviado em 08/12; Lotes 2 e 3 prontos) | `07-prospeccao/` |
| Material anterior de prospecção nacional (68 escritórios previdenciários) | Arquivado (disponível para consulta) | `03-comercial/_arquivo/`, `07-prospeccao/_arquivo/` |
| Guia de triagem previdenciária | Pronto, **falta revisão de um advogado previdenciário** | `02-verticais/advocacia/previdenciario/triagem-por-beneficio.md` |
| Demos clicáveis (Advocacia, Odonto/Estética e Energia Solar) | **Publicadas na Vercel** (`https://demos-atendimento-ba.vercel.app`) | `demo/` |
| Agente multi-nicho (WhatsApp + Áudio Whisper/Groq + Webhook Voz IA + painel + SQLite WAL) | **Pronto no código**, **44 testes passando** sem chamar API | `agente/` |
| Perfis prontos por nicho | **3 perfis** (Energia Solar, Odontologia/Estética, Previdenciário) | `agente/perfis/`, `agente/prompts/`, `agente/guias/` |
| Conversas de teste (20 cenários previdenciários) | Prontas, **nunca rodadas contra API real** | `agente/avaliacao/` |
| Deploy (Docker) | **Build e smoke test validados nos 3 perfis** | `agente/Dockerfile`, `agente/DEPLOY.md`, `agente/VOZ.md` |
| Checklist do piloto e rascunho de contrato | Prontos; o contrato **precisa de revisão jurídica** | `04-entrega/checklist-piloto-prev01.md`, `05-compliance/contrato-piloto-rascunho.md` |

## Links

- **Portal de demos (público):** https://demos-atendimento-ba.vercel.app
  - **Energia Solar:** https://demos-atendimento-ba.vercel.app/solar (B2B: `#comercial`)
  - **Odontologia / Estética:** https://demos-atendimento-ba.vercel.app/odonto (Estética: `#estetica`)
  - **Advocacia:** https://demos-atendimento-ba.vercel.app/advocacia (Várias áreas: `#varias-areas`)
- **Repositório:** https://github.com/arthurcalheira/projeto-solucoes

## Próximos passos

### Vendas e prospecção — RMS/BA (prioridade)
1. [x] Criar e publicar na Vercel as 3 demos clicáveis (`https://demos-atendimento-ba.vercel.app`)
2. [x] Enviar **Lote 1 no WhatsApp** (9 empresas, 08/12) + pesquisa de copy B2B 2026 + reescrita do **Lote 3** no formato curto **"Fura-Recepção"** (12 clínicas Odonto/Estética com nomes dos decisores)
3. [ ] Acompanhar e converter as **3 demos já enviadas** (**Camaçari Sol & Energia**, **PHD Energia Solar** e **Aline Andrade Estética** — follow-up com Deise em 14/12) em chamadas de 15 min
4. [ ] Enviar **Lote 3 — Bloco B** (6 clínicas restantes), follow-up único nos 8 sem resposta do Lote 1 e testar Direct no Instagram (`@dentare.odonto.clinica`, `@salvadordentalstudio`, `@performodontovilas`) + abordagem quente na **VT Odontologia**
5. [ ] Rodar reuniões de diagnóstico ([`03-comercial/roteiro-diagnostico.md`](03-comercial/roteiro-diagnostico.md)) e fechar 1º Piloto 30 dias com combinado simples de 1 página ([`03-comercial/modelo-proposta.md`](03-comercial/modelo-proposta.md), sem contrato jurídico formal por enquanto)

### Agente e Voz (técnico)
1. [x] Refatorar agente para multi-nicho com perfis prontos (Energia Solar, Odontologia/Estética, Previdenciário)
2. [x] Ligar transcrição de áudio do WhatsApp (`agente/app/transcricao.py`, Groq/OpenAI Whisper)
3. [x] Criar webhook de Voz IA (`POST /webhook/voz`, Retell/Vapi/ElevenLabs + guia `agente/VOZ.md`) e unificar canal no painel
4. [x] Ativar SQLite WAL + declarar `httpx` + validar build e smoke test Docker nos 3 perfis
5. [ ] Criar `ANTHROPIC_API_KEY` (com workspace) e `TRANSCRICAO_API_KEY` (Groq/OpenAI) no `.env` e rodar `python simulador.py` testando PDF real de conta Coelba e áudio
6. [ ] Subir o container no provedor escolhido (Railway / Render / Fly.io) seguindo `agente/DEPLOY.md`
7. [ ] Configurar número BR na plataforma de Voz IA (Retell/Vapi/ElevenLabs) apontando para `POST /webhook/voz` quando fechar o primeiro upgrade de Voz

### Se um cliente fechar
Prometa o início do piloto para **10 a 15 dias úteis** (2 a 3 semanas). Siga o
`04-entrega/checklist-piloto-prev01.md` (adaptando para o nicho) e peça os
dados da Meta no mesmo dia.

## Informações importantes para lembrar

### Regras do agente (inegociáveis)
- **Advocacia:** nunca diz se a pessoa tem direito, nunca promete resultado nem valor, nunca pede senha do gov.br.
- **Odontologia/Estética:** nunca dá diagnóstico clínico, nunca medica, nunca promete resultado estético nem divulga tabela proibida pelo CFO/CFM.
- **Energia Solar:** nunca fecha preço final nem promete economia garantida sem validação da engenharia.
- Em qualquer nicho: passa para uma pessoa quando precisa.

### Chave da API
- Console: `platform.claude.com/settings/keys` → **Create key**.
- **Sempre escolher um workspace**, senão o código do agente não funciona
  (faltaria o cabeçalho de workspace).
- A chave aparece uma vez só: guardar no cofre de senhas e no `agente/.env`
  (que nunca vai para o repositório).
- A API é paga à parte da assinatura do Claude (pré-paga, em Billing).

### WhatsApp e a Meta
- Usar a **API oficial**. APIs não oficiais podem bloquear o número.
- Regra da Meta desde 15/01/2026: proibidos assistentes de IA de uso geral;
  **bots de atendimento da própria empresa são permitidos** (o nosso caso).
  No Brasil, o CADE obrigou a liberar a IA de terceiros. Pode haver cobrança
  por mensagem: conferir antes de cada implantação.
- Mensagem livre só até 24 h depois da última mensagem do cliente. Depois
  disso, só com modelo aprovado pela Meta.

### O que o agente ainda não faz
- **Lembrete automático de documentos/consultas** (exige template aprovado pela Meta).
- **Cópia dos documentos para o Drive:** hoje eles abrem pelo painel.
- **Roteiro detalhado de trabalhista e consumidor:** existe na demo; no agente real, falta criar os guias específicos se fecharmos escritório generalista.

### Rodar o agente no computador (resumo)
Instalar Python e VS Code, criar o `agente/.env` com a chave e escolher `EMPRESA_CONFIG`:
- **Mac/Linux:** `cd agente`, `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -r requirements-dev.txt`, `python simulador.py`
- **Windows:** `cd agente`, `py -m venv .venv`, `.venv\Scripts\Activate.ps1`, `pip install -r requirements-dev.txt`, `python simulador.py`

## Histórico

| Data | O que aconteceu |
|---|---|
| 27–28/10/2026 | Primeira sessão: estrutura do projeto, escolha do nicho e do produto, demo, pesquisa de mercado, prospecção de 68 escritórios, mensagens de abordagem, sugestão de nome, agente completo no código (painel, avisos, documentos, deploy, conversas de teste), checklist do piloto e rascunho de contrato |
| 07/12/2026 | Retomada do projeto: reconstrução completa da frente comercial e de prospecção na RMS/BA (3 nichos: Odonto/Estética, Energia Solar e Advocacia), 3 demos publicadas na Vercel, 17 e-mails frios personalizados e evolução técnica do agente para multi-nicho + transcrição de áudio (Whisper/Groq) + webhook de Voz IA (`/webhook/voz`) + SQLite WAL + build/smoke test Docker validado (44 testes passando) |
| 08/12/2026 | Refinamento dos scripts de WhatsApp (PR #4), disparo concluído do **Lote 1 (9 empresas sem e-mail)** marcado como `contatado` no `prospects.csv`, liberação do **Lote 2 (13 duplo-toques pós-e-mail)** e expansão do **Lote 3 (+10 novas clínicas Odonto/Estética + 2 números verificados nos sites oficiais = 12 alvos prontos)**, elevando o CRM para 41 empresas na RMS/BA |
| 10–11/12/2026 | **3 pedidos de demo recebidos:** **Camaçari Sol & Energia** (08/12), **PHD Energia Solar** (10/12) e **Aline Andrade Estética** (10/12, via Deise em 25 min); pesquisa de copywriting B2B 2026; reescrita do **Lote 3** no formato curto **"Fura-Recepção"** (~50 palavras, nomes reais dos sócios/doutores, sem gatilho de defesa da recepção) + **Mensagem 2 Anti-Vácuo**; decisão de manter teste equilibrado entre Odonto/Estética e Energia Solar até o 1º piloto pago (sem contrato jurídico formal no piloto); preparação da abordagem quente para a **VT Odontologia** |
