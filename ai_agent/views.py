from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from groq import Groq
from .tools import get_kpis, get_campaign_performance, get_recent_transactions


class ChatAgentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_message = request.data.get("message", "").strip()
        if not user_message:
            return Response({"error": "A mensagem não pode estar vazia."}, status=400)

        try:
            client = Groq(api_key=settings.GROQ_API_KEY)

            # Coleta contexto do banco de dados
            kpis = get_kpis()
            campanhas = get_campaign_performance()
            transacoes = get_recent_transactions(limit=5)

            # Formata campanhas para o prompt
            camp_texto = "\n".join([
                f"  • {c['campaign_name']}: Gasto R${c['total_spend']:,.2f} | "
                f"ROAS {c['roas']}x | Conversões {c['total_conversions']}"
                for c in campanhas
            ])

            # Formata transações para o prompt
            tx_texto = "\n".join([
                f"  • [{t['date']}] {t['description']} — "
                f"{'R$ +' if t['type'] == 'income' else 'R$ -'}{t['amount']:,.2f} ({t['category']})"
                for t in transacoes
            ])

            system_prompt = f"""Você é Ana, analista sênior de Marketing Intelligence da Axel Marketing Group.
Você analisa dados de marketing, vendas e finanças e fornece insights práticos para o gestor.
Seja direta, objetiva e sempre sugira ações concretas. Responda SEMPRE em Português do Brasil.

━━━ DADOS ATUAIS DO SISTEMA ━━━

📊 KPIs Gerais:
  • Investimento Total em Marketing: R$ {kpis['total_marketing_spend']:,.2f}
  • Conversões Totais: {kpis['total_conversions']}
  • ROAS Geral: {kpis['roas']}x
  • Total de Reuniões: {kpis['total_meetings']} | Concluídas (Vendas): {kpis['completed_meetings']}
  • Lucro Líquido: R$ {kpis['net_profit']:,.2f}

📣 Performance por Campanha:
{camp_texto}

💰 Últimas Transações:
{tx_texto}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

            response = client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user",   "content": user_message},
                ],
                temperature=0.7,
                max_tokens=1024,
            )

            reply = response.choices[0].message.content
            return Response({"response": reply})

        except Exception as e:
            return Response({"error": f"Erro ao contatar o agente de IA: {str(e)}"}, status=500)
