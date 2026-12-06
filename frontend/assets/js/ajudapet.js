/* ========================================
   PETGESTÃO - MÓDULO AJUDAPET
======================================== */

document.addEventListener("DOMContentLoaded", () => {

    // ELEMENTOS PRINCIPAIS
    const donationsTable = document.getElementById("donationsTableBody");
    const stockTable = document.getElementById("stockTableBody");

    const donationModal = document.getElementById("donationModal");
    const stockModal = document.getElementById("stockModal");

    const donationForm = document.getElementById("donationForm");
    const stockForm = document.getElementById("stockForm");

    let donations = [];
    let stockItems = [];

    let donationsDemo = false;
    let stockDemo = false;

    // DADOS DEMONSTRATIVOS
    const demoDonations = [
        {
            id: 1,
            donor: "Maria Oliveira",
            type: "Ração",
            description: "Ração para cães adultos",
            quantity: 20,
            unit: "Kg",
            date: getToday(),
            status: "Recebida",
            notes: "Doação recebida pela ONG."
        },
        {
            id: 2,
            donor: "Pet Shop Amigo",
            type: "Medicamentos",
            description: "Medicamentos veterinários",
            quantity: 5,
            unit: "Unidades",
            date: getDateDaysAgo(2),
            status: "Recebida",
            notes: ""
        },
        {
            id: 3,
            donor: "João Santos",
            type: "Acessórios",
            description: "Coleiras e guias",
            quantity: 10,
            unit: "Unidades",
            date: getDateDaysAgo(4),
            status: "Recebida",
            notes: ""
        },
        {
            id: 4,
            donor: "Ana Costa",
            type: "Higiene",
            description: "Produtos de limpeza",
            quantity: 8,
            unit: "Unidades",
            date: getDateDaysAgo(1),
            status: "Pendente",
            notes: "Aguardando recebimento."
        }
    ];

    const demoStock = [
        {
            id: 1,
            name: "Ração para cães",
            category: "Ração",
            quantity: 35,
            unit: "Kg",
            minimum: 10,
            notes: ""
        },
        {
            id: 2,
            name: "Ração para gatos",
            category: "Ração",
            quantity: 6,
            unit: "Kg",
            minimum: 10,
            notes: ""
        },
        {
            id: 3,
            name: "Shampoo veterinário",
            category: "Higiene",
            quantity: 12,
            unit: "Unidades",
            minimum: 5,
            notes: ""
        },
        {
            id: 4,
            name: "Antisséptico",
            category: "Medicamentos",
            quantity: 3,
            unit: "Unidades",
            minimum: 5,
            notes: ""
        },
        {
            id: 5,
            name: "Coleiras",
            category: "Acessórios",
            quantity: 18,
            unit: "Unidades",
            minimum: 5,
            notes: ""
        }
    ];

    // FUNÇÕES DE DATA
    function getToday() {
        const date = new Date();
        const localDate = new Date(
            date.getTime() - date.getTimezoneOffset() * 60000
        );

        return localDate.toISOString().split("T")[0];
    }

    function getDateDaysAgo(days) {
        const date = new Date();
        date.setDate(date.getDate() - days);

        const localDate = new Date(
            date.getTime() - date.getTimezoneOffset() * 60000
        );

        return localDate.toISOString().split("T")[0];
    }

    function formatDate(value) {
        if (!value) return "Não informada";

        const parts = value.split("-");

        if (parts.length !== 3) return value;

        return `${parts[2]}/${parts[1]}/${parts[0]}`;
    }

    // PROTEÇÃO DOS TEXTOS EXIBIDOS NA PÁGINA
    function escapeHTML(value) {
        return String(value ?? "").replace(/[&<>"']/g, character => {
            const entities = {
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#039;"
            };

            return entities[character];
        });
    }

    // CONVERSÃO ENTRE O FRONT E A API
    const UNIT_API_TO_UI = { un: "Unidades", kg: "Kg", l: "Litros", pct: "Pacotes" };

    function unitToApi(value) {
        const text = String(value ?? "").trim().toLowerCase();
        if (text.startsWith("kg") || text.startsWith("quil")) return "kg";
        if (text === "l" || text.startsWith("lit")) return "l";
        if (text.startsWith("pac")) return "pct";
        return "un";
    }

    function normalizeDonation(item) {
        return {
            id: item.id,
            donor: item.doador_nome || item.doador_cadastro || "",
            type: item.tipo_doacao || "Outros",
            description: item.descricao || item.produto_nome || "",
            quantity: Number(item.quantidade ?? 0),
            unit: UNIT_API_TO_UI[item.produto_unidade] || "Unidades",
            date: item.data ?? "",
            status: item.status === "pendente" ? "Pendente" : "Recebida",
            notes: item.observacao ?? ""
        };
    }

    function normalizeStock(item) {
        return {
            id: item.id,
            name: item.nome ?? "",
            category: item.categoria || "Outros",
            quantity: Number(item.saldo ?? 0),
            unit: UNIT_API_TO_UI[item.unidade] || "Unidades",
            minimum: Number(item.estoque_minimo ?? 0),
            notes: item.observacoes ?? ""
        };
    }

    // CARREGAMENTO DAS DOAÇÕES
    async function loadDonations() {
        donationsTable.innerHTML = `
            <tr>
                <td colspan="7" class="loading-cell">Carregando doações...</td>
            </tr>
        `;

        try {
            if (typeof PetGestaoAPI === "undefined") {
                throw new Error("API indisponível.");
            }

            const response = await PetGestaoAPI.get("/ajudapet/doacoes/");

            const records = Array.isArray(response)
                ? response
                : (response.results ?? response.data ?? []);

            donations = records.map(normalizeDonation);
            donationsDemo = false;

        } catch (error) {
            console.warn("Usando doações demonstrativas.", error);

            donations = demoDonations.map(item => ({ ...item }));
            donationsDemo = true;
        }

        renderDonations();
        updateStatistics();
        updateDataNotice();
    }

    // CARREGAMENTO DO ESTOQUE
    async function loadStock() {
        stockTable.innerHTML = `
            <tr>
                <td colspan="7" class="loading-cell">Carregando estoque...</td>
            </tr>
        `;

        try {
            if (typeof PetGestaoAPI === "undefined") {
                throw new Error("API indisponível.");
            }

            const response = await PetGestaoAPI.get("/ajudapet/estoque/");

            const records = Array.isArray(response)
                ? response
                : (response.results ?? response.data ?? []);

            stockItems = records.map(normalizeStock);
            stockDemo = false;

        } catch (error) {
            console.warn("Usando estoque demonstrativo.", error);

            stockItems = demoStock.map(item => ({ ...item }));
            stockDemo = true;
        }

        renderStock();
        updateStatistics();
        updateDataNotice();
    }

    // AVISO SOBRE DADOS DEMONSTRATIVOS
    function updateDataNotice() {
        document.getElementById("helpDataNotice").hidden =
            !donationsDemo && !stockDemo;
    }

    // INDICADORES
    function updateStatistics() {
        document.getElementById("statDonations").textContent =
            donations.filter(item => item.status === "Recebida").length;

        document.getElementById("statItems").textContent =
            stockItems.length;

        document.getElementById("statLowStock").textContent =
            stockItems.filter(item => item.quantity <= item.minimum).length;

        document.getElementById("statCategories").textContent =
            new Set(stockItems.map(item => item.category)).size;

        const hasLowStock = stockItems.some(
            item => item.quantity <= item.minimum
        );

        document.getElementById("stockWarning").hidden = !hasLowStock;
    }

    // ABAS
    function switchTab(tab) {
        const donationsTab = document.getElementById("donationsTab");
        const stockTab = document.getElementById("stockTab");

        const donationsSection = document.getElementById("donationsSection");
        const stockSection = document.getElementById("stockSection");

        const showDonations = tab === "donations";

        donationsTab.classList.toggle("active", showDonations);
        stockTab.classList.toggle("active", !showDonations);

        donationsTab.setAttribute("aria-selected", String(showDonations));
        stockTab.setAttribute("aria-selected", String(!showDonations));

        donationsSection.classList.toggle("active", showDonations);
        stockSection.classList.toggle("active", !showDonations);

        donationsSection.hidden = !showDonations;
        stockSection.hidden = showDonations;
    }

    document.getElementById("donationsTab").addEventListener(
        "click",
        () => switchTab("donations")
    );

    document.getElementById("stockTab").addEventListener(
        "click",
        () => switchTab("stock")
    );

    // DOAÇÕES
    function renderDonations() {
        const search = document.getElementById("donationSearch")
            .value.trim().toLowerCase();

        const type = document.getElementById("donationTypeFilter").value;
        const status = document.getElementById("donationStatusFilter").value;

        const filtered = donations.filter(item => {
            const matchesSearch =
                item.donor.toLowerCase().includes(search) ||
                item.description.toLowerCase().includes(search);

            return matchesSearch &&
                (!type || item.type === type) &&
                (!status || item.status === status);
        });

        document.getElementById("donationsEmptyState").hidden =
            filtered.length > 0;

        donationsTable.style.display = filtered.length > 0 ? "" : "none";

        if (!filtered.length) {
            donationsTable.innerHTML = "";
            return;
        }

        donationsTable.innerHTML = filtered.map(item => `
            <tr>
                <td>
                    <div class="animal-name-info">
                        <strong>${escapeHTML(item.donor)}</strong>
                        <span>Doação #${escapeHTML(item.id)}</span>
                    </div>
                </td>

                <td>${escapeHTML(item.type)}</td>
                <td>${escapeHTML(item.description)}</td>
                <td>${escapeHTML(item.quantity)} ${escapeHTML(item.unit)}</td>
                <td>${formatDate(item.date)}</td>

                <td>
                    <span class="care-status ${item.status === "Recebida" ? "completed" : "pending"}">
                        ${escapeHTML(item.status)}
                    </span>
                </td>

                <td>
                    <div class="action-buttons">
                        <button class="action-button" type="button"
                            data-action="edit-donation" data-id="${escapeHTML(item.id)}"
                            title="Editar doação" aria-label="Editar doação">
                            <i data-lucide="pencil"></i>
                        </button>

                        <button class="action-button delete" type="button"
                            data-action="delete-donation" data-id="${escapeHTML(item.id)}"
                            title="Excluir doação" aria-label="Excluir doação">
                            <i data-lucide="trash-2"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `).join("");

        if (window.lucide) window.lucide.createIcons();
    }

    function openDonationModal(item = null) {
        donationForm.reset();
        document.getElementById("donationFeedback").textContent = "";

        document.getElementById("donationId").value = item?.id ?? "";
        document.getElementById("donationModalTitle").textContent =
            item ? "Editar doação" : "Registrar doação";

        document.getElementById("donorName").value = item?.donor ?? "";
        document.getElementById("donationType").value = item?.type ?? "";
        document.getElementById("donationDescription").value = item?.description ?? "";
        document.getElementById("donationQuantity").value = item?.quantity ?? "";
        document.getElementById("donationUnit").value = item?.unit ?? "";
        document.getElementById("donationDate").value = item?.date ?? getToday();
        document.getElementById("donationStatus").value = item?.status ?? "Recebida";
        document.getElementById("donationNotes").value = item?.notes ?? "";

        donationModal.hidden = false;
        document.body.style.overflow = "hidden";
    }

    function closeDonationModal() {
        donationModal.hidden = true;
        document.body.style.overflow = "";
        donationForm.reset();
    }

    function getDonationFormData() {
        return {
            donor: document.getElementById("donorName").value.trim(),
            type: document.getElementById("donationType").value,
            description: document.getElementById("donationDescription").value.trim(),
            quantity: Number(document.getElementById("donationQuantity").value),
            unit: document.getElementById("donationUnit").value,
            date: document.getElementById("donationDate").value,
            status: document.getElementById("donationStatus").value,
            notes: document.getElementById("donationNotes").value.trim()
        };
    }

    function getDonationApiData(data) {
        return {
            doador_nome: data.donor,
            tipo_doacao: data.type,
            descricao: data.description,
            produto_nome_novo: data.description,
            quantidade: data.quantity,
            unidade: unitToApi(data.unit),
            data: data.date,
            status: data.status === "Pendente" ? "pendente" : "recebida",
            observacao: (data.notes || "").slice(0, 200)
        };
    }

    async function saveDonation(event) {
        event.preventDefault();

        const id = document.getElementById("donationId").value;
        const data = getDonationFormData();
        const button = document.getElementById("saveDonation");
        const feedback = document.getElementById("donationFeedback");

        if (!Number.isFinite(data.quantity) || data.quantity <= 0) {
            feedback.textContent = "Informe uma quantidade maior que zero.";
            return;
        }

        button.disabled = true;
        button.textContent = "Salvando...";
        feedback.textContent = "";

        try {
            if (donationsDemo) {
                if (id) {
                    donations = donations.map(item =>
                        String(item.id) === String(id)
                            ? { ...item, ...data }
                            : item
                    );
                } else {
                    const newId = Math.max(
                        0, ...donations.map(item => Number(item.id) || 0)
                    ) + 1;

                    donations.push({ id: newId, ...data });
                }
            } else {
                const apiData = getDonationApiData(data);

                if (id) {
                    await PetGestaoAPI.put(`/ajudapet/doacoes/${id}/`, apiData);
                } else {
                    await PetGestaoAPI.post("/ajudapet/doacoes/", apiData);
                }

                await loadDonations();
            }

            closeDonationModal();
            renderDonations();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao salvar doação:", error);
            feedback.textContent =
                error.message || "Não foi possível salvar a doação.";
        } finally {
            button.disabled = false;
            button.innerHTML = '<i data-lucide="save"></i> Salvar doação';

            if (window.lucide) window.lucide.createIcons();
        }
    }

    async function deleteDonation(id) {
        const item = donations.find(
            donation => String(donation.id) === String(id)
        );

        if (!item) return;

        if (!window.confirm("Deseja realmente excluir esta doação?")) return;

        try {
            if (donationsDemo) {
                donations = donations.filter(
                    donation => String(donation.id) !== String(id)
                );
            } else {
                await PetGestaoAPI.remove(`/ajudapet/doacoes/${id}/`);
                await loadDonations();
            }

            renderDonations();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao excluir doação:", error);
            window.alert(error.message || "Não foi possível excluir a doação.");
        }
    }

    // ESTOQUE
    function isLowStock(item) {
        return item.quantity <= item.minimum;
    }

    function renderStock() {
        const search = document.getElementById("stockSearch")
            .value.trim().toLowerCase();

        const category = document.getElementById("stockCategoryFilter").value;
        const situation = document.getElementById("stockSituationFilter").value;

        const filtered = stockItems.filter(item => {
            const matchesSearch = item.name.toLowerCase().includes(search);
            const matchesCategory = !category || item.category === category;

            const matchesSituation =
                !situation ||
                (situation === "low" && isLowStock(item)) ||
                (situation === "normal" && !isLowStock(item));

            return matchesSearch && matchesCategory && matchesSituation;
        });

        document.getElementById("stockEmptyState").hidden =
            filtered.length > 0;

        stockTable.style.display = filtered.length > 0 ? "" : "none";

        if (!filtered.length) {
            stockTable.innerHTML = "";
            return;
        }

        stockTable.innerHTML = filtered.map(item => `
            <tr>
                <td>
                    <div class="animal-name-info">
                        <strong>${escapeHTML(item.name)}</strong>
                        <span>Item #${escapeHTML(item.id)}</span>
                    </div>
                </td>

                <td>${escapeHTML(item.category)}</td>

                <td>
                    <span class="stock-quantity">
                        ${escapeHTML(item.quantity)}
                    </span>
                </td>

                <td>${escapeHTML(item.unit)}</td>
                <td>${escapeHTML(item.minimum)} ${escapeHTML(item.unit)}</td>

                <td>
                    <span class="stock-badge ${isLowStock(item) ? "low" : "normal"}">
                        <i data-lucide="${isLowStock(item) ? "alert-triangle" : "check-circle"}"></i>
                        ${isLowStock(item) ? "Estoque baixo" : "Normal"}
                    </span>
                </td>

                <td>
                    <div class="action-buttons">
                        <button class="action-button" type="button"
                            data-action="edit-stock" data-id="${escapeHTML(item.id)}"
                            title="Editar item" aria-label="Editar item">
                            <i data-lucide="pencil"></i>
                        </button>

                        <button class="action-button delete" type="button"
                            data-action="delete-stock" data-id="${escapeHTML(item.id)}"
                            title="Excluir item" aria-label="Excluir item">
                            <i data-lucide="trash-2"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `).join("");

        if (window.lucide) window.lucide.createIcons();
    }

    function openStockModal(item = null) {
        stockForm.reset();
        document.getElementById("stockFeedback").textContent = "";

        document.getElementById("stockId").value = item?.id ?? "";
        document.getElementById("stockModalTitle").textContent =
            item ? "Editar item" : "Cadastrar item";

        document.getElementById("stockName").value = item?.name ?? "";
        document.getElementById("stockCategory").value = item?.category ?? "";
        document.getElementById("stockUnit").value = item?.unit ?? "";
        document.getElementById("stockQuantity").value = item?.quantity ?? "";
        document.getElementById("stockMinimum").value = item?.minimum ?? "";
        document.getElementById("stockNotes").value = item?.notes ?? "";

        stockModal.hidden = false;
        document.body.style.overflow = "hidden";
    }

    function closeStockModal() {
        stockModal.hidden = true;
        document.body.style.overflow = "";
        stockForm.reset();
    }

    function getStockFormData() {
        return {
            name: document.getElementById("stockName").value.trim(),
            category: document.getElementById("stockCategory").value,
            unit: document.getElementById("stockUnit").value,
            quantity: Number(document.getElementById("stockQuantity").value),
            minimum: Number(document.getElementById("stockMinimum").value),
            notes: document.getElementById("stockNotes").value.trim()
        };
    }

    function getStockApiData(data) {
        return {
            nome: data.name,
            categoria: data.category,
            unidade: unitToApi(data.unit),
            quantidade: data.quantity,
            estoque_minimo: data.minimum,
            observacoes: data.notes
        };
    }

    async function saveStock(event) {
        event.preventDefault();

        const id = document.getElementById("stockId").value;
        const data = getStockFormData();
        const button = document.getElementById("saveStock");
        const feedback = document.getElementById("stockFeedback");

        if (
            !Number.isFinite(data.quantity) ||
            !Number.isFinite(data.minimum) ||
            data.quantity < 0 ||
            data.minimum < 0
        ) {
            feedback.textContent = "Informe quantidades válidas, iguais ou maiores que zero.";
            return;
        }

        button.disabled = true;
        button.textContent = "Salvando...";
        feedback.textContent = "";

        try {
            if (stockDemo) {
                if (id) {
                    stockItems = stockItems.map(item =>
                        String(item.id) === String(id)
                            ? { ...item, ...data }
                            : item
                    );
                } else {
                    const newId = Math.max(
                        0, ...stockItems.map(item => Number(item.id) || 0)
                    ) + 1;

                    stockItems.push({ id: newId, ...data });
                }
            } else {
                const apiData = getStockApiData(data);

                if (id) {
                    await PetGestaoAPI.put(`/ajudapet/estoque/${id}/`, apiData);
                } else {
                    await PetGestaoAPI.post("/ajudapet/estoque/", apiData);
                }

                await loadStock();
            }

            closeStockModal();
            renderStock();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao salvar item:", error);
            feedback.textContent =
                error.message || "Não foi possível salvar o item.";
        } finally {
            button.disabled = false;
            button.innerHTML = '<i data-lucide="save"></i> Salvar item';

            if (window.lucide) window.lucide.createIcons();
        }
    }

    async function deleteStock(id) {
        const item = stockItems.find(
            product => String(product.id) === String(id)
        );

        if (!item) return;

        if (!window.confirm(`Deseja realmente excluir "${item.name}" do estoque?`)) {
            return;
        }

        try {
            if (stockDemo) {
                stockItems = stockItems.filter(
                    product => String(product.id) !== String(id)
                );
            } else {
                await PetGestaoAPI.remove(`/ajudapet/estoque/${id}/`);
                await loadStock();
            }

            renderStock();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao excluir item:", error);
            window.alert(error.message || "Não foi possível excluir o item.");
        }
    }

    // EVENTOS DOS FILTROS
    document.getElementById("donationSearch")
        .addEventListener("input", renderDonations);

    document.getElementById("donationTypeFilter")
        .addEventListener("change", renderDonations);

    document.getElementById("donationStatusFilter")
        .addEventListener("change", renderDonations);

    document.getElementById("stockSearch")
        .addEventListener("input", renderStock);

    document.getElementById("stockCategoryFilter")
        .addEventListener("change", renderStock);

    document.getElementById("stockSituationFilter")
        .addEventListener("change", renderStock);

    // EVENTOS DOS MODAIS DE DOAÇÃO
    document.getElementById("openDonationModal")
        .addEventListener("click", () => openDonationModal());

    document.getElementById("closeDonationModal")
        .addEventListener("click", closeDonationModal);

    document.getElementById("cancelDonation")
        .addEventListener("click", closeDonationModal);

    donationModal.addEventListener("click", event => {
        if (event.target === donationModal) closeDonationModal();
    });

    donationForm.addEventListener("submit", saveDonation);

    // EVENTOS DOS MODAIS DE ESTOQUE
    document.getElementById("openStockModal")
        .addEventListener("click", () => openStockModal());

    document.getElementById("closeStockModal")
        .addEventListener("click", closeStockModal);

    document.getElementById("cancelStock")
        .addEventListener("click", closeStockModal);

    stockModal.addEventListener("click", event => {
        if (event.target === stockModal) closeStockModal();
    });

    stockForm.addEventListener("submit", saveStock);

    // FECHAR MODAIS COM ESC
    document.addEventListener("keydown", event => {
        if (event.key === "Escape") {
            if (!donationModal.hidden) closeDonationModal();
            if (!stockModal.hidden) closeStockModal();
        }
    });

    // AÇÕES DA TABELA DE DOAÇÕES
    donationsTable.addEventListener("click", event => {
        const button = event.target.closest("button[data-action]");
        if (!button) return;

        const id = button.dataset.id;

        if (button.dataset.action === "edit-donation") {
            const item = donations.find(
                donation => String(donation.id) === String(id)
            );

            if (item) openDonationModal(item);
        }

        if (button.dataset.action === "delete-donation") {
            deleteDonation(id);
        }
    });

    // AÇÕES DA TABELA DE ESTOQUE
    stockTable.addEventListener("click", event => {
        const button = event.target.closest("button[data-action]");
        if (!button) return;

        const id = button.dataset.id;

        if (button.dataset.action === "edit-stock") {
            const item = stockItems.find(
                product => String(product.id) === String(id)
            );

            if (item) openStockModal(item);
        }

        if (button.dataset.action === "delete-stock") {
            deleteStock(id);
        }
    });

    // PESQUISA GLOBAL
    const globalSearch = document.getElementById("globalSearch");

    if (globalSearch) {
        globalSearch.addEventListener("input", () => {
            const activeTab = document.querySelector(".help-tab.active");

            if (activeTab?.id === "stockTab") {
                document.getElementById("stockSearch").value = globalSearch.value;
                renderStock();
            } else {
                document.getElementById("donationSearch").value = globalSearch.value;
                renderDonations();
            }
        });
    }

    // INICIALIZAÇÃO
    async function initialize() {
        await Promise.all([
            loadDonations(),
            loadStock()
        ]);

        switchTab("donations");
    }

    initialize();

});