# views.py
from django.shortcuts import render
from django.db.models import Count
from .models import Venda, Produto # Supondo modelos Venda e Produto

def ranking_produtos(request):
    # Agrega vendas por produto e ordena
    ranking_data = Venda.objects.values('produto__codigo', 'produto__descricao') \
                                .annotate(total_vendas=Count('produto')) \
                                .order_by('-total_vendas')[:10] # Top 10
    
    # Prepara para enviar ao template
    produtos = [item['produto__descricao'] for item in ranking_data]
    codigos = [item['produto__codigo'] for item in ranking_data]
    vendas = [item['total_vendas'] for item in ranking_data]

    context = {
        'produtos': produtos,
        'codigos': codigos,
        'vendas': vendas
    }
    return render(request, 'ranking_produtos.html', context)


--------------------------


<!-- ranking_produtos.html -->
<!DOCTYPE html>
<html>
<head>
    <title>Ranking de Produtos</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <div style="width: 80%; margin: auto;">
        <canvas id="rankingChart"></canvas>
    </div>

    <script>
        // Dados vindos do Django (passados via template context)
        const produtos = {{ produtos|safe }}; // Descrições
        const codigos = {{ codigos|safe }};   // Códigos
        const vendas = {{ vendas|safe }};     // Quantidade vendida

        // Concatena Código e Descrição para os labels
        const labels = codigos.map((codigo, index) => `${codigo} - ${produtos[index]}`);

        const ctx = document.getElementById('rankingChart').getContext('2d');
        const rankingChart = new Chart(ctx, {
            type: 'bar', // Gráfico de barras para ranking
            data: {
                labels: labels, // Códigos e Descrições
                datasets: [{
                    label: 'Total de Vendas',
                    data: vendas, // Quantidade de vendas
                    backgroundColor: 'rgba(75, 192, 192, 0.6)',
                    borderColor: 'rgba(75, 192, 192, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                indexAxis: 'y', // Barras horizontais para melhor leitura de nomes longos
                responsive: true,
                scales: {
                    x: { beginAtZero: true }
                },
                plugins: {
                    title: {
                        display: true,
                        text: 'Ranking de Produtos Mais Vendidos'
                    }
                }
            }
        });
    </script>
</body>
</html>

-----------------------------


# urls.py (do seu app)
from django.urls import path
from . import views

urlpatterns = [
    path('ranking/', views.ranking_produtos, name='ranking_produtos'),
]


