import json
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from groq import Groq
from .tools import get_kpis, get_campaign_performance, get_recent_transactions


@login_required
@require_POST
def chat_agent_view(request):
    """Endpoint do Agente de IA usando Groq + LLaMA 3.3 70B."""
    try:
        body = json.loads(request.body)
        user_message = body.get("message", "").strip()
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({"error": "Mensagem inválida."}, status=400)

    if not user_message:
        return JsonResponse({"error": "Mensagem não pode ser vazia."}, status=400)

    api_key = getattr(settings, "GROQ_API_KEY", None)
    model   = getattr(settings, "GROQ_MODEL", "llama-3.3-70b-versatile")

    if not api_key:
        return _mock_response(user_message)

    try:
        client = Groq(api_key=api_key)

        kpis      = get_kpis()
        campanhas = get_campaign_performance()
        transacoes = get_recent_transactions()

        system_prompt = f"""Você é o Axel AI, analista sênior de Marketing Intelligence da Axel Marketing Group.
Ajuda gestores a interpretar dados de marketing, vendas e finanças e a tomar decisões estratégicas.

=== DADOS ATUAIS DO SISTEMA ===

📊 KPIs Gerais:
- Investimento total em Marketing: R$ {kpis['total_marketing_spend']:,.2f}
- Conversões totais: {kpis['total_conversions']}
- ROAS geral: {kpis['roas']:.2f}x
- Total de reuniões: {kpis['total_meetings']} (Concluídas/Vendidas: {kpis['completed_meetings']})
- Lucro Líquido: R$ {kpis['net_profit']:,.2f}

📣 Performance por Campanha:
{_fmt_campanhas(campanhas)}

💰 Últimas Transações:
{_fmt_transacoes(transacoes)}

=== INSTRUÇÕES ===
- Responda SEMPRE em Português do Brasil
- Seja direto, objetivo e focado em negócios
- Sugira ações práticas com base nos números acima
- Use **negrito** para destacar números importantes
"""

        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_message},
            ],
            temperature=0.7,
            max_tokens=1024,
        )

        resposta = completion.choices[0].message.content
        return JsonResponse({"response": resposta})

    except Exception as e:
        return JsonResponse({"error": f"Erro Groq: {str(e)}"}, status=500)


# ── helpers ─────────────────────────────────────────────

def _fmt_campanhas(campanhas):
    if not campanhas:
        return "  Nenhuma campanha encontrada."
    return "\n".join(
        f"  • {c['campaign_name']}: R$ {c['total_spend']:,.2f} investido | "
        f"{c['total_conversions']} conversões | ROAS {c['roas']:.2f}x"
        for c in campanhas
    )

def _fmt_transacoes(transacoes):
    if not transacoes:
        return "  Nenhuma transação recente."
    return "\n".join(
        f"  • {t['date']} | {'Receita' if t['type'] == 'income' else 'Despesa'} "
        f"R$ {t['amount']:,.2f} — {t['description']}"
        for t in transacoes
    )

def _mock_response(user_message):
    kpis = get_kpis()
    msg = (
        f"*(Modo Simulação — GROQ_API_KEY não configurada)*\n\n"
        f"ROAS: **{kpis['roas']:.2f}x** | "
        f"Investimento: **R$ {kpis['total_marketing_spend']:,.2f}** | "
        f"Lucro: **R$ {kpis['net_profit']:,.2f}**"
    )
    return JsonResponse({"response": msg})
