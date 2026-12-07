# Status do projeto

> **Leia isto primeiro ao retomar o trabalho.** Atualizado em 07/12/2026, na
> retomada da frente comercial e de prospecção na RMS/BA. Atualize a cada sessão
> (decisões novas, o que mudou, próximos passos).

## Onde estamos, em uma frase

O código do agente de WhatsApp está pronto (33 testes passando) e a **frente
comercial e de prospecção foi refeita do zero** com foco na **Região
Metropolitana de Salvador (RMS/BA)**, testando **3 nichos de alto ticket** em
um Sprint de 14 dias via WhatsApp 1 a 1. Ainda não foi testado com a API do
Claude nem com clientes reais.

## Decisões tomadas

| Decisão | Escolha | Onde está |
|---|---|---|
| Nichos do Sprint comercial (RMS/BA) | **3 frentes em paralelo** (priorizando quem já paga equipe mensal de atendimento): **1º Clínicas odonto/estética**, **2º Integradoras de energia solar**, **3º Escritórios de advocacia** | [`03-comercial/oferta-e-escada.md`](03-comercial/oferta-e-escada.md) |
| Região e canal de ataque | **Salvador, Lauro de Freitas, Camaçari e Candeias (RMS/BA)** via **WhatsApp 1 a 1 personalizado** | [`07-prospeccao/playbook-prospeccao-rms.md`](07-prospeccao/playbook-prospeccao-rms.md) |
| Oferta de entrada + Voz | **Piloto pago de 30 dias (R$ 1.000–1.500)** de atendimento no WhatsApp (texto, fotos/PDFs e áudio) + **upgrade para atendimento telefônico por voz com IA** | [`03-comercial/oferta-e-escada.md`](03-comercial/oferta-e-escada.md) |
| Marca | Pausada por enquanto (abordagem em primeira pessoa até validar os primeiros pilotos) | [`00-estrategia/marca.md`](00-estrategia/marca.md) |
| Modelo do agente | **Claude Haiku 5.5, esforço `high`** (~US$ 0,01 por triagem, estimativa). Comparar com o Opus 5.5 nas conversas de teste | [`agente/README.md`](agente/README.md) |
| Linguagem do agente | Python + FastAPI + SDK `anthropic` | [`agente/`](agente/) |
| Assinatura do Claude para os sócios | **Plano Team, 2 assentos Standard**. Nunca compartilhar uma conta (proibido pelos termos) | [`00-estrategia/ferramentas-e-workflow.md`](00-estrategia/ferramentas-e-workflow.md) |
| Chave da API | Criada em `platform.claude.com/settings/keys`, **sempre com workspace**. Pessoal para testes; de **conta de serviço** em produção | seção "Chave da API" abaixo |

## O que existe

