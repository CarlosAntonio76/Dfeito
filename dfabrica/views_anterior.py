from django.shortcuts import render
from django.http import HttpResponse
from django.shortcuts import redirect, get_object_or_404
from dfabrica.models import Fabrica
from django.contrib.messages import constants
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required



# Exibe listagem das fábricas
@login_required(login_url='/auth/logar')
def listfabrica(request):
	template_name = 'listfabrica.html'

	fb = Fabrica.objects.all()

	return render(request, template_name, {'fb': fb})
	


# Cadastra fábricas
def cadfabrica(request):
	template_name = 'cad_fabrica.html'

	if request.method == "GET":
		fabrica_list = Fabrica.objects.all()
		festado = Fabrica.STATE_CHOICES
		return render(request, template_name, {'fabrica_list': fabrica_list, 'lestado': festado})
	elif request.method == "POST":
		razaosocial = request.POST.get('razaosocial')
		nomefantasia = request.POST.get('nomefantasia')
		cnpj_fabrica = request.POST.get('cnpj_fabrica')
		endereco_fabrica = request.POST.get('endereco_fabrica')
		cidade_fabrica = request.POST.get('cidade_fabrica')
		estado = request.POST.get('estado')
		cep_fabrica = request.POST.get('cep_fabrica')

		fb = Fabrica.objects.filter(razaosocial=razaosocial)

		if fb.exists():
			messages.add_message(request, constants.WARNING, f"Fábrica, {razaosocial}, já existe")
			return redirect('/cadfab/cadfabrica')

		if (len(razaosocial.strip()) == 0):
			messages.add_message(request, constants.ERROR, 'Campo razão social não pode ficar vazio')
			return redirect('/cadfab/cadfabrica')

		if (len(nomefantasia.strip()) == 0):
			messages.add_message(request, constants.ERROR, 'Campo nome fantasia nao pode ficar vazio')
			return redirect('/cadfab/cadfabrica')

		try:
			fbr = Fabrica(
				razaosocial = razaosocial,
				nomefantasia = nomefantasia,
				cnpj_fabrica = cnpj_fabrica,
				endereco_fabrica = endereco_fabrica,
				cidade_fabrica = cidade_fabrica,
				estado = estado,
				cep_fabrica = cep_fabrica
				)

			fbr.save()
			messages.add_message(request, constants.SUCCESS, f"Fábrica, {razaosocial}, cadastrada com sucesso.")
			return redirect('/cadfab/cadfabrica')


		except Exception as e:
			messages.add_message(request, constants.ERROR, "Erro interno do sistema")
			print('Este é o erro', e)
			return redirect('/cadfab/cadfabrica')



# Altera uma fábrica
@login_required(login_url='/auth/logar')
def altfabrica(request, id):
	template_name ='altera_fabrica.html'
	altfabrica = get_object_or_404(Fabrica, id=id)

	if request.method == "POST":
		altfabrica.razaosocial = request.POST.get('razaosocial')
		altfabrica.nomefantasia = request.POST.get('nomefantasia')
		altfabrica.cnpj_fabrica = request.POST.get('cnpjfabrica')
		altfabrica.cep_fabrica = request.POST.get('cepfabrica')
		altfabrica.endereco_fabrica = request.POST.get('enderecofabrica')
		altfabrica.cidade_fabrica = request.POST.get('cidadefabrica')
		altfabrica.estado = request.POST.get('estadofabrica')

		altfabrica.save()
		messages.add_message(request, constants.SUCCESS, f"Loja, {altfabrica.razaosocial}, alterada com sucesso.")
		return redirect('/cadfab/listfabrica')

	return render(request, template_name, {'altfabrica': altfabrica})



# Exclui uma fábrica
@login_required(login_url='/auth/logar')
def excluifabrica(request, id):
	excluifb = Fabrica.objects.get(id=id)
		  
	if request.method == "POST":
			excluifb.delete()
			messages.add_message(request, constants.SUCCESS, 'Fábrica excluida com sucesso!')
			return redirect('listfabrica')
	template_name = "confirmar.html"
	excluifb = {"excluifb": excluifb}
	return render(request, template_name, excluifb)



