
/* =========================================
   PETGESTÃO - DASHBOARD.JS
========================================= */

document.addEventListener("DOMContentLoaded", () => {

    // =====================================
    // 1. DADOS DEMONSTRATIVOS
    // =====================================

    const demoData = {
        isDemo: true,

        organization: {
            name: "Minha organização"
        },

        user: {
            name: "Isadora",
            role: "Administradora",
            scope: "organization"
        },

        summary: {
            totalAnimals: 128,
            totalAdoptions: 35,
            pendingCare: 8,
            activeFosters: 12,
            activeVolunteers: 24,
            totalDonations: 46
        },

        charts: {
            animalsByStatus: {
                labels: [
                    "Disponíveis",
                    "Adotados",
                    "Em tratamento",
                    "Lar temporário"
                ],
                values: [52, 35, 18, 23]
            },

            animalMovements: {
                week: {
                    labels: ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"],
                    entries: [3, 2, 4, 1, 3, 2, 1],
                    adoptions: [1, 2, 1, 2, 1, 1, 0]
                },

                month: {
                    labels: ["Semana 1", "Semana 2", "Semana 3", "Semana 4"],
                    entries: [12, 18, 15, 20],
                    adoptions: [8, 10, 7, 10]
                },

                year: {
                    labels: [
                        "Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
                        "Jul", "Ago", "Set", "Out", "Nov", "Dez"
                    ],
                    entries: [12, 18, 15, 22, 17, 25, 20, 24, 18, 26, 21, 20],
                    adoptions: [7, 10, 9, 12, 11, 15, 13, 14, 10, 16, 12, 10]
                },

                all: {
                    labels: ["2023", "2024", "2025", "2026"],
                    entries: [120, 180, 210, 220],
                    adoptions: [65, 105, 130, 145]
                }
            },

            donations: {
                week: {
                    labels: ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"],
                    values: [4, 6, 3, 8, 5, 9, 4]
                },

                month: {
                    labels: ["Semana 1", "Semana 2", "Semana 3", "Semana 4"],
                    values: [12, 18, 9, 20]
                },

                year: {
                    labels: [
                        "Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
                        "Jul", "Ago", "Set", "Out", "Nov", "Dez"
                    ],
                    values: [20, 25, 18, 30, 22, 35, 28, 32, 25, 40, 36, 30]
                },

                all: {
                    labels: ["2023", "2024", "2025", "2026"],
                    values: [120, 180, 250, 310]
                }
            },

            stock: {
                labels: ["Ração", "Medicamentos", "Higiene", "Acessórios"],
                values: [85, 42, 60, 28]
            }
        },

        alerts: [
            {
                title: "Vacinação pendente",
                description: "3 animais precisam atualizar a vacinação.",
                type: "warning"
            },
            {
                title: "Estoque baixo",
                description: "A quantidade de medicamentos está baixa.",
                type: "danger"
            },
            {
                title: "Cadastro atualizado",
                description: "Novo animal cadastrado na organização.",
                type: "success"
            }
        ],

        appointments: [
            {
                title: "Consulta veterinária",
                description: "03/12/2026 • 09:00",
                type: "calendar"
            },
            {
                title: "Retorno veterinário",
                description: "04/12/2026 • 14:00",
                type: "calendar"
            },
            {
                title: "Campanha de adoção",
                description: "05/12/2026 • 10:00",
                type: "heart"
            }
        ],

        activities: [
            {
                title: "Animal cadastrado",
                description: "Um novo animal foi adicionado ao sistema.",
                type: "paw"
            },
            {
                title: "Doação registrada",
                description: "Uma nova doação foi registrada.",
                type: "gift"
            },
            {
                title: "Voluntário cadastrado",
                description: "Um novo voluntário entrou na organização.",
                type: "user"
            }
        ]
    };


    // =====================================
    // 2. ELEMENTOS DA PÁGINA
    // =====================================

    const sidebar = document.getElementById("sidebar");
    const sidebarOverlay = document.getElementById("sidebarOverlay");
    const menuToggle = document.getElementById("menuToggle");

    const periodFilter = document.getElementById("periodFilter");
    const customDateFilter = document.getElementById("customDateFilter");
    const startDate = document.getElementById("startDate");
    const endDate = document.getElementById("endDate");
    const applyDateFilter = document.getElementById("applyDateFilter");

    const globalSearch = document.getElementById("globalSearch");
    const demoNotice = document.getElementById("demoNotice");

    const chartsInstances = {};


    // =====================================
    // 3. MENU HAMBÚRGUER
    // =====================================

    function openSidebar() {
        sidebar.classList.add("open");
        sidebarOverlay.classList.add("active");
        menuToggle.setAttribute("aria-expanded", "true");
        menuToggle.setAttribute("aria-label", "Fechar menu");
    }

    function closeSidebar() {
        sidebar.classList.remove("open");
        sidebarOverlay.classList.remove("active");
        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute("aria-label", "Abrir menu");
    }

    menuToggle.addEventListener("click", () => {
        const isOpen = sidebar.classList.contains("open");

        if (isOpen) {
            closeSidebar();
        } else {
            openSidebar();
        }
    });

    sidebarOverlay.addEventListener("click", closeSidebar);

    document.querySelectorAll(".sidebar .nav-link").forEach(link => {
        link.addEventListener("click", closeSidebar);
    });

    document.addEventListener("keydown", event => {
        if (event.key === "Escape") {
            closeSidebar();
        }
    });


    // =====================================
    // 4. DATA ATUAL
    // =====================================

    function renderCurrentDate() {
        const dateElement = document.getElementById("currentDate");

        const today = new Date();

        dateElement.textContent = today.toLocaleDateString("pt-BR", {
            weekday: "long",
            day: "numeric",
            month: "long",
            year: "numeric"
        });
    }


    // =====================================
    // 5. INFORMAÇÕES DO USUÁRIO
    // =====================================

    function renderUser(data) {
        const userName = data.user?.name || "Usuário";
        const userRole = data.user?.role || "Usuário";
        const organization = data.organization?.name || "Minha organização";

        document.getElementById("userName").textContent = userName;
        document.getElementById("welcomeName").textContent = userName;
        document.getElementById("userRole").textContent = userRole;
        document.getElementById("organizationName").textContent = organization;

        document.getElementById("userAvatar").textContent =
            userName.charAt(0).toUpperCase();
    }


    // =====================================
    // 6. INDICADORES
    // =====================================

    function renderSummary(summary) {
        document.getElementById("totalAnimals").textContent =
            summary.totalAnimals ?? 0;

        document.getElementById("totalAdoptions").textContent =
            summary.totalAdoptions ?? 0;

        document.getElementById("pendingCare").textContent =
            summary.pendingCare ?? 0;

        document.getElementById("activeFosters").textContent =
            summary.activeFosters ?? 0;

        document.getElementById("activeVolunteers").textContent =
            summary.activeVolunteers ?? 0;

        document.getElementById("totalDonations").textContent =
            summary.totalDonations ?? 0;
    }


    // =====================================
    // 7. CONFIGURAÇÃO DOS GRÁFICOS
    // =====================================

    const chartDefaults = {
        responsive: true,
        maintainAspectRatio: false,
        animation: {
            duration: 700
        },
        plugins: {
            legend: {
                labels: {
                    color: "#64748b",
                    usePointStyle: true,
                    padding: 18,
                    font: {
                        family: "Nunito Sans",
                        size: 11
                    }
                }
            }
        }
    };


    // =====================================
    // 8. DESTRUIR GRÁFICOS ANTERIORES
    // =====================================

    function destroyCharts() {
        Object.values(chartsInstances).forEach(chart => {
            if (chart) {
                chart.destroy();
            }
        });

        Object.keys(chartsInstances).forEach(key => {
            delete chartsInstances[key];
        });
    }


    // =====================================
    // 9. CRIAR OS QUATRO GRÁFICOS
    // =====================================

    function renderCharts(charts, period) {

        if (typeof Chart === "undefined") {
            console.error("Chart.js não foi carregado.");
            return;
        }

        destroyCharts();

        // GRÁFICO 1: SITUAÇÃO DOS ANIMAIS

        const animalsData = charts.animalsByStatus || {};

        chartsInstances.animals = new Chart(
            document.getElementById("animalsChart"),
            {
                type: "doughnut",

                data: {
                    labels: animalsData.labels || [],
                    datasets: [{
                        data: animalsData.values || [],
                        backgroundColor: [
                            "#3978B8",
                            "#2E9B72",
                            "#E99B42",
                            "#8A70C5"
                        ],
                        borderWidth: 3,
                        borderColor: "#ffffff",
                        hoverOffset: 8
                    }]
                },

                options: {
                    ...chartDefaults,
                    cutout: "66%",
                    plugins: {
                        ...chartDefaults.plugins,
                        legend: {
                            position: "bottom",
                            labels: chartDefaults.plugins.legend.labels
                        }
                    }
                }
            }
        );


        // GRÁFICO 2: ENTRADAS E ADOÇÕES

        const movementData =
            charts.animalMovements?.[period] ||
            charts.animalMovements?.all ||
            { labels: [], entries: [], adoptions: [] };

        chartsInstances.adoptions = new Chart(
            document.getElementById("adoptionsChart"),
            {
                type: "bar",

                data: {
                    labels: movementData.labels || [],

                    datasets: [
                        {
                            label: "Entradas",
                            data: movementData.entries || [],
                            backgroundColor: "#3978B8",
                            borderRadius: 5
                        },
                        {
                            label: "Adoções",
                            data: movementData.adoptions || [],
                            backgroundColor: "#2E9B72",
                            borderRadius: 5
                        }
                    ]
                },

                options: {
                    ...chartDefaults,
                    plugins: {
                        ...chartDefaults.plugins,
                        legend: {
                            position: "bottom",
                            labels: chartDefaults.plugins.legend.labels
                        }
                    },
                    scales: {
                        x: {
                            grid: {
                                display: false
                            },
                            ticks: {
                                color: "#7b8798"
                            }
                        },
                        y: {
                            beginAtZero: true,
                            ticks: {
                                precision: 0,
                                color: "#7b8798"
                            },
                            grid: {
                                color: "#edf0f4"
                            }
                        }
                    }
                }
            }
        );


        // GRÁFICO 3: HISTÓRICO DE DOAÇÕES

        const donationData =
            charts.donations?.[period] ||
            charts.donations?.all ||
            { labels: [], values: [] };

        chartsInstances.donations = new Chart(
            document.getElementById("donationsChart"),
            {
                type: "line",

                data: {
                    labels: donationData.labels || [],

                    datasets: [{
                        label: "Doações",
                        data: donationData.values || [],
                        borderColor: "#8A70C5",
                        backgroundColor: "rgba(138, 112, 197, 0.13)",
                        fill: true,
                        tension: 0.35,
                        pointRadius: 4,
                        pointHoverRadius: 6,
                        pointBackgroundColor: "#8A70C5"
                    }]
                },

                options: {
                    ...chartDefaults,
                    plugins: {
                        ...chartDefaults.plugins,
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        x: {
                            grid: {
                                display: false
                            },
                            ticks: {
                                color: "#7b8798"
                            }
                        },
                        y: {
                            beginAtZero: true,
                            ticks: {
                                precision: 0,
                                color: "#7b8798"
                            },
                            grid: {
                                color: "#edf0f4"
                            }
                        }
                    }
                }
            }
        );


        // GRÁFICO 4: ESTOQUE POR CATEGORIA

        const stockData = charts.stock || {};

        chartsInstances.stock = new Chart(
            document.getElementById("stockChart"),
            {
                type: "bar",

                data: {
                    labels: stockData.labels || [],

                    datasets: [{
                        label: "Quantidade disponível",
                        data: stockData.values || [],
                        backgroundColor: [
                            "#3978B8",
                            "#E99B42",
                            "#2E9B72",
                            "#8A70C5"
                        ],
                        borderRadius: 5
                    }]
                },

                options: {
                    ...chartDefaults,
                    indexAxis: "y",
                    plugins: {
                        ...chartDefaults.plugins,
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        x: {
                            beginAtZero: true,
                            ticks: {
                                precision: 0,
                                color: "#7b8798"
                            },
                            grid: {
                                color: "#edf0f4"
                            }
                        },
                        y: {
                            grid: {
                                display: false
                            },
                            ticks: {
                                color: "#7b8798"
                            }
                        }
                    }
                }
            }
        );
    }


    // =====================================
    // 10. ALERTAS, COMPROMISSOS E ATIVIDADES
    // =====================================

    function renderInformationList(elementId, items, defaultIcon) {

        const container = document.getElementById(elementId);
        container.replaceChildren();

        if (!items || items.length === 0) {
            const empty = document.createElement("p");
            empty.className = "empty-message";
            empty.textContent = "Nenhuma informação registrada.";
            container.appendChild(empty);
            return;
        }

        items.forEach(item => {
            const row = document.createElement("div");
            row.className = "information-item searchable";

            const indicator = document.createElement("div");
            indicator.className = "item-indicator";

            const type = item.type || defaultIcon;

            const iconMap = {
                warning: "alert-triangle",
                danger: "alert-circle",
                success: "check-circle",
                calendar: "calendar",
                heart: "heart",
                paw: "paw-print",
                gift: "gift",
                user: "user-plus"
            };

            if (type === "warning" || type === "danger" || type === "success") {
                indicator.classList.add(type);
            }

            const icon = document.createElement("i");
            icon.setAttribute("data-lucide", iconMap[type] || "info");

            indicator.appendChild(icon);

            const text = document.createElement("div");
            text.className = "item-text";

            const title = document.createElement("strong");
            title.textContent = item.title || "Informação";

            const description = document.createElement("span");
            description.textContent = item.description || "";

            text.append(title, description);
            row.append(indicator, text);
            container.appendChild(row);
        });
    }


    // =====================================
    // 11. ATUALIZAR DASHBOARD
    // =====================================

    function renderDashboard(data, period = "month") {

        renderUser(data);
        renderSummary(data.summary || {});
        renderCharts(data.charts || {}, period);

        renderInformationList(
            "alertsList",
            data.alerts,
            "warning"
        );

        renderInformationList(
            "appointmentsList",
            data.appointments,
            "calendar"
        );

        renderInformationList(
            "activitiesList",
            data.activities,
            "activity"
        );

        if (data.isDemo === true) {
            demoNotice.hidden = false;
        } else {
            demoNotice.hidden = true;
        }

        // Atualiza os ícones adicionados dinamicamente.
        if (window.lucide) {
            window.lucide.createIcons();
        }
    }


    // =====================================
    // 12. FILTRO DE PERÍODO
    // =====================================

    let currentData = demoData;

    function updatePeriod(period) {

        if (period === "custom") {
            customDateFilter.hidden = false;
            return;
        }

        customDateFilter.hidden = true;
        renderDashboard(currentData, period);
    }

    periodFilter.addEventListener("change", () => {
        updatePeriod(periodFilter.value);
    });


    // =====================================
    // 13. PERÍODO PERSONALIZADO
    // =====================================

    applyDateFilter.addEventListener("click", () => {

        const initialDate = startDate.value;
        const finalDate = endDate.value;

        if (!initialDate || !finalDate) {
            alert("Informe a data inicial e a data final.");
            return;
        }

        if (initialDate > finalDate) {
            alert("A data inicial não pode ser maior que a data final.");
            return;
        }

        /*
         * O período personalizado depende de uma consulta
         * específica ao backend.
         *
         * Enquanto essa integração não estiver pronta,
         * os gráficos utilizam os dados de todo o período.
         */

        renderDashboard(currentData, "all");

        alert(
            "Período selecionado: " +
            new Date(initialDate + "T12:00:00").toLocaleDateString("pt-BR") +
            " até " +
            new Date(finalDate + "T12:00:00").toLocaleDateString("pt-BR") +
            ". A consulta personalizada será conectada à API."
        );
    });


    // =====================================
    // 14. BARRA DE PESQUISA
    // =====================================

    globalSearch.addEventListener("input", () => {

        const searchTerm = globalSearch.value
            .trim()
            .toLocaleLowerCase("pt-BR");

        const searchableItems = document.querySelectorAll(".searchable");

        searchableItems.forEach(item => {

            const content = item.textContent.toLocaleLowerCase("pt-BR");

            const matches = content.includes(searchTerm);

            item.classList.toggle(
                "search-hidden",
                searchTerm !== "" && !matches
            );
        });
    });


    // =====================================
    // 15. CARREGAMENTO DOS DADOS
    // =====================================

    async function loadDashboard() {

        renderCurrentDate();

        // Primeiro, exibe os dados demonstrativos.
        renderDashboard(demoData, periodFilter.value);

        /*
         * Depois tenta buscar os dados reais da API.
         * A API deve retornar o contrato descrito abaixo.
         */
try {
            const base = location.port === "8000" ? "/api" : "http://127.0.0.1:8000/api";
            const token = sessionStorage.getItem("access_token");
            const resposta = await fetch(base + "/dashboard/resumo/", {
                headers: token ? { Authorization: "Bearer " + token } : {},
                credentials: "include"
            });
            if (resposta.ok) {
                const apiData = await resposta.json();
                if (apiData && apiData.summary && apiData.charts) {
                    currentData = apiData;
                    renderDashboard(currentData, periodFilter.value);
                }
            } else {
                console.warn("Dashboard: API respondeu", resposta.status);
            }
        } catch (error) {
            console.warn("Não foi possível carregar os dados da API.", error);
            currentData = demoData;
        }
        if (window.lucide) {
            window.lucide.createIcons();
        }
    }


    // =====================================
    // 16. INICIALIZAÇÃO
    // =====================================

    loadDashboard();

});
