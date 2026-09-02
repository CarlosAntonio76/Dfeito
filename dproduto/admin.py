#from django.contrib import admin
#from .models import Produtos
#admin.site.register(Produtos)

from django.contrib import admin
from import_export import resources, fields
from import_export.admin import ImportExportModelAdmin
from import_export.fields import Field
from import_export.widgets import ForeignKeyWidget
from .models import Produtos, Fabrica, Cores, Marca, Tamanho, Loja


class ProdutoResource(resources.ModelResource):
    # Mapeia a coluna 'fabrica' do Excel para a ForeignKey 'fabrica' do model Produto
    fabrica = fields.Field(
        column_name='codfabrica', # Nome da coluna na sua planilha Excel
        attribute='fabrica',
        widget=ForeignKeyWidget(Fabrica, field='codfabrica') # Substitua 'nome' pelo campo que você usa para identificar a Fábrica
    )
    
    loja = fields.Field(
        column_name='id_empresa',
        attribute='empresa',
        widget=ForeignKeyWidget(Loja, field='id') # Ou field='codigo'
    )

    marca = fields.Field(
        column_name='id_marca',
        attribute='marca',
        widget=ForeignKeyWidget(Marca, field='id') # Ou field='codigo'
    )
    # Relacionando 'cor' (na coluna do excel 'Cor')
    cor = fields.Field(
        column_name='id_cor',
        attribute='cor',
        widget=ForeignKeyWidget(Cores, field='id') # Ou field='codigo'
    )
    # Relacionando 'tamanho' (na coluna do excel 'Tamanho')
    tamanho = fields.Field(
        column_name='id_tamanho',
        attribute='tamanho',
        widget=ForeignKeyWidget(Tamanho, field='id') # Ou field='codigo'
    )

    
    class Meta:
        model = Produtos
        fields = ('id', 'id_empresa', 'codempresa', 'referencia', 'codprod', 'descricao', 'precoc', 'codfabrica', 'estoque', 'precov', 'id_cor',
                  'fabrica', 'id_marca', 'id_tamanho', 'unidade', 'id_usuario', 'reservado', 'mostrar' ) # Campos processados
        #import_id_fields = ('tamanho', 'fabrica', 'marca')


@admin.register(Produtos)
class ProdutoAdmin(ImportExportModelAdmin):
    resource_class = ProdutoResource
       
    list_display = ('codprod', 'descricao', 'fabrica', 'usuario')
    list_filter = ('codprod', 'descricao') # Seus filtros aqui
    search_fields = ('codprod', 'descricao')

