/* ========================================
   PETGESTÃO - MÓDULO VOLUNTPET
======================================== */

document.addEventListener("DOMContentLoaded", () => {

    const tableBody = document.getElementById("volunteersTableBody");
    const modal = document.getElementById("volunteerModal");
    const form = document.getElementById("volunteerForm");

    let volunteers = [];
    let usingDemo = false;

    // DADOS DEMONSTRATIVOS
    const demoVolunteers = [
        {
            id: 1,
            name: "Mariana Oliveira",
            email: "mariana@email.com",
            phone: "(61) 99999-1111",
            area: "Cuidados com animais",
            skills: "Experiência com cães e gatos.",
            availability: ["Segunda-feira", "Quarta-feira", "Sábado"],
            period: "Manhã",
            status: "Ativo",
            date: getToday(),
            notes: ""
        },
        {
            id: 2,
            name: "Lucas Santos",
            email: "lucas@email.com",
            phone: "(61) 99999-2222",
            area: "Resgate",
            skills: "Apoio em resgates e transporte.",
            availability: ["Sexta-feira", "Sábado"],
            period: "Tarde",
            status: "Ativo",
            date: getToday(),
            notes: ""
        },
        {
            id: 3,
            name: "Ana Costa",
            email: "ana@email.com",
            phone: "(61) 99999-3333",
            area: "Divulgação",
            skills: "Fotografia e redes sociais.",
            availability: ["Terça-feira", "Quinta-feira"],
            period: "Noite",
            status: "Ativo",
            date: getToday(),
            notes: ""
        },
        {
            id: 4,
            name: "Pedro Almeida",
            email: "pedro@email.com",
            phone: "(61) 99999-4444",
            area: "Eventos",
            skills: "Organização de campanhas.",
            availability: ["Domingo"],
            period: "Flexível",
            status: "Inativo",
            date: getToday(),
            notes: ""
        },
        {
            id: 5,
            name: "Beatriz Lima",
            email: "beatriz@email.com",
            phone: "(61) 99999-5555",
            area: "Administrativo",
            skills: "Organização de documentos.",
            availability: ["Segunda-feira", "Terça-feira"],
            period: "Tarde",
            status: "Ativo",
            date: getToday(),
            notes: ""
        }
    ];

    function getToday() {
        const date = new Date();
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

    function escapeHTML(value) {
        return String(value ?? "").replace(/[&<>"']/g, character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[character]);
    }

    function normalizeVolunteer(item) {
        return {
            id: item.id,
            name: item.nome ?? "",
            email: item.email ?? "",
            phone: item.telefone ?? "",
            area: item.area || "Outros",
            skills: item.habilidades ?? "",
            availability: (item.disponibilidade || "")
                .split(",")
                .map(dia => dia.trim())
                .filter(Boolean),
            period: item.periodo || "Flexível",
            status: item.ativo === false ? "Inativo" : "Ativo",
            date: (item.criado_em || "").slice(0, 10),
            notes: item.observacoes ?? ""
        };
    }

    function updateNotice() {
        document.getElementById("volunteerDataNotice").hidden = !usingDemo;
    }

    // CARREGAR VOLUNTÁRIOS
    async function loadVolunteers() {
        tableBody.innerHTML = `
            <tr>
                <td colspan="7" class="loading-cell">Carregando voluntários...</td>
            </tr>
        `;

        try {
            if (typeof PetGestaoAPI === "undefined") {
                throw new Error("API indisponível.");
            }

            const response = await PetGestaoAPI.get("/voluntpet/");

            const records = Array.isArray(response)
                ? response
                : (response.results ?? response.data ?? []);

            volunteers = records.map(normalizeVolunteer);
            usingDemo = false;

        } catch (error) {
            console.warn("Utilizando dados demonstrativos.", error);

            volunteers = demoVolunteers.map(item => ({
                ...item,
                availability: [...item.availability]
            }));

            usingDemo = true;
        }

        renderVolunteers();
        updateStatistics();
        updateNotice();
    }

    // INDICADORES
    function updateStatistics() {
        const active = volunteers.filter(
            item => item.status === "Ativo"
        ).length;

        const inactive = volunteers.filter(
            item => item.status === "Inativo"
        ).length;

        const areas = new Set(
            volunteers.map(item => item.area)
        ).size;

        document.getElementById("statVolunteers").textContent =
            volunteers.length;

        document.getElementById("statActive").textContent = active;
        document.getElementById("statInactive").textContent = inactive;
        document.getElementById("statAreas").textContent = areas;
    }

    // LISTAGEM E FILTROS
    function renderVolunteers() {
        const search = document.getElementById("volunteerSearch")
            .value.trim().toLowerCase();

        const area = document.getElementById("areaFilter").value;
        const status = document.getElementById("statusFilter").value;

        const filtered = volunteers.filter(item => {
            const matchesSearch =
                item.name.toLowerCase().includes(search) ||
                item.email.toLowerCase().includes(search) ||
                item.phone.toLowerCase().includes(search);

            return matchesSearch &&
                (!area || item.area === area) &&
                (!status || item.status === status);
        });

        document.getElementById("volunteersEmptyState").hidden =
            filtered.length > 0;

        tableBody.style.display = filtered.length ? "" : "none";

        if (!filtered.length) {
            tableBody.innerHTML = "";
            return;
        }

        tableBody.innerHTML = filtered.map(item => `
            <tr>
                <td>
                    <div class="volunteer-name">
                        <strong>${escapeHTML(item.name)}</strong>
                        <span>Voluntário #${escapeHTML(item.id)}</span>
                    </div>
                </td>

                <td>
                    <div class="volunteer-contact">
                        <span>${escapeHTML(item.email)}</span>
                        <span>${escapeHTML(item.phone)}</span>
                    </div>
                </td>

                <td>
                    <span class="volunteer-area">
                        ${escapeHTML(item.area)}
                    </span>
                </td>

                <td>
                    <div class="volunteer-availability">
                        ${escapeHTML(item.availability.join(", ") || "Não informada")}
                        <br>
                        <strong>${escapeHTML(item.period)}</strong>
                    </div>
                </td>

                <td>${formatDate(item.date)}</td>

                <td>
                    <span class="volunteer-status ${item.status === "Ativo" ? "active" : "inactive"}">
                        ${escapeHTML(item.status)}
                    </span>
                </td>

                <td>
                    <div class="action-buttons">
                        <button class="action-button" type="button"
                            data-action="edit" data-id="${escapeHTML(item.id)}"
                            title="Editar" aria-label="Editar voluntário">
                            <i data-lucide="pencil"></i>
                        </button>

                        <button class="action-button delete" type="button"
                            data-action="delete" data-id="${escapeHTML(item.id)}"
                            title="Excluir" aria-label="Excluir voluntário">
                            <i data-lucide="trash-2"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `).join("");

        if (window.lucide) window.lucide.createIcons();
    }

    // MODAL
    function openModal(item = null) {
        form.reset();

        document.getElementById("volunteerFeedback").textContent = "";

        document.getElementById("volunteerId").value = item?.id ?? "";

        document.getElementById("volunteerModalTitle").textContent =
            item ? "Editar voluntário" : "Cadastrar voluntário";

        document.getElementById("volunteerName").value = item?.name ?? "";
        document.getElementById("volunteerEmail").value = item?.email ?? "";
        document.getElementById("volunteerPhone").value = item?.phone ?? "";
        document.getElementById("volunteerArea").value = item?.area ?? "";
        document.getElementById("volunteerSkills").value = item?.skills ?? "";
        document.getElementById("volunteerPeriod").value = item?.period ?? "";
        document.getElementById("volunteerStatus").value = item?.status ?? "Ativo";
        document.getElementById("volunteerNotes").value = item?.notes ?? "";

        document.querySelectorAll('input[name="availability"]').forEach(input => {
            input.checked = item?.availability?.includes(input.value) ?? false;
        });

        modal.hidden = false;
        document.body.style.overflow = "hidden";
    }

    function closeModal() {
        modal.hidden = true;
        document.body.style.overflow = "";
        form.reset();
    }

    // CAPTURAR DADOS DO FORMULÁRIO
    function getFormData() {
        const availability = Array.from(
            document.querySelectorAll('input[name="availability"]:checked')
        ).map(input => input.value);

        return {
            name: document.getElementById("volunteerName").value.trim(),
            email: document.getElementById("volunteerEmail").value.trim(),
            phone: document.getElementById("volunteerPhone").value.trim(),
            area: document.getElementById("volunteerArea").value,
            skills: document.getElementById("volunteerSkills").value.trim(),
            availability,
            period: document.getElementById("volunteerPeriod").value,
            status: document.getElementById("volunteerStatus").value,
            notes: document.getElementById("volunteerNotes").value.trim()
        };
    }

    function getApiData(data) {
        return {
            nome: data.name,
            email: data.email,
            telefone: data.phone,
            area: data.area,
            habilidades: data.skills,
            disponibilidade: data.availability.join(", "),
            periodo: data.period,
            ativo: data.status !== "Inativo",
            observacoes: data.notes
        };
    }

    // SALVAR
    async function saveVolunteer(event) {
        event.preventDefault();

        const id = document.getElementById("volunteerId").value;
        const data = getFormData();

        const button = document.getElementById("saveVolunteer");
        const feedback = document.getElementById("volunteerFeedback");

        if (data.availability.length === 0) {
            feedback.textContent = "Selecione pelo menos um dia de disponibilidade.";
            return;
        }

        button.disabled = true;
        button.textContent = "Salvando...";
        feedback.textContent = "";

        try {
            if (usingDemo) {
                if (id) {
                    volunteers = volunteers.map(item =>
                        String(item.id) === String(id)
                            ? { ...item, ...data }
                            : item
                    );
                } else {
                    const newId = Math.max(
                        0, ...volunteers.map(item => Number(item.id) || 0)
                    ) + 1;

                    volunteers.push({
                        id: newId,
                        ...data,
                        date: getToday()
                    });
                }
            } else {
                const apiData = getApiData(data);

                if (id) {
                    await PetGestaoAPI.put(`/voluntpet/${id}/`, apiData);
                } else {
                    await PetGestaoAPI.post("/voluntpet/", apiData);
                }

                await loadVolunteers();
            }

            closeModal();
            renderVolunteers();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao salvar voluntário:", error);
            feedback.textContent =
                error.message || "Não foi possível salvar o cadastro.";
        } finally {
            button.disabled = false;
            button.innerHTML = '<i data-lucide="save"></i> Salvar voluntário';

            if (window.lucide) window.lucide.createIcons();
        }
    }

    // EXCLUIR
    async function deleteVolunteer(id) {
        const volunteer = volunteers.find(
            item => String(item.id) === String(id)
        );

        if (!volunteer) return;

        if (!confirm(`Deseja realmente excluir o cadastro de ${volunteer.name}?`)) {
            return;
        }

        try {
            if (usingDemo) {
                volunteers = volunteers.filter(
                    item => String(item.id) !== String(id)
                );
            } else {
                await PetGestaoAPI.remove(`/voluntpet/${id}/`);
                await loadVolunteers();
            }

            renderVolunteers();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao excluir voluntário:", error);
            alert(error.message || "Não foi possível excluir o voluntário.");
        }
    }

    // EVENTOS
    document.getElementById("openVolunteerModal")
        .addEventListener("click", () => openModal());

    document.getElementById("closeVolunteerModal")
        .addEventListener("click", closeModal);

    document.getElementById("cancelVolunteer")
        .addEventListener("click", closeModal);

    modal.addEventListener("click", event => {
        if (event.target === modal) closeModal();
    });

    form.addEventListener("submit", saveVolunteer);

    tableBody.addEventListener("click", event => {
        const button = event.target.closest("button[data-action]");
        if (!button) return;

        const id = button.dataset.id;

        if (button.dataset.action === "edit") {
            const item = volunteers.find(
                volunteer => String(volunteer.id) === String(id)
            );

            if (item) openModal(item);
        }

        if (button.dataset.action === "delete") {
            deleteVolunteer(id);
        }
    });

    document.getElementById("volunteerSearch")
        .addEventListener("input", renderVolunteers);

    document.getElementById("areaFilter")
        .addEventListener("change", renderVolunteers);

    document.getElementById("statusFilter")
        .addEventListener("change", renderVolunteers);

    document.addEventListener("keydown", event => {
        if (event.key === "Escape" && !modal.hidden) {
            closeModal();
        }
    });

    // PESQUISA GLOBAL
    const globalSearch = document.getElementById("globalSearch");

    if (globalSearch) {
        globalSearch.addEventListener("input", () => {
            document.getElementById("volunteerSearch").value =
                globalSearch.value;

            renderVolunteers();
        });
    }

    // INICIALIZAÇÃO
    loadVolunteers();

});