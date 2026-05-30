from fpdf import FPDF
import io
from datetime import datetime

class DashboardPDF(FPDF):
    def header(self):
        # Logo placeholder or Company Name
        self.set_font('Helvetica', 'B', 15)
        self.set_text_color(79, 70, 229) # Indigo
        self.cell(0, 10, 'Axel Marketing Group', ln=True, align='L')
        self.set_font('Helvetica', '', 10)
        self.set_text_color(100, 116, 139) # Slate
        self.cell(0, 10, f'Relatório de Performance - Gerado em {datetime.now().strftime("%d/%m/%Y %H:%M")}', ln=True, align='L')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, f'Página {self.page_no()}', align='C')

def generate_dashboard_pdf(data):
    pdf = DashboardPDF()
    pdf.add_page()
    
    # 1. Marketing Section
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 10, '1. Performance de Marketing (Facebook Ads)', ln=True)
    pdf.ln(2)
    
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(60, 10, f'Investimento Total:', border=0)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 10, f'R$ {data["marketing"]["spend"]:,.2f}'.replace(",", "X").replace(".", ",").replace("X", "."), ln=True)
    
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(60, 10, f'Conversões:', border=0)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 10, f'{data["marketing"]["conversions"]}', ln=True)
    
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(60, 10, f'ROAS Médio:', border=0)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(34, 197, 94) # Green
    pdf.cell(0, 10, f'{data["marketing"]["roas"]:.2f}x', ln=True)
    pdf.set_text_color(30, 41, 59)
    
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(60, 10, f'CAC (Custo Aquisição):', border=0)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 10, f'R$ {data["marketing"]["cac"]:,.2f}'.replace(",", "X").replace(".", ",").replace("X", "."), ln=True)
    
    pdf.ln(10)
    
    # 2. Sales Section
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, '2. Funil de Vendas', ln=True)
    pdf.ln(2)
    
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(60, 10, f'Reuniões Agendadas:', border=0)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 10, f'{data["sales"]["total"]}', ln=True)
    
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(60, 10, f'Vendas Concluídas:', border=0)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 10, f'{data["sales"]["completed"]}', ln=True)
    
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(60, 10, f'Taxa de Conversão:', border=0)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 10, f'{data["sales"]["conversion_rate"]:.1f}%', ln=True)
    
    pdf.ln(10)
    
    # 3. Finance Section
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, '3. Saúde Financeira', ln=True)
    pdf.ln(2)
    
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(60, 10, f'Receita Total (Income):', border=0)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(34, 197, 94) # Green
    pdf.cell(0, 10, f'R$ {data["finance"]["income"]:,.2f}'.replace(",", "X").replace(".", ",").replace("X", "."), ln=True)
    
    pdf.set_text_color(30, 41, 59)
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(60, 10, f'Despesas (Expenses):', border=0)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(239, 68, 68) # Red
    pdf.cell(0, 10, f'R$ {data["finance"]["expense"]:,.2f}'.replace(",", "X").replace(".", ",").replace("X", "."), ln=True)
    
    pdf.set_text_color(30, 41, 59)
    pdf.set_font('Helvetica', '', 12)
    pdf.cell(60, 10, f'Lucro Líquido:', border=0)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(79, 70, 229) # Indigo
    pdf.cell(0, 10, f'R$ {data["finance"]["net_profit"]:,.2f}'.replace(",", "X").replace(".", ",").replace("X", "."), ln=True)

    return pdf.output()
