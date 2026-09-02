document.addEventListener("DOMContentLoaded", () => {   
 
    // 1. LÓGICA DO PRELOADER (Executa imediatamente)
    const preloader = document.getElementById("preloader");
    if (preloader) {
        const tempoDeEspera = 300; 

        setTimeout(() => {
            preloader.style.opacity = "0";
            preloader.style.visibility = "hidden";
            
            setTimeout(() => {
                preloader.style.display = "none";
            }, 200);
        }, tempoDeEspera);
    }

    // 2. Sequencia do código 

    const sidebar = document.getElementById("sidebar");
    const hamburger = document.getElementById("hamburger");
    const html = document.documentElement;


    /* =====================================================
       SIDEBAR (HAMBURGUER) — mantém estado após reload
    ===================================================== */
    if (hamburger && sidebar) {
        // 🔹 restaura estado
        const sidebarState = localStorage.getItem("sidebar") || "open";
        if (sidebarState === "closed") {
            sidebar.classList.add("d-none");
        }

        hamburger.addEventListener("click", () => {
            sidebar.classList.toggle("d-none");
            localStorage.setItem(
                "sidebar",
                sidebar.classList.contains("d-none") ? "closed" : "open"
            );
        });
    }

    /* =====================================================
       SUBMENUS (SETINHAS)
    ===================================================== */

    document.querySelectorAll(".menu-toggle").forEach(toggle => {
        toggle.addEventListener("click", () => {
            const li = toggle.closest("li");

            // fecha outros submenus (opcional, fica mais elegante)
            document.querySelectorAll(".sidebar li.open").forEach(item => {
                if (item !== li) item.classList.remove("open");
            });

            li.classList.toggle("open");
        });
    });



    /* =====================================================
       TEMA (CLARO / ESCURO) — mantém após filtros
    ===================================================== */
    const themeSelect = document.getElementById("themeToggle");
    const savedTheme = localStorage.getItem("theme") || "escuro";

    document.body.setAttribute("data-theme", savedTheme);
    themeSelect.value = savedTheme;

    themeSelect.addEventListener("change", () => {
        const theme = themeSelect.value;
        document.body.setAttribute("data-theme", theme);
        localStorage.setItem("theme", theme);
    });





// Função Unificada para Gráficos de Barra - Versão Final Corrigida e Testada
function renderBarChart(id, labels, data, isHorizontal = false) {
    const canvas = document.getElementById(id);
    if (!canvas) return;

    const coresOriginais = ["#3b82f6", "#22c55e", "#facc15", "#fa153b", "#2f4703"];
    const coresBrilho = ["#60a5fa", "#4ade80", "#fde047", "#fca5a5", "#4d7305"];
    const bordasBrilho = ["#93c5fd", "#86efac", "#fef08a", "#fca5a5", "#659c07"];

    new Chart(canvas, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: coresOriginais,
                hoverBackgroundColor: coresBrilho, 
                hoverBorderColor: bordasBrilho,     
                hoverBorderWidth: 2,               
                borderRadius: 6,
                fill: false,
                tension: 0.4,
                borderWidth: 4,
                pointRadius: 8,
                pointBackgroundColor: '#6aaeee',
            }]
        },
        options: {
            indexAxis: isHorizontal ? 'y' : 'x',
            responsive: true,
            
            // Cursor "mãozinha" seguro ao passar pelas barras
            onHover: (event, chartElement) => {
                if (event && event.native && event.native.target) {
                    event.native.target.style.cursor = chartElement.length ? 'pointer' : 'default';
                }
            },
            
            // --- FILTRO POR CLIQUE ATUALIZADO PARA V4 ---
            onClick: (event, chartElements, chart) => {
                try {
                    // Captura os elementos geométricos da barra clicada
                    const activePoints = chart.getElementsAtEventForMode(event.native, 'nearest', { intersect: true }, true);
                    
                    // Verifica se o array contém a barra clicada
                    if (activePoints && activePoints.length > 0) {
                        // Correção v4: extrai o index de dentro da primeira posição do array [0]
                        const indiceElemento = activePoints[0].index; 
                        const labelClicado = chart.data.labels[indiceElemento]; 

                        if (id.toLowerCase().includes('empresa')) {
                            const selectEmpresa = document.querySelector('select[name="empresa"]') || document.getElementById('id_empresa');
                            if (selectEmpresa) selecionarOpcaoPorTexto(selectEmpresa, labelClicado);
                        } else if (id.toLowerCase().includes('fabrica') || id.toLowerCase().includes('fábrica')) {
                            const selectFabrica = document.querySelector('select[name="fabrica"]') || document.getElementById('id_fabrica');
                            if (selectFabrica) selecionarOpcaoPorTexto(selectFabrica, labelClicado);
                        } else if (id.toLowerCase().includes('marca')) {
                            const selectMarca = document.querySelector('select[name="marca"]') || document.getElementById('id_marca');
                            if (selectMarca) selecionarOpcaoPorTexto(selectMarca, labelClicado);
                        }

                        // Submete o formulário disparando o botão Aplicar
                        const btnAplicar = document.querySelector('button[type="submit"]') || document.querySelector('.btn-primary');
                        if (btnAplicar) {
                            btnAplicar.click();
                        }
                    }
                } catch (erro) {
                    console.error("Erro ao aplicar filtro do gráfico:", erro);
                }
            },

            animations: {
                active: { duration: 400 }
            },
            animation: {
                duration: 0 
            },
            interaction: {
                mode: 'index',
                intersect: true
            },
            plugins: {
                legend: {
                    display: false,
                    labels: { color: "#e5e7eb" }
                },
                tooltip: {
                    enabled: true,
                    animation: { duration: 1000 },
                    delay: 1200,
                    backgroundColor: '#1e293b', 
                    titleColor: '#ffffff',       
                    bodyColor: '#cbd5e1',        
                    padding: 12,                 
                    cornerRadius: 8,             
                    boxPadding: 6,               
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            if (context.parsed.y !== null || context.parsed.x !== null) {
                                const valor = isHorizontal ? context.parsed.x : context.parsed.y;
                                label += valor + ' itens';
                            }
                            return label;
                        }
                    }
                }
            },
            scales: {
                x: {
                    ticks: !isHorizontal ? {
                        font: { size: 12 },
                        maxRotation: 45,    
                        minRotation: 0,
                        callback: function(value) {
                            const labelCompleta = this.getLabelForValue(value);
                            const limite = 25;
                            if (labelCompleta && labelCompleta.length > limite) {
                                return labelCompleta.substring(0, 22) + "...";
                            }
                            return labelCompleta;
                        }
                    } : {}
                },
                y: {
                    ticks: isHorizontal ? {
                        color: "#4b5563", 
                        font: { size: 12 }, // Retornado para 12 para melhor leitura na tela maior
                        // Alinha o texto totalmente à esquerda para ganhar espaço
                        align: 'end',
                        crossAlign: 'start',
                        callback: function(value) {
                            const labelCompleta = this.getLabelForValue(value);
                            // Aumentado o limite para 45 caracteres para exibir os nomes na tela grande
                            const limite = 45; 
                            if (labelCompleta && labelCompleta.length > limite) {
                                return labelCompleta.substring(0, 42) + "..."; 
                            }
                            return labelCompleta;
                        }
                    } : {},
                    // Configuração nativa e estável para empurrar o gráfico para a direita e dar espaço ao texto
                    afterDataLimits: function(axis) {
                        if (isHorizontal) {
                            // Adiciona uma margem extra interna para acomodar as labels longas
                            axis.paddingRight = 10;
                        }
                    }
                }
            }
        }
    })
}

