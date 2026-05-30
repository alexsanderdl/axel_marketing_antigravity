from fpdf import FPDF
import markdown2
import os

md_path = '/Users/alexsanderdl/.gemini/antigravity/brain/0b050fee-35f4-4e36-aa15-6f20748f291c/implementation_plan.md'
pdf_path = '/Users/alexsanderdl/Documents/marketing_intel_system/Implementation_Plan.pdf'

with open(md_path, 'r', encoding='utf-8') as f:
    md_content = f.read()

# Remove some complex markdown that fpdf might not handle well, like github alerts
md_content = md_content.replace('> [!IMPORTANT]', '**IMPORTANT:**')

html = markdown2.markdown(md_content)

class MyFPDF(FPDF):
    pass

pdf = MyFPDF()
pdf.add_page()
pdf.set_font("Helvetica", size=11)
pdf.write_html(html)

pdf.output(pdf_path)
print(f"Successfully created {pdf_path}")
