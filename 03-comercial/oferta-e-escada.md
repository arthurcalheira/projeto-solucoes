# Oferta comercial e escada de vendas (RMS/BA)

> **Princípio central:** vendemos melhor para empresas onde o dono **já paga alguém mensalmente** para responder WhatsApp e telefone — ou está perdendo leads pagos porque a equipe atual não dá conta. Não vendemos "IA": vendemos **resposta imediata 24h, triagem padronizada e agenda/orçamentos prontos para fechar**.

## Por que estes 3 nichos na RMS (Salvador, Lauro de Freitas e Camaçari)

Ranqueados por **propensão a fechar mais rápido** sob o critério de custo mensal de atendimento + ticket alto:

| Ranking | Nicho | Por que tem alta chance de fechar | Dor principal no dia a dia | Encaixe WhatsApp + Voz |
|---|---|---|---|---|
| **1º** | **Clínicas odontológicas (implantes/orto/estética) e estética médica** | Quase toda clínica estruturada paga 1 a 3 recepcionistas/CRC por mês e investe em anúncios no Instagram/Google | Balcão + telefone tocando + WhatsApp acumulando; lead chama à noite/fim de semana e esfria; faltas (no-show) | **Máximo:** WhatsApp 24h qualifica e agenda avaliação; **Voz/Telefone** atende ligações perdidas e confirma consultas |
| **2º** | **Integradoras de energia solar (com equipe)** | Pagam SDR/comercial mensalmente para coletar **foto/PDF da conta de luz**, qualificar imóvel e agendar visita técnica | Vendedor passa o dia em campo/visita; lead pede orçamento e espera horas; triagem de conta de luz é 100% repetitiva | **Muito alto:** WhatsApp coleta e lê a conta de luz em PDF/foto e entrega ficha pronta para engenharia/comercial; **Voz** retorna leads de anúncio em segundos |
| **3º** | **Escritórios de advocacia (previdenciário, saúde, trabalhista)** | Escritórios com equipe pagam atendentes/estagiários para fazer triagem e cobrar documentos no WhatsApp e telefone | Perguntas longas e repetitivas; cliente manda fotos/documentos fora do horário; prazo correndo sem filtro de urgência | **Pronto no código:** base técnica e demo já existem; **Voz** cobre central telefônica e retorno de leads |

> **Por que Energia Solar venceu Marcenaria/Reformas:** empresas solares estruturadas já têm processo padronizado (conta de luz → pré-dimensionamento → visita) e folha de pré-venda mensal. Em marcenaria, boa parte é operação artesanal onde o próprio dono faz tudo e resiste a pagar mensalidade.

---

## Escada de ofertas (entrada sem atrito → recorrência → voz)

| Degrau | Oferta | Preço de referência (estimativa) | O que entrega |
|---|---|---|---|
| **1. Entrada** | **Piloto pago de 30 dias** (WhatsApp IA) | **R\$ 1.000 – R\$ 1.500** (valor único pelos 30 dias) | Atendimento 24h no WhatsApp (texto, leitura de fotos/PDFs e áudio*), triagem com as regras da empresa, ficha organizada no painel e passagem imediata para humano |
| **2. Core** | **Assinatura mensal WhatsApp IA** | **R\$ 800 – R\$ 2.000/mês** (conforme volume) | Operação contínua, ajustes de roteiro, painel da equipe, alertas e monitoramento |
| **3. Upgrade / Premium** | **Atendimento telefônico por voz com IA** | **+ R\$ 800 – R\$ 1.800/mês** + franquia/consumo de minutos | Recepcionista telefônica com IA (atende ligações quando a linha está ocupada ou fora do horário, confirma consultas/visitas e retorna leads de anúncio em segundos) |

\* *Nota técnica importante:* no código atual em [`agente/app/atendimento.py`](../agente/app/atendimento.py), texto, fotos e PDFs já rodam. Antes de ativar um piloto que inclua **áudio no WhatsApp**, basta ligar um serviço de transcrição em `transcrever_audio()` (trabalho de poucas horas). Para **ligação telefônica em tempo real**, usamos plataforma de voz + telefonia com número BR (ex.: Retell/Vapi/ElevenLabs + Twilio/Telnyx/SIP), estimando custo variável de ~R\$ 0,50 a R\$ 1,50/minuto (nunca usar para ligação ativa fria por restrições da Anatel/0303).

---

## O argumento financeiro (a conta que fecha a venda)

Na reunião, nunca discuta tecnologia. Compare o valor do piloto/mensalidade com **duas contas que o dono já sente no bolso**:

1. **Conta da folha (custo fixo mensal):**
   - 1 atendente/recepcionista CLT custa ao empregador entre **R\$ 2.500 e R\$ 4.000/mês** (salário + encargos + benefícios, estimativa), cobrindo só ~44 h/semana (fica descoberto à noite, almoço e fim de semana).
   - O assistente não precisa demitir ninguém — ele **evita contratar mais uma pessoa** quando o volume cresce e **cobre as outras 124 horas da semana** por uma fração do custo.
2. **Conta do lead perdido (receita na mesa):**
   - **Odonto/Estética:** 1 único protocolo de implante ou harmonização perdido à noite custa **R\$ 3.000 – R\$ 15.000** (paga o ano inteiro do assistente).
   - **Energia Solar:** 1 único projeto residencial fechado (ticket típico R\$ 15.000 – R\$ 35.000, margem estimada R\$ 3.000 – R\$ 7.000) paga meses de operação.
   - **Advocacia:** 1 único cliente qualificado que fecha por ser atendido em 30 segundos em vez de 6 horas já paga vários meses.