/* click filtrar ao clicar nas barras dos gráficos 07/08/2026 */
function selecionarOpcaoPorTexto(selectElement, textoBuscar) {
    for (let i = 0; i < selectElement.options.length; i++) {
        if (selectElement.options[i].text.trim().toLowerCase() === textoBuscar.trim().toLowerCase()) {
            selectElement.selectedIndex = i;
            selectElement.dispatchEvent(new Event('change'));
            break;
        }
    }
}



/*
    /* teste unico gráfico normal e horizontal 07/08/2026 
// Função Unificada para Gráficos de Barra (Vertical e Horizontal)
function renderBarChart(id, labels, data, isHorizontal = false) {
    const canvas = document.getElementById(id);
    if (!canvas) return;

    new Chart(canvas, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: ["#3b82f6", "#22c55e", "#facc15", "#fa153b", "#2f4703"],
                borderRadius: 6,
                fill: false,
                tension: 0.4,
                borderWidth: 4,
                pointRadius: 8,
                pointBackgroundColor: '#6aaeee',
            }]
        },
        options: {
            // Se isHorizontal for true, ativa as barras deitadas
            indexAxis: isHorizontal ? 'y' : 'x',
            responsive: true,
            
            animations: {
                active: { duration: 400 }
            },
            animation: {
                duration: 0 
            },
            interaction: {
                mode: 'index',
                intersect: true
            },
            plugins: {
                legend: {
                    display: false,
                    labels: { color: "#e5e7eb" }
                },
                tooltip: {
                    enabled: true,
                    animation: { duration: 1000 },
                    delay: 1200 
                }
            },
            scales: {
                x: {
                    // Só aplica configurações específicas de texto se o gráfico for VERTICAL
                    ticks: !isHorizontal ? {
                        font: { size: 14 },
                        maxRotation: 0,
                        minRotation: 0,
                        callback: function(value) {
                            const labelCompleta = this.getLabelForValue(value);
                            const limite = 25;
                            if (labelCompleta && labelCompleta.length > limite) {
                                return labelCompleta.substring(0, 18) + "...";
                            }
                            return labelCompleta;
                        }
                    } : {}
                },
                y: {
                    // Só aplica configurações específicas de texto se o gráfico for HORIZONTAL
                    ticks: isHorizontal ? {
                        color: "#4b5563", 
                        font: { size: 14 },
                        callback: function(value) {
                            const labelCompleta = this.getLabelForValue(value);
                            const limite = 30; 
                            if (labelCompleta && labelCompleta.length > limite) {
                                return labelCompleta.substring(0, 25) + "...";
                            }
                            return labelCompleta;
                        }
                    } : {}
                }
            }
        }
    });
}

*/








