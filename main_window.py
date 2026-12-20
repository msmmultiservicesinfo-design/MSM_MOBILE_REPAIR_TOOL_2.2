from PySide6.QtCore import Qt
from PySide6.QtWidgets import *
from core import database as db
from core.reports import export_orders_pdf
from core.licensing import activate, status as license_status, make_demo_key
from core.updater import check_manifest

STYLE="""
QWidget{background:#0c1726;color:#e8eff8;font-family:Segoe UI;font-size:10pt}
QFrame#side{background:#101f33;border-right:1px solid #29415e}
QLabel#brand{font-size:23pt;font-weight:800;color:white}
QLabel#title{font-size:21pt;font-weight:700;color:white}
QLabel#muted{color:#91a7bf}
QPushButton{background:#1b3b5e;border:1px solid #315477;border-radius:7px;padding:8px 12px}
QPushButton:hover{background:#285681}
QPushButton#primary{background:#0879d4;border:0;font-weight:700}
QLineEdit,QTextEdit,QComboBox,QTableWidget{background:#13263d;border:1px solid #2b4868;border-radius:6px;padding:6px;color:#eef5ff}
QHeaderView::section{background:#1b3551;padding:7px;border:0;font-weight:600}
QListWidget{background:transparent;border:0}
QListWidget::item{padding:11px;border-radius:6px}
QListWidget::item:selected{background:#1b4c78}
"""
class MainWindow(QMainWindow):
 def __init__(self):
  super().__init__(); self.setWindowTitle("MSM MOBILE REPAIR TOOL 2.2 | MSM, LDA"); self.resize(1320,820); self.setMinimumSize(1050,680); self.setStyleSheet(STYLE)
  root=QWidget(); lay=QHBoxLayout(root); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)
  side=QFrame(); side.setObjectName("side"); side.setFixedWidth(235); sv=QVBoxLayout(side); sv.setContentsMargins(16,22,16,18)
  b=QLabel("MSM"); b.setObjectName("brand"); sv.addWidget(b); sub=QLabel("MOBILE REPAIR TOOL 2.2"); sub.setStyleSheet("color:#75baff;font-weight:700"); sv.addWidget(sub)
  self.nav=QListWidget()
  self.names=["Painel","Clientes","Ordens de Serviço","Catálogo de Modelos","Firmware","Relatórios PDF","Módulos por Fabricante","Licenciamento MSM","Actualizações","Sobre"]
  for n in self.names:self.nav.addItem(n)
  sv.addSpacing(22);sv.addWidget(self.nav);sv.addStretch(); foot=QLabel("MSM, Lda\nMoçambique");foot.setObjectName("muted");sv.addWidget(foot)
  self.stack=QStackedWidget()
  for fn in [self.dashboard,self.customer_page,self.orders_page,self.catalog_page,self.firmware_page,self.reports_page,self.manufacturer_page,self.license_page,self.update_page,self.about_page]:
   self.stack.addWidget(fn())
  self.nav.currentRowChanged.connect(self.stack.setCurrentIndex);self.nav.setCurrentRow(0)
  lay.addWidget(side);lay.addWidget(self.stack,1);self.setCentralWidget(root)
 def shell(self,h,s):
  p=QWidget();v=QVBoxLayout(p);v.setContentsMargins(27,23,27,24);v.setSpacing(13)
  t=QLabel(h);t.setObjectName("title");v.addWidget(t);d=QLabel(s);d.setObjectName("muted");d.setWordWrap(True);v.addWidget(d);return p,v
 def table(self,headers):
  t=QTableWidget(0,len(headers));t.setHorizontalHeaderLabels(headers);t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch);t.setEditTriggers(QAbstractItemView.NoEditTriggers);return t
 def dashboard(self):
  p,v=self.shell("Centro de Operações","Gestão comercial e técnica da assistência móvel MSM.")
  self.statlabels=[]
  row=QHBoxLayout()
  for label in ["Clientes","Ordens","Em aberto","Firmware","Modelos"]:
   box=QFrame();box.setStyleSheet("QFrame{background:#142a43;border:1px solid #2c4a6b;border-radius:9px;padding:10px}")
   q=QVBoxLayout(box);a=QLabel("0");a.setStyleSheet("font-size:23pt;font-weight:700;color:#75baff");z=QLabel(label);z.setObjectName("muted");q.addWidget(a);q.addWidget(z);row.addWidget(box);self.statlabels.append(a)
  v.addLayout(row);v.addWidget(QLabel("Resumo de actividade"));self.dash_table=self.table(["Ordem","Cliente","Equipamento","Estado","Data"]);v.addWidget(self.dash_table)
  note=QLabel("Plataforma de diagnóstico e gestão. Operações de firmware devem usar pacotes oficiais, correspondência exacta de variante e autorização do proprietário.");note.setWordWrap(True);note.setStyleSheet("background:#332b19;color:#ffe0a3;padding:12px;border-radius:7px");v.addWidget(note);v.addStretch()
  self.refresh_dashboard();return p
 def refresh_dashboard(self):
  if not hasattr(self,"statlabels"):return
  s=db.stats()
  for a,k in zip(self.statlabels,["customers","orders","open","firmware","models"]):a.setText(str(s[k]))
  rows=db.orders()[:12];self.dash_table.setRowCount(len(rows))
  for i,o in enumerate(rows):
   vals=[o["order_no"],o["customer"],f'{o["brand"] or ""} {o["model"] or ""}',o["status"],o["received_at"]]
   for j,x in enumerate(vals):self.dash_table.setItem(i,j,QTableWidgetItem(str(x)))
 def customer_page(self):
  p,v=self.shell("Gestão de Clientes","Registe clientes e mantenha contactos associados às ordens.")
  form=QFormLayout();self.cname=QLineEdit();self.cphone=QLineEdit();self.cemail=QLineEdit();self.caddress=QLineEdit();self.cnotes=QLineEdit()
  for lab,w in [("Nome *",self.cname),("Telefone",self.cphone),("Email",self.cemail),("Endereço",self.caddress),("Notas",self.cnotes)]:form.addRow(lab,w)
  btn=QPushButton("Guardar cliente");btn.setObjectName("primary");btn.clicked.connect(self.save_customer);v.addLayout(form);v.addWidget(btn,alignment=Qt.AlignLeft)
  self.ctable=self.table(["ID","Nome","Telefone","Email","Endereço"]);v.addWidget(self.ctable);self.refresh_customers();return p
 def save_customer(self):
  if not self.cname.text().strip():QMessageBox.warning(self,"Validação","Introduza o nome do cliente.");return
  db.add_customer(self.cname.text().strip(),self.cphone.text(),self.cemail.text(),self.caddress.text(),self.cnotes.text())
  self.cname.clear();self.refresh_customers();self.refresh_dashboard()
 def refresh_customers(self):
  if not hasattr(self,"ctable"):return
  rows=db.customers();self.ctable.setRowCount(len(rows))
  for i,r in enumerate(rows):
   for j,k in enumerate(["id","name","phone","email","address"]):self.ctable.setItem(i,j,QTableWidgetItem(str(r[k] or "")))
 def orders_page(self):
  p,v=self.shell("Ordens de Serviço","Acompanhe recepção, diagnóstico, orçamento, técnico responsável e estado.")
  f=QFormLayout();self.ocustomer=QComboBox();self.obrand=QComboBox();self.obrand.setEditable(True);self.obrand.addItems(["Samsung","TECNO","Infinix","itel","Xiaomi","Redmi","POCO","Huawei","OPPO","Vivo","Motorola","Apple","Outro"])
  self.omodel=QLineEdit();self.oserial=QLineEdit();self.oissue=QLineEdit();self.odiag=QLineEdit();self.oservice=QLineEdit();self.oestimate=QLineEdit();self.otech=QLineEdit()
  for lab,w in [("Cliente",self.ocustomer),("Marca",self.obrand),("Modelo / código",self.omodel),("Serial / IMEI (opcional)",self.oserial),("Problema reportado *",self.oissue),("Diagnóstico",self.odiag),("Serviço proposto",self.oservice),("Orçamento (MT)",self.oestimate),("Técnico",self.otech)]:f.addRow(lab,w)
  v.addLayout(f);b=QPushButton("Criar ordem de serviço");b.setObjectName("primary");b.clicked.connect(self.save_order);v.addWidget(b,alignment=Qt.AlignLeft)
  row=QHBoxLayout();self.statuspick=QComboBox();self.statuspick.addItems(["Recebido","Em diagnóstico","A aguardar aprovação","A aguardar peça","Em reparação","Concluído","Entregue","Cancelado"]);self.orderpick=QComboBox();up=QPushButton("Actualizar estado");up.clicked.connect(self.change_status);row.addWidget(self.orderpick);row.addWidget(self.statuspick);row.addWidget(up);v.addLayout(row)
  self.otable=self.table(["ID","Nº Ordem","Cliente","Marca","Modelo","Problema","Estado","Estimativa"]);v.addWidget(self.otable);self.refresh_orders();return p
 def save_order(self):
  if not self.oissue.text().strip():QMessageBox.warning(self,"Validação","Descreva o problema reportado.");return
  cid=self.ocustomer.currentData()
  try: no=db.add_order(cid,self.obrand.currentText(),self.omodel.text(),self.oserial.text(),self.oissue.text(),self.odiag.text(),self.oservice.text(),self.oestimate.text() or 0,self.otech.text())
  except Exception as e:QMessageBox.critical(self,"Erro",str(e));return
  QMessageBox.information(self,"Ordem criada",f"Ordem {no} criada.");self.refresh_orders();self.refresh_dashboard()
 def refresh_orders(self):
  if not hasattr(self,"otable"):return
  cs=db.customers();self.ocustomer.clear();self.ocustomer.addItem("Sem cliente associado",None)
  for c in cs:self.ocustomer.addItem(c["name"],c["id"])
  rows=db.orders();self.otable.setRowCount(len(rows));self.orderpick.clear()
  for i,o in enumerate(rows):
   self.orderpick.addItem(f'{o["order_no"]} — {o["status"]}',o["id"])
   vals=[o["id"],o["order_no"],o["customer"],o["brand"],o["model"],o["issue"],o["status"],f'{o["estimate"]:.2f} MT']
   for j,x in enumerate(vals):self.otable.setItem(i,j,QTableWidgetItem(str(x or "")))
 def change_status(self):
  if self.orderpick.currentData() is None:return
  db.update_order_status(self.orderpick.currentData(),self.statuspick.currentText());self.refresh_orders();self.refresh_dashboard()
 def catalog_page(self):
  p,v=self.shell("Catálogo de Modelos","Base expansível por marca, modelo, código, chipset e região. Importe ficheiros CSV para acrescentar milhares de registos verificados.")
  row=QHBoxLayout();self.catalogq=QLineEdit();self.catalogq.setPlaceholderText("Pesquisar marca, modelo ou código");b=QPushButton("Pesquisar");b.clicked.connect(self.refresh_catalog);imp=QPushButton("Importar CSV");imp.clicked.connect(self.import_catalog)
  row.addWidget(self.catalogq);row.addWidget(b);row.addWidget(imp);v.addLayout(row)
  self.catalogtable=self.table(["Marca","Modelo","Código","Chipset","Região","Notas"]);v.addWidget(self.catalogtable)
  help=QLabel("Formato CSV: brand,model,model_code,chipset,region,notes. O catálogo inicial pode estar vazio; os dados devem ser obtidos de fontes fiáveis e confirmados por variante.");help.setWordWrap(True);help.setObjectName("muted");v.addWidget(help);self.refresh_catalog();return p
 def refresh_catalog(self):
  rows=db.catalog_search(self.catalogq.text());self.catalogtable.setRowCount(len(rows))
  for i,r in enumerate(rows):
   for j,k in enumerate(["brand","model","model_code","chipset","region","notes"]):self.catalogtable.setItem(i,j,QTableWidgetItem(str(r[k] or "")))
 def import_catalog(self):
  path,_=QFileDialog.getOpenFileName(self,"Importar catálogo CSV","","CSV (*.csv)")
  if not path:return
  try:n=db.import_catalog_csv(path);QMessageBox.information(self,"Importação",f"Importação concluída. Registos processados: {n}.");self.refresh_catalog();self.refresh_dashboard()
  except Exception as e:QMessageBox.critical(self,"Erro CSV",str(e))
 def firmware_page(self):
  p,v=self.shell("Gestão de Firmware","Organize referências de firmware por fabricante, modelo e região. Registe apenas fontes oficiais ou autorizadas.")
  f=QFormLayout();self.fbrand=QLineEdit();self.fmodel=QLineEdit();self.fregion=QLineEdit();self.fbuild=QLineEdit();self.fandroid=QLineEdit();self.fpatch=QLineEdit();self.furl=QLineEdit();self.fhash=QLineEdit();self.fnotes=QLineEdit();self.fverified=QCheckBox("Fonte e correspondência verificadas")
  for lab,w in [("Marca",self.fbrand),("Modelo/código exacto",self.fmodel),("Região / CSC",self.fregion),("Build / versão",self.fbuild),("Android",self.fandroid),("Patch de segurança",self.fpatch),("URL oficial",self.furl),("SHA-256",self.fhash),("Notas",self.fnotes),("",self.fverified)]:f.addRow(lab,w)
  v.addLayout(f);b=QPushButton("Guardar referência de firmware");b.setObjectName("primary");b.clicked.connect(self.save_firmware);v.addWidget(b,alignment=Qt.AlignLeft)
  self.ftable=self.table(["Marca","Modelo","Região","Build","Android","Patch","Verificado","Fonte"]);v.addWidget(self.ftable);self.refresh_firmware();return p
 def save_firmware(self):
  if not self.fbrand.text().strip() or not self.fmodel.text().strip():QMessageBox.warning(self,"Validação","Marca e modelo são obrigatórios.");return
  db.add_firmware(self.fbrand.text(),self.fmodel.text(),self.fregion.text(),self.fbuild.text(),self.fandroid.text(),self.fpatch.text(),self.furl.text(),self.fhash.text(),self.fnotes.text(),self.fverified.isChecked())
  self.refresh_firmware();self.refresh_dashboard()
 def refresh_firmware(self):
  if not hasattr(self,"ftable"):return
  rows=db.firmwares();self.ftable.setRowCount(len(rows))
  for i,r in enumerate(rows):
   vals=[r["brand"],r["model"],r["region"],r["build"],r["android_version"],r["security_patch"],"Sim" if r["verified"] else "Pendente",r["source_url"]]
   for j,x in enumerate(vals):self.ftable.setItem(i,j,QTableWidgetItem(str(x or "")))
 def reports_page(self):
  p,v=self.shell("Relatórios PDF","Gere um relatório imprimível com o estado actual das ordens de serviço.")
  b=QPushButton("Exportar relatório de ordens (PDF)");b.setObjectName("primary");b.clicked.connect(self.make_pdf);v.addWidget(b,alignment=Qt.AlignLeft);v.addStretch();return p
 def make_pdf(self):
  path,_=QFileDialog.getSaveFileName(self,"Guardar relatório","MSM_Relatorio_Ordens.pdf","PDF (*.pdf)")
  if not path:return
  try:export_orders_pdf(path);QMessageBox.information(self,"PDF",f"Relatório criado:\n{path}")
  except Exception as e:QMessageBox.critical(self,"Erro PDF",str(e))
 def manufacturer_page(self):
  p,v=self.shell("Módulos especializados por fabricante","Cada módulo concentra identificação, verificações e documentação. As operações destrutivas ou de autenticação exigem ferramentas e autorização do fabricante.")
  modules=[
   ("Samsung","Identificação de modelo/CSC, leitura ADB/Fastboot quando suportada, checklist de diagnóstico e referência ao suporte oficial."),
   ("Xiaomi / Redmi / POCO","Identificação de variante, região, build e estado de ligação; validação de compatibilidade antes de qualquer assistência autorizada."),
   ("TECNO / Infinix / itel","Identificação de família, código de modelo, plataforma e consulta de suporte oficial/transsion."),
   ("Qualcomm","Inventário informativo de plataforma e documentação de drivers/diagnóstico; sem EDL não autorizado."),
   ("MediaTek","Identificação informativa de plataforma e preparação de checklist; sem bypass de autenticação ou flash não autorizado."),
   ("Unisoc","Identificação informativa e documentação técnica pública.")
  ]
  for name,desc in modules:
   box=QFrame();box.setStyleSheet("QFrame{background:#142a43;border:1px solid #2c4a6b;border-radius:8px;padding:8px}");h=QVBoxLayout(box);a=QLabel(name);a.setStyleSheet("font-size:12pt;font-weight:700;color:#79bdff");d=QLabel(desc);d.setWordWrap(True);h.addWidget(a);h.addWidget(d);v.addWidget(box)
  v.addStretch();return p
 def license_page(self):
  p,v=self.shell("Licenciamento MSM","Licença demonstrativa local. O licenciamento comercial requer backend MSM, chaves assinadas e portal de clientes.")
  self.liclabel=QLabel("Estado: "+license_status());self.liclabel.setWordWrap(True);v.addWidget(self.liclabel)
  f=QFormLayout();self.lcustomer=QLineEdit();self.lkey=QLineEdit();f.addRow("Cliente / empresa",self.lcustomer);f.addRow("Chave de licença",self.lkey);v.addLayout(f)
  b=QPushButton("Activar licença");b.setObjectName("primary");b.clicked.connect(self.activate_license);v.addWidget(b,alignment=Qt.AlignLeft)
  demo=QPushButton("Gerar chave de demonstração");demo.clicked.connect(self.demo_key);v.addWidget(demo,alignment=Qt.AlignLeft)
  n=QLabel("AVISO: esta chave demonstrativa não é um sistema de segurança comercial. Antes da venda, substituir por validação online com assinatura assimétrica, controlo de dispositivos, expiração e gestão de subscrições.");n.setWordWrap(True);n.setStyleSheet("color:#ffd58a;background:#332b19;padding:10px;border-radius:6px");v.addWidget(n);v.addStretch();return p
 def demo_key(self):
  if not self.lcustomer.text().strip():QMessageBox.warning(self,"Licença","Introduza o nome do cliente.");return
  k,_=make_demo_key(self.lcustomer.text().strip());self.lkey.setText(k)
 def activate_license(self):
  ok,msg=activate(self.lkey.text(),self.lcustomer.text().strip())
  QMessageBox.information(self,"Licenciamento",msg);self.liclabel.setText("Estado: "+license_status())
 def update_page(self):
  p,v=self.shell("Actualizações","Verificação por manifesto HTTPS. A publicação comercial precisa de um servidor MSM e pacotes assinados.")
  self.updateurl=QLineEdit();self.updateurl.setPlaceholderText("https://updates.seudominio.mz/msm/stable.json");v.addWidget(self.updateurl)
  b=QPushButton("Verificar actualizações");b.setObjectName("primary");b.clicked.connect(self.check_updates);v.addWidget(b,alignment=Qt.AlignLeft)
  self.updateresult=QTextEdit();self.updateresult.setReadOnly(True);v.addWidget(self.updateresult);v.addStretch();return p
 def check_updates(self):
  try:
   d=check_manifest(self.updateurl.text().strip());self.updateresult.setPlainText(f'Versão disponível: {d["version"]}\nPacote: {d["download_url"]}\nSHA-256: {d["sha256"]}\nNotas: {d.get("release_notes","")}\n\nDownload e instalação automática ainda não estão activos nesta edição.')
  except Exception as e:self.updateresult.setPlainText("Não foi possível verificar: "+str(e))
 def about_page(self):
  p,v=self.shell("MSM MOBILE REPAIR TOOL 2.2","Software de gestão e diagnóstico de assistência técnica móvel — versão 2.2.0.")
  v.addWidget(QLabel("Desenvolvido pela MSM, Lda\nMoçambique\n\nObjectivo: centralizar clientes, ordens de serviço, inventário de modelos, referências de firmware e relatórios técnicos.\n\nEsta versão é uma base funcional de desenvolvimento. Para lançamento comercial são necessários testes em Windows, catálogo licenciado/verificado, backend de licenciamento, servidor de actualizações, assinatura de instalador e política de privacidade/termos de utilização."))
  v.addStretch();return p
