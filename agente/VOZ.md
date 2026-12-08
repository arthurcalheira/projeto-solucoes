# Atendimento por Voz / Ligação com IA

O servidor do agente já possui o endpoint **`POST /webhook/voz`** pronto para receber o resumo e a transcrição de ligações telefônicas atendidas por uma plataforma de Voz com IA — unificando **WhatsApp + Telefone** no mesmo `/painel` e no mesmo histórico do cliente.

## Arquitetura recomendada (sem construir telefonia do zero)

```
Cliente liga (ou recebe retorno de lead de anúncio)
   │ número BR via SIP Trunk / Twilio / Telnyx
   ▼
Plataforma de Voz em tempo real (Retell AI, Vapi ou ElevenLabs Agents)
   │ conversa natural em português, baixa latência, sem menu numérico
   ▼ fim da ligação (webhook pós-chamada)
POST https://SEU-SERVIDOR/webhook/voz  (cabeçalho X-Voz-Token)
   ▼
app/voz.py ──► SQLite (canal = "voz" ou "whatsapp+voz")
           ──► Atualiza ficha + transcrição no /painel
           ──► Anota contexto para o agente do WhatsApp (omnichannel)
           ──► Dispara aviso por e-mail / webhook para a equipe
```

## O que o endpoint `POST /webhook/voz` aceita hoje

Autenticação obrigatória via cabeçalho:
- `X-Voz-Token: <mesmo valor de VOZ_WEBHOOK_TOKEN no .env>`

Formatos reconhecidos automaticamente em [`app/voz.py`](app/voz.py):
1. **Retell AI:** eventos `call_analyzed` e `call_ended` (extrai `from_number`/`to_number`, `transcript`, `call_analysis.call_summary` e `custom_analysis_data`).
2. **Vapi:** eventos `message.type == "end-of-call-report"` (extrai `customer.number`, `transcript`, `summary` e `analysis.structuredData`).
3. **ElevenLabs Agents:** eventos `type == "post_call_transcription"` (extrai número, `transcript_summary`, turnos e `data_collection_results`).
4. **Formato padrão próprio** (útil para n8n, Make ou testes locais):

```json
{
  "id_ligacao": "call-2026-001",
  "telefone": "+55 (71) 99999-0000",
  "direcao": "receptiva",
  "nome": "Roberto Almeida",
  "assunto": "implante",
  "prioridade": "alta",
  "duracao_segundos": 95,
  "resumo": "Paciente procurou avaliação para protocolo dentário na Pituba, turno da manhã.",
  "transcricao": "Agente: Olá...\nCliente: Quero agendar implante...",
  "acao": "concluido",
  "respostas": [
    {"pergunta": "Unidade", "resposta": "Pituba"},
    {"pergunta": "Turno", "resposta": "Manhã"}
  ]
}
```

## Boas práticas comerciais e regulatórias (Brasil)

- **Casos de uso recomendados:**
  1. **Receptivo / transbordo:** atender ligações quando a recepção estiver ocupada ou fora do expediente (após as 18h e fins de semana);
  2. **Confirmação de agenda:** ligar ou mandar WhatsApp 24h antes de consultas/visitas para reduzir faltas (*no-show*);
  3. **Retorno rápido de lead pago:** retornar em menos de 1 minuto quem acabou de preencher formulário ou clicar no anúncio.
- **Evitar:** discagem fria em massa (cold call por robô), sujeita às regras da Anatel (prefixo 0303) e alta taxa de rejeição.
- **Custo variável de referência (estimativa):** entre ~R$ 0,50 e R$ 1,50 por minuto (somando telefonia BR + voz + LLM). Sempre repassar via franquia de minutos no plano Premium.
