import os
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny # Use IsAuthenticated for production
from google import genai
from .tools import get_kpis, get_campaign_performance, get_recent_transactions

class ChatAgentView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        user_message = request.data.get("message")
        if not user_message:
            return Response({"error": "Message is required"}, status=400)
            
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            # Fallback mock response for development if no API key is provided
            return self._mock_response(user_message)
            
        try:
            client = genai.Client(api_key=api_key)
            
            # Formulate the system prompt with context from the DB
            kpis = get_kpis()
            recent_tx = get_recent_transactions()
            
            system_prompt = f"""Você é um analista sênior de Marketing Intelligence. 
Você ajuda gestores a entender seus dados de marketing, vendas e finanças.
Aqui estão os dados atuais do sistema para te dar contexto:
KPIs:
- Investimento em Marketing: R$ {kpis['total_marketing_spend']}
- Conversões Totais: {kpis['total_conversions']}
- ROAS Geral: {kpis['roas']}
- Reuniões Agendadas: {kpis['total_meetings']} (Concluídas: {kpis['completed_meetings']})
- Lucro Líquido: R$ {kpis['net_profit']}

Transações Recentes: {recent_tx}

Seja conciso, focado em negócios e sugira ações práticas. Responda em Português.
"""
            
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=[
                    system_prompt,
                    user_message
                ]
            )
            
            return Response({"response": response.text})
            
        except Exception as e:
            return Response({"error": str(e)}, status=500)
            
    def _mock_response(self, user_message):
        """Returns a mock response when no API key is set."""
        kpis = get_kpis()
        mock_reply = f"""*(Modo Simulação - Chave da API do Gemini ausente)*\n\nEu analisei sua solicitação: "{user_message}".\n\nCom base nos dados atuais, nosso **ROAS é de {kpis['roas']:.2f}** e gastamos **R$ {kpis['total_marketing_spend']:.2f}** em marketing. Tivemos {kpis['completed_meetings']} reuniões concluídas que geraram vendas.\n\nPara melhorar o lucro líquido (atualmente R$ {kpis['net_profit']:.2f}), recomendo focar nas campanhas com menor CPA e aumentar a taxa de comparecimento nas reuniões."""
        return Response({"response": mock_reply})