# Mostra detalhes da fábrica selecionada 
def detalhe_fabrica(request, pk):
	template_name = 'detalhe_fabrica.html'
	dffabrica = get_object_or_404(Fabrica, pk=pk)

	dffabrica = {'dffabrica': dffabrica}

	return render(request, template_name, dffabrica)




########### Relatórios das fábricas ############
# Teste Relatório em pdf #
# app/views.py
from io import BytesIO
from django.http import HttpResponse
from django.shortcuts import get_list_or_404
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Frame, PageTemplate
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from .models import Fabrica
import datetime

# ---------- Canvas numerado (Página X de Y) ----------
class NumberedCanvas(Canvas):
    def __init__(self, *args, **kwargs):
        Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        """Adiciona numero total de páginas em cada folha."""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            # desenha o numero de pagina no rodape (ajuste a posicao conforme necessário)
            self.draw_page_number(num_pages)
            Canvas.showPage(self)
        Canvas.save(self)

    def draw_page_number(self, page_count):
        # Personalize a posição e o formato
        page = self._pageNumber
        text = f"Página {page} de {page_count}"
        # x, y em pontos; aqui posicionamos centralizado no rodapé
        self.setFont("Helvetica", 9)
        width, height = A4  # se estiver usando landscape, ajuste
        self.drawCentredString(width / 2.0, 10 * mm, text)

# ---------- Cabeçalho e rodapé para cada página ----------
def header_footer(canvas, doc):
    canvas.saveState()
    styles = getSampleStyleSheet()
    header_text = "Listagem de Fornecedores"
    # Cabeçalho
    canvas.setFont('Helvetica-Bold', 12)
    width, height = landscape(A4) # Estava A4
    canvas.drawString(15 * mm, height - 15 * mm, header_text)
    # Data no canto direito do cabeçalho
    canvas.setFont('Helvetica', 9)
    canvas.drawRightString(width - 15 * mm, height - 15 * mm, datetime.date.today().strftime("%d/%m/%Y"))
    canvas.restoreState()

# ---------- View que cria o PDF ----------
def sales_report_pdf(request):
    # Query: aqui você pode filtrar por data, cliente etc.
    sales = Fabrica.objects.all().order_by('razaosocial', 'id')

    # Monta os dados da tabela
    data = []
    # Cabeçalho da tabela
    data.append(['Razão Social', 'Nome Fantasia', 'CNPJ', 'CEP', 'Endereço', 'Cidade','Estado'])
    for s in sales:
        data.append([
            s.razaosocial,
            s.nomefantasia,
            s.cnpj_fabrica,
			s.cep_fabrica,
			s.endereco_fabrica,
			s.cidade_fabrica,
			s.estado
            #str(s.quantity),
            #f"R$ {s.unit_price:.2f}",
            #f"R$ {s.total:.2f}"
        ])

    # Cria documento
    buffer = BytesIO()
    # Use A4 landscape se precisar mais largura:
    #pagesize = A4  # ou landscape(A4)
    pagesize = landscape(A4)
    doc = SimpleDocTemplate(buffer, pagesize=pagesize,
                            rightMargin=15*mm, leftMargin=15*mm,
                            topMargin=30*mm, bottomMargin=20*mm)

    styles = getSampleStyleSheet()
    styleN = styles['Normal']
    styleH = styles['Heading1']

    elements = []
    # Título
    elements.append(Paragraph("Listagem de Fornecedores", styleH))
    elements.append(Spacer(1, 6))

    # Table
    table = Table(data, repeatRows=1, hAlign='LEFT')
    # Estilo da tabela
    tbl_style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.black),
        ('ALIGN', (3,1), (4,-1), 'RIGHT'),
        ('ALIGN', (0,0), (2,-1), 'LEFT'),
        ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
    ])
    table.setStyle(tbl_style)
    # força repetição do cabeçalho nas páginas seguintes
    table.repeatRows = 1

    elements.append(table)

    # Define template de página para aplicar header/footer
    # Usaremos a função header_footer e NumberedCanvas para numerar total de páginas
    doc.build(elements, onFirstPage=header_footer, onLaterPages=header_footer, canvasmaker=NumberedCanvas)

    pdf = buffer.getvalue()
    buffer.close()
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="dfeito_rel_fornecedores.pdf"'
    response.write(pdf)
    return response