/*

// Gráfico horizontal 07/08/2026 separados horizontal e normnal dois codigos mais linhas
function renderBarHorizontal(id, labels, data) {
    const canvas = document.getElementById(id);
    if (!canvas) return;

    new Chart(canvas, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: ["#3b82f6", "#22c55e", "#facc15", "#fa153b", "#2f4703"],
                borderRadius: 6,
                fill: false,
                tension: 0.4,
                borderWidth: 4,
                pointRadius: 8,
                pointBackgroundColor: '#6aaeee',
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            
            // Ativa as animações de interação necessárias para o delay funcionar
            animations: {
                active: {
                    duration: 400 
                }
            },

            // Evita a animação das barras subindo/esticando ao carregar a página
            animation: {
                duration: 0 
            },

            // Configura a detecção do mouse nas barras deitadas
            interaction: {
                mode: 'index',
                intersect: true
            },

            plugins: {
                legend: {
                    display: false,
                    labels: { color: "#e5e7eb" }
                },
                tooltip: {
                    enabled: true,
                    animation: {
                        duration: 1000 // Suaviza o surgimento do balão preto
                    },
                    delay: 1200 // Tempo de espera com o mouse parado sobre a barra
                }
            },
            scales: {
                y: {
                    ticks: {
                        color: "#4b5563", 
                        font: {
                            size: 14 
                        },
                        callback: function(value) {
                            const labelCompleta = this.getLabelForValue(value);
                            const limite = 30; 
                            if (labelCompleta && labelCompleta.length > limite) {
                                return labelCompleta.substring(0, 25) + "...";
                            }
                            return labelCompleta;
                        }
                    }
                }
            }
        }
    });
}





// Fim horizontal
function renderBar(id, labels, data) {
    const canvas = document.getElementById(id);
    if (!canvas) return;

    new Chart(canvas, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: ["#3b82f6", "#22c55e", "#facc15", "#fa153b", "#2f4703"],
                borderRadius: 6,
                fill: false,
                tension: 0.4,
                borderWidth: 4,
                pointRadius: 8,
                pointBackgroundColor: '#6aaeee',
            }]
        },
        options: {
            responsive: true,
            
            // Gerencia as animações corretamente na v4
            animations: {
                // Mantém o carregamento inicial estático (sem animação ao abrir a página)
                active: {
                    duration: 400 
                }
            },

            // Força o gráfico a não animar as barras subindo ao carregar a página
            animation: {
                duration: 0 
            },

            interaction: {
                mode: 'index',
                intersect: true
            },

            plugins: {
                legend: {
                    display: false,
                    labels: { color: "#e5e7eb" }
                },
                tooltip: {
                    enabled: true,
                    // O segredo na v4: controla o delay de surgimento do balão preto (em milissegundos)
                    animation: {
                        duration: 700 // 1000 Tempo para o balão aparecer suavemente
                    },
                    // Tempo de espera parado com o mouse para ativar o tooltip
                    delay: 1200 
                }
            },
            scales: {
                x: {
                    ticks: {
                        font: {
                            size: 14 
                        },
                        maxRotation: 0,
                        minRotation: 0,
                        callback: function(value) {
                            const labelCompleta = this.getLabelForValue(value);
                            const limite = 25;
                            if (labelCompleta && labelCompleta.length > limite) {
                                return labelCompleta.substring(0, 18) + "...";
                            }
                            return labelCompleta;
                        }
                    }
                }
            }
        }
    });
}
*/

