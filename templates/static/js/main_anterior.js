document.addEventListener("DOMContentLoaded", () => {

    /* HAMBURGUER */
    document.getElementById("hamburger").addEventListener("click", () => {
        document.getElementById("sidebar").classList.toggle("d-none");
    });

    /* SUBMENUS */
    document.querySelectorAll(".menu-toggle").forEach(el => {
        el.addEventListener("click", () => {
            el.parentElement.classList.toggle("open");
        });
    });

    /* TEMA NOVO */
    const themeSelect = document.getElementById("themeToggle");
    const html = document.documentElement;

    // 🔹 Carrega tema salvo
    const savedTheme = localStorage.getItem("theme") || "claro";
    html.setAttribute("data-theme", savedTheme);

    if (themeSelect) {
        themeSelect.value = savedTheme;

        // 🔹 Troca tema
        themeSelect.addEventListener("change", function () {
            const theme = this.value;
            html.setAttribute("data-theme", theme);
            localStorage.setItem("theme", theme);
        });
    };

    /* GRÁFICOS */
    function bar(id, labels, data) {
        new Chart(document.getElementById(id), {
            type: "bar",
            data: {
                labels,
                datasets: [{
                    data,
                    backgroundColor: ["#2563eb", "#16a34a", "#facc15"]
                }]
            },
            options: {
                plugins: { legend: { display: false } },
                scales: { y: { beginAtZero: true } }
            }
        });
    }

    // ⚠️ USAR .data (igual ao backend)
    bar("grafEmpresa", grafEmpresa.labels, grafEmpresa.data);
    bar("grafFabrica", grafFabrica.labels, grafFabrica.data);
    bar("grafMarca", grafMarca.labels, grafMarca.data);

    
    
});
