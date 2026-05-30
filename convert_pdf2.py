from fpdf import FPDF
import markdown2

md_path = '/Users/alexsanderdl/Documents/marketing_intel_system/project_flow.md'
pdf_path = '/Users/alexsanderdl/Documents/marketing_intel_system/Project_Flow.pdf'

with open(md_path, 'r', encoding='utf-8') as f:
    md_content = f.read()

md_content = md_content.replace('```mermaid', '').replace('```', '')

html = markdown2.markdown(md_content)

class MyFPDF(FPDF):
    pass

pdf = MyFPDF()
pdf.add_page()
pdf.set_font("Helvetica", size=11)
pdf.write_html(html)

pdf.output(pdf_path)
print(f"Successfully created {pdf_path}")
