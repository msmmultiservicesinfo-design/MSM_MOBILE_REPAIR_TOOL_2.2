from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from datetime import datetime
from core.database import orders

def export_orders_pdf(path):
    styles=getSampleStyleSheet()
    doc=SimpleDocTemplate(path,pagesize=A4,rightMargin=14*mm,leftMargin=14*mm,topMargin=15*mm,bottomMargin=15*mm)
    data=[["Ordem","Cliente","Equipamento","Estado","Estimativa (MT)"]]
    for o in orders():
        data.append([o["order_no"],o["customer"],f'{o["brand"] or ""} {o["model"] or ""}',o["status"],f'{o["estimate"]:.2f}'])
    story=[Paragraph("MSM, Lda — Relatório de Ordens de Serviço",styles["Title"]),
           Paragraph("Gerado em "+datetime.now().strftime("%d/%m/%Y %H:%M"),styles["Normal"]),Spacer(1,8*mm)]
    t=Table(data,repeatRows=1,colWidths=[35*mm,42*mm,48*mm,30*mm,25*mm])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#16395c")),
      ("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.35,colors.HexColor("#9aa9b8")),
      ("FONTSIZE",(0,0),(-1,-1),7),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
      ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#eef3f8")]),("PADDING",(0,0),(-1,-1),5)]))
    story.append(t); doc.build(story)
