
/* ========================================
   PETGESTÃO - MÓDULO LAR TEMPORÁRIO
======================================== */

document.addEventListener("DOMContentLoaded", () => {

    const homesTable = document.getElementById("homesTableBody");
    const staysTable = document.getElementById("staysTableBody");

    const homeModal = document.getElementById("homeModal");
    const stayModal = document.getElementById("stayModal");

    const homeForm = document.getElementById("homeForm");
    const stayForm = document.getElementById("stayForm");

    let homes = [];
    let stays = [];
    let animals = [];

    let homesDemo = false;
    let staysDemo = false;

    // DADOS DEMONSTRATIVOS
    const demoHomes = [
        {
            id: 1,
            responsible: "Mariana Oliveira",
            phone: "(61) 99999-1111",
            email: "mariana@email.com",
            address: "Asa Norte, Brasília - DF",
            capacity: 3,
            animalType: "Cães e gatos",
            status: "Disponível",
            notes: ""
        },
        {
            id: 2,
            responsible: "Lucas Santos",
            phone: "(61) 99999-2222",
            email: "lucas@email.com",
            address: "Taguatinga, Brasília - DF",
            capacity: 2,
            animalType: "Cães",
            status: "Disponível",
            notes: ""
        },
        {
            id: 3,
            responsible: "Ana Costa",
            phone: "(61) 99999-3333",
            email: "ana@email.com",
            address: "Águas Claras, Brasília - DF",
            capacity: 2,
            animalType: "Gatos",
            status: "Disponível",
            notes: ""
        },
        {
            id: 4,
            responsible: "Pedro Almeida",
            phone: "(61) 99999-4444",
            email: "pedro@email.com",
            address: "Ceilândia, Brasília - DF",
            capacity: 1,
            animalType: "Cães",
            status: "Inativo",
            notes: ""
        }
    ];

    const demoAnimals = [
        { id: 1, name: "Thor", species: "Cão" },
        { id: 2, name: "Luna", species: "Gato" },
        { id: 3, name: "Mel", species: "Cão" },
        { id: 4, name: "Nina", species: "Gato" }
    ];

    const demoStays = [
        {
            id: 1,
            animalId: 1,
            homeId: 1,
            startDate: getToday(),
            expectedDate: getDateDaysAhead(30),
            status: "Ativo",
            notes: ""
        },
        {
            id: 2,
            animalId: 2,
            homeId: 3,
            startDate: getDateDaysAgo(5),
            expectedDate: getDateDaysAhead(20),
            status: "Ativo",
            notes: ""
        }
    ];

    // DATAS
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

    function getDateDaysAhead(days) {
        const date = new Date();
        date.setDate(date.getDate() + days);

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

    // SEGURANÇA PARA EXIBIÇÃO DE TEXTOS
    function escapeHTML(value) {
        return String(value ?? "").replace(/[&<>"']/g, character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[character]);
    }

    // NORMALIZAÇÃO
    function normalizeHome(item) {
        return {
            id: item.id,
            responsible: item.responsible ?? item.responsavel ?? "",
            phone: item.phone ?? item.telefone ?? "",
            email: item.email ?? "",
            address: item.address ?? item.endereco ?? "",
            capacity: Number(item.capacity ?? item.capacidade ?? 0),
            animalType: item.animalType ?? item.tipo_animais ?? "Outros",
            status: item.status ?? "Disponível",
            notes: item.notes ?? item.observacoes ?? ""
        };
    }

    function normalizeStay(item) {
        return {
            id: item.id,
            animalId: item.animalId ?? item.animal_id ?? item.animal?.id,
            homeId: item.homeId ?? item.lar_id ?? item.home?.id,
            startDate: item.startDate ?? item.data_entrada ?? "",
            expectedDate: item.expectedDate ?? item.previsao_saida ?? "",
            status: item.status ?? "Ativo",
            notes: item.notes ?? item.observacoes ?? ""
        };
    }

    function normalizeAnimal(item) {
        return {
            id: item.id,
            name: item.name ?? item.nome ?? "",
            species: item.species ?? item.especie ?? ""
        };
    }

    // CONTROLE DE CAPACIDADE
    function countActiveAnimals(homeId, ignoredStayId = null) {
        return stays.filter(stay =>
            String(stay.homeId) === String(homeId) &&
            stay.status === "Ativo" &&
            String(stay.id) !== String(ignoredStayId)
        ).length;
    }

    function getAvailableSpaces(home) {
        return Math.max(
            0,
            Number(home.capacity) - countActiveAnimals(home.id)
        );
    }

    function getHomeStatus(home) {
        if (home.status === "Inativo") return "Inativo";

        return getAvailableSpaces(home) > 0
            ? "Disponível"
            : "Ocupado";
    }

    // AVISO DE DADOS DEMONSTRATIVOS
    function updateDataNotice() {
        document.getElementById("fosterDataNotice").hidden =
            !homesDemo && !staysDemo;
    }

    // CARREGAR LARES
    async function loadHomes() {
        homesTable.innerHTML = `
            <tr><td colspan="7" class="loading-cell">Carregando lares...</td></tr>
        `;

        try {
            if (typeof PetGestaoAPI === "undefined") {
                throw new Error("API indisponível.");
            }

            const response = await PetGestaoAPI.get("/lares-temporarios/");
            const records = Array.isArray(response)
                ? response
                : (response.results ?? response.data ?? []);

            homes = records.map(normalizeHome);
            homesDemo = false;

        } catch (error) {
            console.warn("Utilizando lares demonstrativos.", error);
            homes = demoHomes.map(item => ({ ...item }));
            homesDemo = true;
        }

        renderHomes();
        updateStatistics();
        updateDataNotice();
    }

    // CARREGAR ANIMAIS
    async function loadAnimals() {
        try {
            if (typeof PetGestaoAPI === "undefined") {
                throw new Error("API indisponível.");
            }

            const response = await PetGestaoAPI.get("/animais/");
            const records = Array.isArray(response)
                ? response
                : (response.results ?? response.data ?? []);

            animals = records.map(normalizeAnimal);

        } catch (error) {
            console.warn("Utilizando animais demonstrativos.", error);
            animals = demoAnimals.map(item => ({ ...item }));
        }
    }

    // CARREGAR ACOLHIMENTOS
    async function loadStays() {
        staysTable.innerHTML = `
            <tr><td colspan="6" class="loading-cell">Carregando acolhimentos...</td></tr>
        `;

        try {
            if (typeof PetGestaoAPI === "undefined") {
                throw new Error("API indisponível.");
            }

            const response = await PetGestaoAPI.get("/acolhimentos/");
            const records = Array.isArray(response)
                ? response
                : (response.results ?? response.data ?? []);

            stays = records.map(normalizeStay);
            staysDemo = false;

        } catch (error) {
            console.warn("Utilizando acolhimentos demonstrativos.", error);
            stays = demoStays.map(item => ({ ...item }));
            staysDemo = true;
        }

        renderStays();
        renderHomes();
        updateStatistics();
        updateDataNotice();
    }

    // INDICADORES
    function updateStatistics() {
        const availableHomes = homes.filter(home =>
            getHomeStatus(home) === "Disponível"
        ).length;

        const activeStays = stays.filter(
            stay => stay.status === "Ativo"
        ).length;

        document.getElementById("statHomes").textContent = homes.length;
        document.getElementById("statAvailable").textContent = availableHomes;
        document.getElementById("statAnimals").textContent = activeStays;
        document.getElementById("statActiveStays").textContent = activeStays;
    }

    // ABAS
    function switchTab(tab) {
        const showHomes = tab === "homes";

        document.getElementById("homesTab").classList.toggle("active", showHomes);
        document.getElementById("staysTab").classList.toggle("active", !showHomes);

        document.getElementById("homesTab").setAttribute(
            "aria-selected", String(showHomes)
        );

        document.getElementById("staysTab").setAttribute(
            "aria-selected", String(!showHomes)
        );

        document.getElementById("homesSection").hidden = !showHomes;
        document.getElementById("staysSection").hidden = showHomes;
    }

    document.getElementById("homesTab").addEventListener(
        "click", () => switchTab("homes")
    );

    document.getElementById("staysTab").addEventListener(
        "click", () => switchTab("stays")
    );

    // RENDERIZAR LARES
    function renderHomes() {
        const search = document.getElementById("homeSearch")
            .value.trim().toLowerCase();

        const status = document.getElementById("homeStatusFilter").value;

        const filtered = homes.filter(home => {
            const matchesSearch =
                home.responsible.toLowerCase().includes(search) ||
                home.address.toLowerCase().includes(search);

            const matchesStatus =
                !status || getHomeStatus(home) === status;

            return matchesSearch && matchesStatus;
        });

        document.getElementById("homesEmptyState").hidden =
            filtered.length > 0;

        homesTable.style.display = filtered.length ? "" : "none";

        if (!filtered.length) {
            homesTable.innerHTML = "";
            return;
        }

        homesTable.innerHTML = filtered.map(home => {
            const available = getAvailableSpaces(home);
            const currentStatus = getHomeStatus(home);

            const statusClass = {
                "Disponível": "available",
                "Ocupado": "occupied",
                "Inativo": "inactive"
            }[currentStatus];

            return `
                <tr>
                    <td>
                        <div class="foster-person">
                            <strong>${escapeHTML(home.responsible)}</strong>
                            <span>Lar #${escapeHTML(home.id)}</span>
                        </div>
                    </td>

                    <td>
                        <div class="foster-contact">
                            <span>${escapeHTML(home.phone)}</span>
                            <span>${escapeHTML(home.email || "Sem e-mail")}</span>
                        </div>
                    </td>

                    <td>${escapeHTML(home.address)}</td>

                    <td>
                        <span class="foster-capacity">
                            ${escapeHTML(home.capacity)} animais
                        </span>
                    </td>

                    <td>
                        <span class="foster-capacity">
                            ${available} vagas
                        </span>
                    </td>

                    <td>
                        <span class="foster-status ${statusClass}">
                            ${currentStatus}
                        </span>
                    </td>

                    <td>
                        <div class="action-buttons">
                            <button class="action-button" type="button"
                                data-action="edit-home" data-id="${escapeHTML(home.id)}"
                                title="Editar lar" aria-label="Editar lar">
                                <i data-lucide="pencil"></i>
                            </button>

                            <button class="action-button delete" type="button"
                                data-action="delete-home" data-id="${escapeHTML(home.id)}"
                                title="Excluir lar" aria-label="Excluir lar">
                                <i data-lucide="trash-2"></i>
                            </button>
                        </div>
                    </td>
                </tr>
            `;
        }).join("");

        if (window.lucide) window.lucide.createIcons();
    }

    // RENDERIZAR ACOLHIMENTOS
    function renderStays() {
        const search = document.getElementById("staySearch")
            .value.trim().toLowerCase();

        const status = document.getElementById("stayStatusFilter").value;

        const filtered = stays.filter(stay => {
            const animal = animals.find(
                item => String(item.id) === String(stay.animalId)
            );

            const home = homes.find(
                item => String(item.id) === String(stay.homeId)
            );

            const animalName = animal?.name ?? "Animal não encontrado";
            const responsible = home?.responsible ?? "Lar não encontrado";

            const matchesSearch =
                animalName.toLowerCase().includes(search) ||
                responsible.toLowerCase().includes(search);

            return matchesSearch && (!status || stay.status === status);
        });

        document.getElementById("staysEmptyState").hidden =
            filtered.length > 0;

        staysTable.style.display = filtered.length ? "" : "none";

        if (!filtered.length) {
            staysTable.innerHTML = "";
            return;
        }

        staysTable.innerHTML = filtered.map(stay => {
            const animal = animals.find(
                item => String(item.id) === String(stay.animalId)
            );

            const home = homes.find(
                item => String(item.id) === String(stay.homeId)
            );

            const statusClass = {
                "Ativo": "active",
                "Finalizado": "finished",
                "Cancelado": "cancelled"
            }[stay.status];

            return `
                <tr>
                    <td>
                        <div class="foster-person">
                            <strong>${escapeHTML(animal?.name ?? "Animal não encontrado")}</strong>
                            <span>${escapeHTML(animal?.species ?? "")}</span>
                        </div>
                    </td>

                    <td>${escapeHTML(home?.responsible ?? "Lar não encontrado")}</td>
                    <td>${formatDate(stay.startDate)}</td>
                    <td>${formatDate(stay.expectedDate)}</td>

                    <td>
                        <span class="foster-status ${statusClass}">
                            ${escapeHTML(stay.status)}
                        </span>
                    </td>

                    <td>
                        <div class="action-buttons">
                            <button class="action-button" type="button"
                                data-action="edit-stay" data-id="${escapeHTML(stay.id)}"
                                title="Editar acolhimento" aria-label="Editar acolhimento">
                                <i data-lucide="pencil"></i>
                            </button>

                            <button class="action-button delete" type="button"
                                data-action="delete-stay" data-id="${escapeHTML(stay.id)}"
                                title="Excluir acolhimento" aria-label="Excluir acolhimento">
                                <i data-lucide="trash-2"></i>
                            </button>
                        </div>
                    </td>
                </tr>
            `;
        }).join("");

        if (window.lucide) window.lucide.createIcons();
    }

    // PREENCHER LISTAS DOS MODAIS
    function populateSelects() {
        const animalSelect = document.getElementById("stayAnimal");
        const homeSelect = document.getElementById("stayHome");

        animalSelect.innerHTML = `
            <option value="">Selecione o animal</option>
            ${animals.map(animal => `
                <option value="${escapeHTML(animal.id)}">
                    ${escapeHTML(animal.name)}
                </option>
            `).join("")}
        `;

        homeSelect.innerHTML = `
            <option value="">Selecione o lar</option>
            ${homes.filter(home =>
                home.status !== "Inativo"
            ).map(home => `
                <option value="${escapeHTML(home.id)}">
                    ${escapeHTML(home.responsible)} - ${getAvailableSpaces(home)} vaga(s)
                </option>
            `).join("")}
        `;
    }

    // MODAL LAR
    function openHomeModal(home = null) {
        homeForm.reset();
        document.getElementById("homeFeedback").textContent = "";

        document.getElementById("homeId").value = home?.id ?? "";
        document.getElementById("homeModalTitle").textContent =
            home ? "Editar lar temporário" : "Cadastrar lar temporário";

        document.getElementById("homeResponsible").value = home?.responsible ?? "";
        document.getElementById("homePhone").value = home?.phone ?? "";
        document.getElementById("homeEmail").value = home?.email ?? "";
        document.getElementById("homeAddress").value = home?.address ?? "";
        document.getElementById("homeCapacity").value = home?.capacity ?? "";
        document.getElementById("homeType").value = home?.animalType ?? "";
        document.getElementById("homeStatus").value = home?.status ?? "Disponível";
        document.getElementById("homeNotes").value = home?.notes ?? "";

        homeModal.hidden = false;
        document.body.style.overflow = "hidden";
    }

    function closeHomeModal() {
        homeModal.hidden = true;
        document.body.style.overflow = "";
        homeForm.reset();
    }

    function getHomeFormData() {
        return {
            responsible: document.getElementById("homeResponsible").value.trim(),
            phone: document.getElementById("homePhone").value.trim(),
            email: document.getElementById("homeEmail").value.trim(),
            address: document.getElementById("homeAddress").value.trim(),
            capacity: Number(document.getElementById("homeCapacity").value),
            animalType: document.getElementById("homeType").value,
            status: document.getElementById("homeStatus").value,
            notes: document.getElementById("homeNotes").value.trim()
        };
    }

    function getHomeApiData(data) {
        return {
            responsible: data.responsible,
            phone: data.phone,
            email: data.email,
            address: data.address,
            capacity: data.capacity,
            animalType: data.animalType,
            status: data.status,
            notes: data.notes
        };
    }

    async function saveHome(event) {
        event.preventDefault();

        const id = document.getElementById("homeId").value;
        const data = getHomeFormData();

        const button = document.getElementById("saveHome");
        const feedback = document.getElementById("homeFeedback");

        if (!Number.isInteger(data.capacity) || data.capacity < 1) {
            feedback.textContent = "Informe uma capacidade válida.";
            return;
        }

        const currentOccupancy = id
            ? countActiveAnimals(id)
            : 0;

        if (data.capacity < currentOccupancy) {
            feedback.textContent =
                `Este lar já possui ${currentOccupancy} animal(is) acolhido(s). A capacidade não pode ser menor que essa quantidade.`;
            return;
        }

        if (data.status === "Inativo" && currentOccupancy > 0) {
            feedback.textContent =
                "Não é possível inativar um lar que possui acolhimentos ativos.";
            return;
        }

        button.disabled = true;
        button.textContent = "Salvando...";
        feedback.textContent = "";

        try {
            if (homesDemo) {
                if (id) {
                    homes = homes.map(home =>
                        String(home.id) === String(id)
                            ? { ...home, ...data }
                            : home
                    );
                } else {
                    const newId = Math.max(
                        0, ...homes.map(home => Number(home.id) || 0)
                    ) + 1;

                    homes.push({ id: newId, ...data });
                }
            } else {
                const apiData = getHomeApiData(data);

                if (id) {
                    await PetGestaoAPI.put(`/lares-temporarios/${id}/`, apiData);
                } else {
                    await PetGestaoAPI.post("/lares-temporarios/", apiData);
                }

                await loadHomes();
            }

            closeHomeModal();
            renderHomes();
            populateSelects();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao salvar lar:", error);
            feedback.textContent =
                error.message || "Não foi possível salvar o lar.";
        } finally {
            button.disabled = false;
            button.innerHTML = '<i data-lucide="save"></i> Salvar lar';

            if (window.lucide) window.lucide.createIcons();
        }
    }

    async function deleteHome(id) {
        const home = homes.find(
            item => String(item.id) === String(id)
        );

        if (!home) return;

        const hasActiveStay = stays.some(stay =>
            String(stay.homeId) === String(id) &&
            stay.status === "Ativo"
        );

        if (hasActiveStay) {
            alert("Não é possível excluir um lar com acolhimentos ativos. Finalize ou transfira os acolhimentos primeiro.");
            return;
        }

        if (!confirm(`Deseja realmente excluir o lar de ${home.responsible}?`)) {
            return;
        }

        try {
            if (homesDemo) {
                homes = homes.filter(
                    item => String(item.id) !== String(id)
                );
            } else {
                await PetGestaoAPI.remove(`/lares-temporarios/${id}/`);
                await loadHomes();
            }

            renderHomes();
            populateSelects();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao excluir lar:", error);
            alert(error.message || "Não foi possível excluir o lar.");
        }
    }

    // MODAL ACOLHIMENTO
    function openStayModal(stay = null) {
        stayForm.reset();
        document.getElementById("stayFeedback").textContent = "";

        populateSelects();

        document.getElementById("stayId").value = stay?.id ?? "";
        document.getElementById("stayModalTitle").textContent =
            stay ? "Editar acolhimento" : "Registrar acolhimento";

        document.getElementById("stayAnimal").value = stay?.animalId ?? "";
        document.getElementById("stayHome").value = stay?.homeId ?? "";
        document.getElementById("stayStartDate").value =
            stay?.startDate ?? getToday();

        document.getElementById("stayExpectedDate").value =
            stay?.expectedDate ?? "";

        document.getElementById("stayStatus").value =
            stay?.status ?? "Ativo";

        document.getElementById("stayNotes").value = stay?.notes ?? "";

        stayModal.hidden = false;
        document.body.style.overflow = "hidden";
    }

    function closeStayModal() {
        stayModal.hidden = true;
        document.body.style.overflow = "";
        stayForm.reset();
    }

    function getStayFormData() {
        return {
            animalId: document.getElementById("stayAnimal").value,
            homeId: document.getElementById("stayHome").value,
            startDate: document.getElementById("stayStartDate").value,
            expectedDate: document.getElementById("stayExpectedDate").value,
            status: document.getElementById("stayStatus").value,
            notes: document.getElementById("stayNotes").value.trim()
        };
    }

    function getStayApiData(data) {
        return {
            animal: data.animalId,
            lar: data.homeId,
            data_entrada: data.startDate,
            previsao_saida: data.expectedDate || null,
            status: data.status,
            observacoes: data.notes
        };
    }

    async function saveStay(event) {
        event.preventDefault();

        const id = document.getElementById("stayId").value;
        const data = getStayFormData();

        const button = document.getElementById("saveStay");
        const feedback = document.getElementById("stayFeedback");

        if (data.expectedDate && data.expectedDate < data.startDate) {
            feedback.textContent =
                "A previsão de saída não pode ser anterior à data de entrada.";
            return;
        }

        const selectedHome = homes.find(
            home => String(home.id) === String(data.homeId)
        );

        if (!selectedHome) {
            feedback.textContent = "Selecione um lar válido.";
            return;
        }

        if (data.status === "Ativo") {
            if (selectedHome.status === "Inativo") {
                feedback.textContent = "Este lar está inativo e não pode receber animais.";
                return;
            }

            const occupied = countActiveAnimals(data.homeId, id);

            if (occupied >= selectedHome.capacity) {
                feedback.textContent = "Este lar não possui vagas disponíveis.";
                return;
            }
        }

        const animalAlreadyHosted = stays.some(stay =>
            String(stay.animalId) === String(data.animalId) &&
            stay.status === "Ativo" &&
            String(stay.id) !== String(id)
        );

        if (data.status === "Ativo" && animalAlreadyHosted) {
            feedback.textContent =
                "Este animal já possui um acolhimento ativo. Finalize o anterior antes de registrar outro.";
            return;
        }

        button.disabled = true;
        button.textContent = "Salvando...";
        feedback.textContent = "";

        try {
            if (staysDemo) {
                if (id) {
                    stays = stays.map(stay =>
                        String(stay.id) === String(id)
                            ? { ...stay, ...data }
                            : stay
                    );
                } else {
                    const newId = Math.max(
                        0, ...stays.map(stay => Number(stay.id) || 0)
                    ) + 1;

                    stays.push({ id: newId, ...data });
                }
            } else {
                const apiData = getStayApiData(data);

                if (id) {
                    await PetGestaoAPI.put(`/acolhimentos/${id}/`, apiData);
                } else {
                    await PetGestaoAPI.post("/acolhimentos/", apiData);
                }

                await loadStays();
            }

            closeStayModal();
            renderStays();
            renderHomes();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao salvar acolhimento:", error);
            feedback.textContent =
                error.message || "Não foi possível salvar o acolhimento.";
        } finally {
            button.disabled = false;
            button.innerHTML = '<i data-lucide="save"></i> Salvar acolhimento';

            if (window.lucide) window.lucide.createIcons();
        }
    }

    async function deleteStay(id) {
        const stay = stays.find(
            item => String(item.id) === String(id)
        );

        if (!stay) return;

        if (!confirm("Deseja realmente excluir este registro de acolhimento?")) {
            return;
        }

        try {
            if (staysDemo) {
                stays = stays.filter(
                    item => String(item.id) !== String(id)
                );
            } else {
                await PetGestaoAPI.remove(`/acolhimentos/${id}/`);
                await loadStays();
            }

            renderStays();
            renderHomes();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao excluir acolhimento:", error);
            alert(error.message || "Não foi possível excluir o acolhimento.");
        }
    }

    // EVENTOS DOS MODAIS
    document.getElementById("openHomeModal")
        .addEventListener("click", () => openHomeModal());

    document.getElementById("closeHomeModal")
        .addEventListener("click", closeHomeModal);

    document.getElementById("cancelHome")
        .addEventListener("click", closeHomeModal);

    homeModal.addEventListener("click", event => {
        if (event.target === homeModal) closeHomeModal();
    });

    homeForm.addEventListener("submit", saveHome);

    document.getElementById("openStayModal")
        .addEventListener("click", () => openStayModal());

    document.getElementById("closeStayModal")
        .addEventListener("click", closeStayModal);

    document.getElementById("cancelStay")
        .addEventListener("click", closeStayModal);

    stayModal.addEventListener("click", event => {
        if (event.target === stayModal) closeStayModal();
    });

    stayForm.addEventListener("submit", saveStay);

    document.addEventListener("keydown", event => {
        if (event.key === "Escape") {
            if (!homeModal.hidden) closeHomeModal();
            if (!stayModal.hidden) closeStayModal();
        }
    });

    // AÇÕES DA TABELA DE LARES
    homesTable.addEventListener("click", event => {
        const button = event.target.closest("button[data-action]");
        if (!button) return;

        const id = button.dataset.id;

        if (button.dataset.action === "edit-home") {
            const home = homes.find(
                item => String(item.id) === String(id)
            );

            if (home) openHomeModal(home);
        }

        if (button.dataset.action === "delete-home") {
            deleteHome(id);
        }
    });

    // AÇÕES DA TABELA DE ACOLHIMENTOS
    staysTable.addEventListener("click", event => {
        const button = event.target.closest("button[data-action]");
        if (!button) return;

        const id = button.dataset.id;

        if (button.dataset.action === "edit-stay") {
            const stay = stays.find(
                item => String(item.id) === String(id)
            );

            if (stay) openStayModal(stay);
        }

        if (button.dataset.action === "delete-stay") {
            deleteStay(id);
        }
    });

    // FILTROS
    document.getElementById("homeSearch")
        .addEventListener("input", renderHomes);

    document.getElementById("homeStatusFilter")
        .addEventListener("change", renderHomes);

    document.getElementById("staySearch")
        .addEventListener("input", renderStays);

    document.getElementById("stayStatusFilter")
        .addEventListener("change", renderStays);

    // PESQUISA GLOBAL
    const globalSearch = document.getElementById("globalSearch");

    if (globalSearch) {
        globalSearch.addEventListener("input", () => {
            const homesActive =
                document.getElementById("homesTab").classList.contains("active");

            if (homesActive) {
                document.getElementById("homeSearch").value = globalSearch.value;
                renderHomes();
            } else {
                document.getElementById("staySearch").value = globalSearch.value;
                renderStays();
            }
        });
    }

    // INICIALIZAÇÃO
    async function initialize() {
        await Promise.all([
            loadHomes(),
            loadAnimals()
        ]);

        await loadStays();

        populateSelects();
        switchTab("homes");
        updateStatistics();
    }

    initialize();

});
