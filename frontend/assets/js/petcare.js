/* ========================================
   PETGESTÃO - MÓDULO PETCARE
======================================== */

document.addEventListener("DOMContentLoaded", () => {
    const tableBody = document.getElementById("careTableBody");
    const careForm = document.getElementById("careForm");
    const careModal = document.getElementById("careModal");
    const careFeedback = document.getElementById("careFeedback");
    const animalSelect = document.getElementById("careAnimal");

    let careRecords = [];
    let animals = [];
    let usingDemoData = false;

    // Dados demonstrativos dos animais.
    const demoAnimals = [
        { id: 1, name: "Mel" },
        { id: 2, name: "Thor" },
        { id: 3, name: "Luna" },
        { id: 4, name: "Simba" },
        { id: 5, name: "Bob" }
    ];

    // Data atual no formato AAAA-MM-DD.
    function today() {
        const date = new Date();
        const localDate = new Date(
            date.getTime() - date.getTimezoneOffset() * 60000
        );

        return localDate.toISOString().split("T")[0];
    }

    function addDays(days) {
        const date = new Date();
        date.setDate(date.getDate() + days);

        const localDate = new Date(
            date.getTime() - date.getTimezoneOffset() * 60000
        );

        return localDate.toISOString().split("T")[0];
    }

    // Dados demonstrativos dos cuidados.
    const demoCareRecords = [
        {
            id: 1,
            animalId: 1,
            animalName: "Mel",
            type: "Vacina",
            date: today(),
            nextDate: addDays(20),
            professional: "Dra. Camila",
            status: "Concluído",
            description: "Vacina antirrábica aplicada."
        },
        {
            id: 2,
            animalId: 2,
            animalName: "Thor",
            type: "Consulta",
            date: today(),
            nextDate: addDays(3),
            professional: "Dr. Roberto",
            status: "Pendente",
            description: "Avaliação veterinária."
        },
        {
            id: 3,
            animalId: 3,
            animalName: "Luna",
            type: "Medicamento",
            date: addDays(-2),
            nextDate: addDays(5),
            professional: "Dra. Camila",
            status: "Pendente",
            description: "Acompanhamento de medicação."
        },
        {
            id: 4,
            animalId: 4,
            animalName: "Simba",
            type: "Retorno",
            date: addDays(-5),
            nextDate: addDays(2),
            professional: "Dr. Roberto",
            status: "Pendente",
            description: "Retorno para avaliação."
        },
        {
            id: 5,
            animalId: 5,
            animalName: "Bob",
            type: "Consulta",
            date: addDays(-10),
            nextDate: "",
            professional: "Dra. Camila",
            status: "Concluído",
            description: "Consulta de rotina."
        }
    ];

    // Protege os textos exibidos na página.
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

    // Formata a data para o padrão brasileiro.
    function formatDate(value) {
        if (!value) return "Não informado";

        const parts = value.split("-");

        if (parts.length !== 3) return value;

        return `${parts[2]}/${parts[1]}/${parts[0]}`;
    }

    // Conversão entre os valores do front e os da API.
    const TYPE_API_TO_UI = {
        vacina: "Vacina",
        consulta: "Consulta",
        medicamento: "Medicamento",
        retorno: "Retorno"
    };

    function typeToApi(value) {
        const text = String(value ?? "").trim().toLowerCase()
            .normalize("NFD").replace(/[\u0300-\u036f]/g, "");
        return TYPE_API_TO_UI[text] ? text : "consulta";
    }

    // Normaliza os dados vindos da API.
    function normalizeCare(record) {
        return {
            id: record.id,
            animalId: record.animal,
            animalName: record.animal_nome ?? "",
            type: TYPE_API_TO_UI[record.tipo] ?? "Consulta",
            date: record.data ?? "",
            nextDate: record.data_retorno ?? "",
            professional: record.responsavel ?? "",
            status: record.status === "concluido" ? "Concluído" : "Pendente",
            description: record.observacoes || record.descricao || ""
        };
    }

    // Carrega a lista de animais para o formulário.
    async function loadAnimals() {
        try {
            if (typeof PetGestaoAPI === "undefined") {
                throw new Error("API indisponível.");
            }

            const response = await PetGestaoAPI.get("/animais/");
            const records = Array.isArray(response)
                ? response
                : (response.results ?? response.data ?? []);

            animals = records.map(animal => ({
                id: animal.id,
                name: animal.name ?? animal.nome ?? ""
            }));
        } catch (error) {
            console.warn("Usando lista demonstrativa de animais.", error);
            animals = demoAnimals.map(animal => ({ ...animal }));
        }

        renderAnimalOptions();
    }

    function renderAnimalOptions(selectedId = "") {
        animalSelect.innerHTML = `
            <option value="">Selecione o animal</option>
            ${animals.map(animal => `
                <option value="${escapeHTML(animal.id)}"
                    ${String(animal.id) === String(selectedId) ? "selected" : ""}>
                    ${escapeHTML(animal.name)}
                </option>
            `).join("")}
        `;
    }

    // Carrega os registros de cuidados.
    async function loadCareRecords() {
        tableBody.innerHTML = `
            <tr>
                <td colspan="7" class="loading-cell">Carregando registros...</td>
            </tr>
        `;

        try {
            if (typeof PetGestaoAPI === "undefined") {
                throw new Error("API indisponível.");
            }

            const response = await PetGestaoAPI.get("/petcare/");
            const records = Array.isArray(response)
                ? response
                : (response.results ?? response.data ?? []);

            careRecords = records.map(normalizeCare);
            usingDemoData = false;

            document.getElementById("careDataNotice").hidden = true;

        } catch (error) {
            console.warn("Não foi possível carregar o PetCare. Usando dados demonstrativos.", error);

            careRecords = demoCareRecords.map(record => ({ ...record }));
            usingDemoData = true;

            document.getElementById("careDataNotice").hidden = false;
        }

        renderCareRecords();
        updateStatistics();
        renderUpcomingCare();
    }

    // Atualiza os indicadores.
    function updateStatistics() {
        document.getElementById("statTotal").textContent = careRecords.length;

        document.getElementById("statPending").textContent =
            careRecords.filter(record => record.status === "Pendente").length;

        document.getElementById("statVaccines").textContent =
            careRecords.filter(record => record.type === "Vacina").length;

        document.getElementById("statReturns").textContent =
            careRecords.filter(record =>
                record.type === "Retorno" &&
                record.nextDate &&
                record.status === "Pendente"
            ).length;
    }

    // Ícones de acordo com o tipo de cuidado.
    function getCareIcon(type) {
        const icons = {
            "Consulta": "stethoscope",
            "Vacina": "syringe",
            "Medicamento": "pill",
            "Retorno": "calendar-clock"
        };

        return icons[type] || "heart-pulse";
    }

    // Exibe os registros na tabela.
    function renderCareRecords() {
        const search = document.getElementById("careSearch")
            .value.trim().toLowerCase();

        const type = document.getElementById("typeFilter").value;
        const status = document.getElementById("careStatusFilter").value;

        const filtered = careRecords.filter(record => {
            const matchesSearch =
                record.animalName.toLowerCase().includes(search) ||
                record.description.toLowerCase().includes(search) ||
                record.professional.toLowerCase().includes(search);

            return matchesSearch &&
                (!type || record.type === type) &&
                (!status || record.status === status);
        });

        document.getElementById("resultCount").textContent =
            `${filtered.length} ${filtered.length === 1 ? "registro" : "registros"}`;

        document.getElementById("careEmptyState").hidden = filtered.length > 0;
        tableBody.style.display = filtered.length > 0 ? "" : "none";

        if (!filtered.length) {
            tableBody.innerHTML = "";
            return;
        }

        tableBody.innerHTML = filtered.map(record => `
            <tr>
                <td>
                    <div class="animal-name-cell">
                        <div class="animal-avatar">
                            <i data-lucide="paw-print"></i>
                        </div>
                        <div class="animal-name-info">
                            <strong>${escapeHTML(record.animalName)}</strong>
                            <span>Registro #${escapeHTML(record.id)}</span>
                        </div>
                    </div>
                </td>

                <td>
                    <span class="care-type">
                        <i data-lucide="${getCareIcon(record.type)}"></i>
                        ${escapeHTML(record.type)}
                    </span>
                </td>

                <td>${formatDate(record.date)}</td>
                <td>${formatDate(record.nextDate)}</td>
                <td>${escapeHTML(record.professional || "Não informado")}</td>

                <td>
                    <span class="care-status ${record.status === "Concluído" ? "completed" : "pending"}">
                        ${escapeHTML(record.status)}
                    </span>
                </td>

                <td>
                    <div class="action-buttons">
                        <button class="action-button" type="button"
                            data-action="edit" data-id="${escapeHTML(record.id)}"
                            title="Editar registro" aria-label="Editar registro">
                            <i data-lucide="pencil"></i>
                        </button>

                        <button class="action-button delete" type="button"
                            data-action="delete" data-id="${escapeHTML(record.id)}"
                            title="Excluir registro" aria-label="Excluir registro">
                            <i data-lucide="trash-2"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `).join("");

        if (window.lucide) {
            window.lucide.createIcons();
        }
    }

    // Exibe os próximos cuidados pendentes.
    function renderUpcomingCare() {
        const container = document.getElementById("upcomingCareList");

        const upcoming = careRecords
            .filter(record =>
                record.status === "Pendente" &&
                record.nextDate
            )
            .sort((a, b) => a.nextDate.localeCompare(b.nextDate))
            .slice(0, 3);

        if (!upcoming.length) {
            container.innerHTML = `
                <p class="care-empty-message">Nenhum próximo cuidado pendente registrado.</p>
            `;
            return;
        }

        container.innerHTML = upcoming.map(record => `
            <article class="upcoming-care-item">
                <i data-lucide="${getCareIcon(record.type)}"></i>
                <div>
                    <strong>${escapeHTML(record.animalName)} — ${escapeHTML(record.type)}</strong>
                    <span>${escapeHTML(record.description || "Acompanhamento de saúde")}</span>
                    <span class="upcoming-date">${formatDate(record.nextDate)}</span>
                </div>
            </article>
        `).join("");

        if (window.lucide) {
            window.lucide.createIcons();
        }
    }

    // Abre o formulário.
    function openModal(record = null) {
        careForm.reset();
        careFeedback.textContent = "";

        document.getElementById("careId").value = record?.id ?? "";
        document.getElementById("careModalTitle").textContent =
            record ? "Editar cuidado" : "Registrar cuidado";

        renderAnimalOptions(record?.animalId ?? "");

        document.getElementById("careType").value = record?.type ?? "";
        document.getElementById("careDate").value = record?.date ?? today();
        document.getElementById("careNextDate").value = record?.nextDate ?? "";
        document.getElementById("careProfessional").value = record?.professional ?? "";
        document.getElementById("careStatus").value = record?.status ?? "Pendente";
        document.getElementById("careDescription").value = record?.description ?? "";

        careModal.hidden = false;
        document.body.style.overflow = "hidden";
    }

    function closeModal() {
        careModal.hidden = true;
        document.body.style.overflow = "";
        careForm.reset();
        careFeedback.textContent = "";
    }

    // Reúne os dados do formulário.
    function getFormData() {
        const animalId = animalSelect.value;
        const selectedAnimal = animals.find(
            animal => String(animal.id) === String(animalId)
        );

        return {
            animal: animalId,
            animalId: animalId,
            animalName: selectedAnimal?.name ?? "",
            type: document.getElementById("careType").value,
            date: document.getElementById("careDate").value,
            nextDate: document.getElementById("careNextDate").value,
            professional: document.getElementById("careProfessional").value.trim(),
            status: document.getElementById("careStatus").value,
            description: document.getElementById("careDescription").value.trim()
        };
    }

    // Converte os nomes dos campos do front para os da API.
    function getApiData(data) {
        const tipo = typeToApi(data.type);
        const texto = data.description || "";

        return {
            animal: Number(data.animal),
            tipo: tipo,
            descricao: texto.slice(0, 150) || TYPE_API_TO_UI[tipo],
            data: data.date,
            data_retorno: data.nextDate || null,
            responsavel: data.professional,
            status: data.status === "Concluído" ? "concluido" : "pendente",
            observacoes: texto
        };
    }

    // Salva ou atualiza o registro.
    async function saveCare(event) {
        event.preventDefault();

        const id = document.getElementById("careId").value;
        const data = getFormData();
        const button = document.getElementById("saveCare");

        if (data.nextDate && data.nextDate < data.date) {
            careFeedback.textContent =
                "A data do próximo cuidado não pode ser anterior à data do registro.";
            return;
        }

        button.disabled = true;
        button.textContent = "Salvando...";
        careFeedback.textContent = "";

        try {
            if (usingDemoData) {
                if (id) {
                    careRecords = careRecords.map(record =>
                        String(record.id) === String(id)
                            ? { ...record, ...data }
                            : record
                    );
                } else {
                    const newId = Math.max(
                        0,
                        ...careRecords.map(record => Number(record.id) || 0)
                    ) + 1;

                    careRecords.push({ id: newId, ...data });
                }
            } else {
                const apiData = getApiData(data);

                if (id) {
                    await PetGestaoAPI.put(`/petcare/${id}/`, apiData);
                } else {
                    await PetGestaoAPI.post("/petcare/", apiData);
                }

                await loadCareRecords();
            }

            closeModal();
            renderCareRecords();
            updateStatistics();
            renderUpcomingCare();

        } catch (error) {
            console.error("Erro ao salvar cuidado:", error);
            careFeedback.textContent =
                error.message || "Não foi possível salvar o registro.";
        } finally {
            button.disabled = false;
            button.innerHTML = '<i data-lucide="save"></i> Salvar registro';

            if (window.lucide) {
                window.lucide.createIcons();
            }
        }
    }

    // Edita um registro.
    function editCare(id) {
        const record = careRecords.find(
            item => String(item.id) === String(id)
        );

        if (record) openModal(record);
    }

    // Exclui um registro.
    async function deleteCare(id) {
        const record = careRecords.find(
            item => String(item.id) === String(id)
        );

        if (!record) return;

        if (!window.confirm("Deseja realmente excluir este registro?")) {
            return;
        }

        try {
            if (usingDemoData) {
                careRecords = careRecords.filter(
                    item => String(item.id) !== String(id)
                );
            } else {
                await PetGestaoAPI.remove(`/petcare/${id}/`);
                await loadCareRecords();
            }

            renderCareRecords();
            updateStatistics();
            renderUpcomingCare();

        } catch (error) {
            console.error("Erro ao excluir registro:", error);
            window.alert(error.message || "Não foi possível excluir o registro.");
        }
    }

    // Eventos dos filtros.
    document.getElementById("careSearch")
        .addEventListener("input", renderCareRecords);

    document.getElementById("typeFilter")
        .addEventListener("change", renderCareRecords);

    document.getElementById("careStatusFilter")
        .addEventListener("change", renderCareRecords);

    // Eventos do modal.
    document.getElementById("openCareModal")
        .addEventListener("click", () => openModal());

    document.getElementById("closeCareModal")
        .addEventListener("click", closeModal);

    document.getElementById("cancelCare")
        .addEventListener("click", closeModal);

    careModal.addEventListener("click", event => {
        if (event.target === careModal) {
            closeModal();
        }
    });

    document.addEventListener("keydown", event => {
        if (event.key === "Escape" && !careModal.hidden) {
            closeModal();
        }
    });

    // Ações da tabela.
    tableBody.addEventListener("click", event => {
        const button = event.target.closest("button[data-action]");

        if (!button) return;

        if (button.dataset.action === "edit") {
            editCare(button.dataset.id);
        }

        if (button.dataset.action === "delete") {
            deleteCare(button.dataset.id);
        }
    });

    // Envio do formulário.
    careForm.addEventListener("submit", saveCare);

    // Pesquisa global.
    const globalSearch = document.getElementById("globalSearch");

    if (globalSearch) {
        globalSearch.addEventListener("input", () => {
            document.getElementById("careSearch").value = globalSearch.value;
            renderCareRecords();
        });
    }

    // Inicialização.
    async function initialize() {
        await loadAnimals();
        await loadCareRecords();
    }

    initialize();
});