| Área | Situação | Arquivos |
|---|---|---|
| Estratégia e catálogo base | Pronto (material anterior preservado em `_arquivo/` onde foi substituído) | `00-estrategia/`, `01-catalogo/` |
| Kit comercial RMS/BA (oferta WhatsApp + Voz, diagnóstico, proposta 1 pág., objeções) | **Novo e pronto** para os 3 nichos | `03-comercial/` |
| Playbook + 30 prospects reais na RMS/BA + scripts WhatsApp 1 a 1 + CRM | **Novo e pronto** (Onda 1 Top 12 + Onda 2 com 18 alvos; nenhuma mensagem enviada ainda) | `07-prospeccao/` |
| Material anterior de prospecção nacional (68 escritórios previdenciários) | Arquivado (disponível para consulta) | `03-comercial/_arquivo/`, `07-prospeccao/_arquivo/` |
| Guia de triagem previdenciária | Pronto, **falta revisão de um advogado previdenciário** | `02-verticais/advocacia/previdenciario/triagem-por-beneficio.md` |
| Demos clicáveis (Advocacia, Odonto/Estética e Energia Solar) | **Todas as 3 prontas** (com simulação completa + painel em tempo real) | `demo/triagem-previdenciaria.html`, `demo/triagem-odontologia.html`, `demo/triagem-energia-solar.html` |
| Agente (WhatsApp + Claude + painel + avisos por e-mail + documentos) | Pronto no código, 33 testes passando **sem chamar a API** | `agente/` |
| Conversas de teste (20 cenários) | Prontas, **nunca rodadas** | `agente/avaliacao/` |
| Deploy (Docker) | Escrito, **build não testado** | `agente/Dockerfile`, `agente/DEPLOY.md` |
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
2. [ ] Abrir nova conversa com o **Gmail conectado** e disparar/criar os rascunhos de [`07-prospeccao/onda-emails-rms.md`](07-prospeccao/onda-emails-rms.md) (Bloco 1: 9 de Energia Solar hoje; Bloco 2+3: 8 amanhã)
3. [ ] Configurar `/schedule` na nova conversa para monitorar respostas dos e-mails 2x por dia útil e preparar respostas com o link da demo do nicho
4. [ ] Enviar as mensagens da **Onda 1 no WhatsApp** ([`07-prospeccao/mensagens-whatsapp.md`](07-prospeccao/mensagens-whatsapp.md)) 24–48h após os e-mails (e para as clínicas que só têm WhatsApp), anotando tempo de resposta no [`07-prospeccao/prospects.csv`](07-prospeccao/prospects.csv)
5. [ ] Rodar reuniões de diagnóstico ([`03-comercial/roteiro-diagnostico.md`](03-comercial/roteiro-diagnostico.md)) e enviar proposta de Piloto 30 dias ([`03-comercial/modelo-proposta.md`](03-comercial/modelo-proposta.md))
6. [ ] Avançar para a **Onda 2** e ao final do Dia 14 dobrar a aposta no nicho vencedor

### Agente e Voz (técnico)
1. [ ] Criar a chave da API e colocar créditos no Console
2. [ ] Ligar transcrição de áudio em `transcrever_audio()` (`agente/app/atendimento.py`) para cobrir áudio no WhatsApp já no piloto
3. [ ] Rodar `python simulador.py` e `python -m avaliacao.rodar` dentro de `agente/`
4. [ ] Escolher a hospedagem e seguir o `agente/DEPLOY.md` (testar o build do Docker)
5. [ ] Definir a stack de **atendimento telefônico por voz com IA** (ex.: Retell/Vapi/ElevenLabs + número BR) para ofertar como upgrade após o piloto de WhatsApp

### Se um escritório fechar
Prometa o início do piloto para **2 a 3 semanas**. Siga o
`04-entrega/checklist-piloto-prev01.md` e peça os dados da Meta no mesmo
dia.

## Informações importantes para lembrar

### Regras do agente (inegociáveis)
Nunca diz se a pessoa tem direito, nunca promete resultado nem valor, nunca
pede senha do gov.br, passa para uma pessoa quando precisa. Quem analisa é
sempre o advogado. Mais detalhes no `CLAUDE.md`.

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
- **Áudio:** pede para a pessoa escrever.
- **Lembrete automático de documentos.**
- **Cópia dos documentos para o Drive:** hoje eles abrem pelo painel.
- **Roteiro detalhado de trabalhista e consumidor:** existe só na demo. No
  agente real, essas áreas passam para uma pessoa.

### Rodar o agente no computador (resumo)
Instalar Python e VS Code, baixar o ZIP da branch, criar o `agente/.env`
com a chave e, no terminal do VS Code:
- **Mac:** `cd agente`, `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -r requirements.txt`, `python simulador.py`
- **Windows:** `cd agente`, `py -m venv .venv`, `.venv\Scripts\Activate.ps1`, `pip install -r requirements.txt`, `python simulador.py`

## Histórico

| Data | O que aconteceu |
|---|---|
| 27–28/10/2026 | Primeira sessão: estrutura do projeto, escolha do nicho e do produto, demo, pesquisa de mercado, prospecção de 68 escritórios, mensagens de abordagem, sugestão de nome, agente completo no código (painel, avisos, documentos, deploy, conversas de teste), checklist do piloto e rascunho de contrato |
| 07/12/2026 | Retomada do projeto: reconstrução completa da frente comercial e de prospecção na RMS/BA (3 nichos: Odonto/Estética, Energia Solar e Advocacia), inclusão da escada WhatsApp + Voz/Telefone com Piloto Pago de 30 dias, 30 novos alvos locais com scripts 1 a 1 e arquivamento da versão anterior |