//}); // Fechamento correto do DOMContentLoaded do início do seu arquivo

   
    // ⚠️ dados vindos do Django (JSON)
    if (typeof grafEmpresa !== "undefined") {
        renderBarChart("grafEmpresa", grafEmpresa.labels, grafEmpresa.data, true);
    }

    if (typeof grafMediaEmpresa !== "undefined") {
        renderBarChart("grafMediaEmpresa", grafMediaEmpresa.labels, grafMediaEmpresa.data, true);
    }

    if (typeof grafFabrica !== "undefined") {
        renderBarChart("grafFabrica", grafFabrica.labels, grafFabrica.data, true);
        //renderBarFabrica("grafFabrica", grafFabrica.labels, grafFabrica.data);
    }

    if (typeof grafMediaFabrica !== "undefined") {
        renderBarChart("grafMediaFabrica", grafMediaFabrica.labels, grafMediaFabrica.data, true);
        //renderBarMediaFabrica("grafMediaFabrica", grafMediaFabrica.labels, grafMediaFabrica.data);
    }



    if (typeof grafMarca !== "undefined") {
        renderBarChart("grafMarca", grafMarca.labels, grafMarca.data);
    }

    if (typeof grafMediaMarca !== "undefined") {
        renderBarChart("grafMediaMarca", grafMediaMarca.labels, grafMediaMarca.data);
        //renderBarMediaMarca("grafMediaMarca", grafMediaMarca.labels, grafMediaMarca.data);

    }

    if (typeof grafRanking !== "undefined") {
        renderBarChart("grafRanking", grafRanking.labels, grafRanking.data, true);
    }

});



console.log("Testing... Ok"); 

 $('#myModal').on('hidden.bs.modal', function () {
  location.reload();}); // reloads the current page

 
$(function() {
  var alert = $('div.alert[auto-close]');
  alert.each(function() {
    var that = $(this);
    var time_period = that.attr('auto-close');
    setTimeout(function() {
      that.alert('close');
    }, time_period);
});

})

// 3. TRAVA DE SEGURANÇA (Deixe fora do DOMContentLoaded, no final do arquivo)
setTimeout(() => {
    const preloader = document.getElementById("preloader");
    if (preloader && preloader.style.display !== "none") {
        preloader.style.opacity = "0";
        preloader.style.visibility = "hidden";
        preloader.style.display = "none";
    }
}, 4000);
