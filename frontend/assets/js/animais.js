
/* ========================================
   PETGESTÃO - MÓDULO ANIMAIS
======================================== */

document.addEventListener("DOMContentLoaded", () => {
    const tableBody = document.getElementById("animalsTableBody");
    const emptyState = document.getElementById("emptyState");
    const animalModal = document.getElementById("animalModal");
    const animalForm = document.getElementById("animalForm");
    const formFeedback = document.getElementById("formFeedback");
    const dataNotice = document.getElementById("dataNotice");

    const animalSearch = document.getElementById("animalSearch");
    const speciesFilter = document.getElementById("speciesFilter");
    const statusFilter = document.getElementById("statusFilter");

    let animals = [];
    let usingDemoData = false;

    // Dados demonstrativos para testar a página.
    const demoAnimals = [
        {
            id: 1,
            name: "Mel",
            species: "Cachorro",
            breed: "Labrador",
            sex: "Fêmea",
            age: "2 anos",
            size: "Grande",
            status: "Disponível",
            description: "Dócil e brincalhona."
        },
        {
            id: 2,
            name: "Thor",
            species: "Cachorro",
            breed: "Sem raça definida",
            sex: "Macho",
            age: "4 anos",
            size: "Médio",
            status: "Em tratamento",
            description: "Em acompanhamento veterinário."
        },
        {
            id: 3,
            name: "Luna",
            species: "Gato",
            breed: "Sem raça definida",
            sex: "Fêmea",
            age: "1 ano",
            size: "Pequeno",
            status: "Disponível",
            description: "Gata tranquila."
        },
        {
            id: 4,
            name: "Simba",
            species: "Gato",
            breed: "Persa",
            sex: "Macho",
            age: "3 anos",
            size: "Pequeno",
            status: "Em lar temporário",
            description: "Está em acolhimento temporário."
        },
        {
            id: 5,
            name: "Bob",
            species: "Cachorro",
            breed: "Poodle",
            sex: "Macho",
            age: "5 anos",
            size: "Pequeno",
            status: "Adotado",
            description: "Adoção concluída."
        }
    ];

    // Evita que textos cadastrados sejam interpretados como HTML.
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

    // Converte os dados recebidos da API para o formato usado na tela.
    function normalizeAnimal(animal) {
        return {
            id: animal.id,
            name: animal.name ?? animal.nome ?? "",
            species: animal.species ?? animal.especie ?? "",
            breed: animal.breed ?? animal.raca ?? "",
            sex: animal.sex ?? animal.sexo ?? "",
            age: animal.age ?? animal.idade ?? "",
            size: animal.size ?? animal.porte ?? "",
            status: animal.status ?? "Disponível",
            description: animal.description ?? animal.observacoes ?? ""
        };
    }

    // Carrega os animais do backend.
    async function loadAnimals() {
        tableBody.innerHTML = `
            <tr>
                <td colspan="7" class="loading-cell">Carregando animais...</td>
            </tr>
        `;

        try {
            if (!window.PetGestaoAPI) {
                throw new Error("API não encontrada.");
            }

            const response = await PetGestaoAPI.get("/animais/");

            // Compatível com respostas paginadas do Django REST Framework.
            const records = Array.isArray(response)
                ? response
                : (response.results ?? response.data ?? []);

            animals = records.map(normalizeAnimal);
            usingDemoData = false;

            dataNotice.hidden = true;
        } catch (error) {
            console.warn("Não foi possível carregar a API. Usando dados demonstrativos.", error);

            animals = demoAnimals.map(animal => ({ ...animal }));
            usingDemoData = true;

            dataNotice.hidden = false;
        }

        renderAnimals();
        updateStatistics();
    }

    // Atualiza os indicadores da página.
    function updateStatistics() {
        document.getElementById("statTotal").textContent = animals.length;

        document.getElementById("statAvailable").textContent =
            animals.filter(animal => animal.status === "Disponível").length;

        document.getElementById("statTreatment").textContent =
            animals.filter(animal => animal.status === "Em tratamento").length;

        document.getElementById("statFoster").textContent =
            animals.filter(animal => animal.status === "Em lar temporário").length;
    }

    // Define a aparência de cada status.
    function getStatusClass(status) {
        const classes = {
            "Disponível": "status-available",
            "Em tratamento": "status-treatment",
            "Em lar temporário": "status-foster",
            "Adotado": "status-adopted"
        };

        return classes[status] || "status-adopted";
    }

    // Mostra os animais na tabela.
    function renderAnimals() {
        const search = animalSearch.value.trim().toLowerCase();
        const species = speciesFilter.value;
        const status = statusFilter.value;

        const filteredAnimals = animals.filter(animal => {
            const matchesSearch =
                animal.name.toLowerCase().includes(search) ||
                animal.breed.toLowerCase().includes(search);

            const matchesSpecies = !species || animal.species === species;
            const matchesStatus = !status || animal.status === status;

            return matchesSearch && matchesSpecies && matchesStatus;
        });

        document.getElementById("resultCount").textContent =
            `${filteredAnimals.length} ${filteredAnimals.length === 1 ? "animal" : "animais"}`;

        emptyState.hidden = filteredAnimals.length > 0;
        tableBody.style.display = filteredAnimals.length > 0 ? "" : "none";

        if (filteredAnimals.length === 0) {
            tableBody.innerHTML = "";
            return;
        }

        tableBody.innerHTML = filteredAnimals.map(animal => `
            <tr>
                <td>
                    <div class="animal-name-cell">
                        <div class="animal-avatar">
                            <i data-lucide="${animal.species === "Gato" ? "cat" : "paw-print"}"></i>
                        </div>
                        <div class="animal-name-info">
                            <strong>${escapeHTML(animal.name)}</strong>
                            <span>${escapeHTML(animal.breed || "Raça não informada")}</span>
                        </div>
                    </div>
                </td>

                <td>${escapeHTML(animal.species)}</td>
                <td>${escapeHTML(animal.sex)}</td>
                <td>${escapeHTML(animal.age || "Não informada")}</td>
                <td>${escapeHTML(animal.size || "Não informado")}</td>

                <td>
                    <span class="status-badge ${getStatusClass(animal.status)}">
                        ${escapeHTML(animal.status)}
                    </span>
                </td>

                <td>
                    <div class="action-buttons">
                        <button class="action-button" type="button"
                            data-action="edit" data-id="${escapeHTML(animal.id)}"
                            title="Editar animal" aria-label="Editar ${escapeHTML(animal.name)}">
                            <i data-lucide="pencil"></i>
                        </button>

                        <button class="action-button delete" type="button"
                            data-action="delete" data-id="${escapeHTML(animal.id)}"
                            title="Excluir animal" aria-label="Excluir ${escapeHTML(animal.name)}">
                            <i data-lucide="trash-2"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `).join("");

        // Atualiza os ícones inseridos dinamicamente.
        if (window.lucide) {
            window.lucide.createIcons();
        }
    }

    // Abre o formulário.
    function openModal(animal = null) {
        animalForm.reset();
        formFeedback.textContent = "";

        document.getElementById("animalId").value = animal?.id ?? "";
        document.getElementById("modalTitle").textContent =
            animal ? "Editar animal" : "Cadastrar animal";

        document.getElementById("animalName").value = animal?.name ?? "";
        document.getElementById("animalSpecies").value = animal?.species ?? "";
        document.getElementById("animalBreed").value = animal?.breed ?? "";
        document.getElementById("animalSex").value = animal?.sex ?? "";
        document.getElementById("animalAge").value = animal?.age ?? "";
        document.getElementById("animalSize").value = animal?.size ?? "";
        document.getElementById("animalStatus").value = animal?.status ?? "Disponível";
        document.getElementById("animalDescription").value = animal?.description ?? "";

        animalModal.hidden = false;
        document.body.style.overflow = "hidden";

        document.getElementById("animalName").focus();
    }

    // Fecha o formulário.
    function closeModal() {
        animalModal.hidden = true;
        document.body.style.overflow = "";
        animalForm.reset();
        formFeedback.textContent = "";
    }

    // Monta o objeto que será enviado para a API.
    function getFormData() {
        return {
            name: document.getElementById("animalName").value.trim(),
            species: document.getElementById("animalSpecies").value,
            breed: document.getElementById("animalBreed").value.trim(),
            sex: document.getElementById("animalSex").value,
            age: document.getElementById("animalAge").value.trim(),
            size: document.getElementById("animalSize").value,
            status: document.getElementById("animalStatus").value,
            description: document.getElementById("animalDescription").value.trim()
        };
    }

    // Salva um novo animal ou atualiza um cadastro existente.
    async function saveAnimal(event) {
        event.preventDefault();

        const id = document.getElementById("animalId").value;
        const animalData = getFormData();
        const saveButton = document.getElementById("saveAnimal");

        saveButton.disabled = true;
        saveButton.textContent = "Salvando...";
        formFeedback.textContent = "";

        try {
            if (usingDemoData) {
                if (id) {
                    animals = animals.map(animal =>
                        String(animal.id) === String(id)
                            ? { ...animal, ...animalData }
                            : animal
                    );
                } else {
                    const newId = Math.max(0, ...animals.map(animal => Number(animal.id) || 0)) + 1;

                    animals.push({
                        id: newId,
                        ...animalData
                    });
                }
            } else {
                if (id) {
                    await PetGestaoAPI.put(`/animais/${id}/`, animalData);
                } else {
                    await PetGestaoAPI.post("/animais/", animalData);
                }

                await loadAnimals();
            }

            closeModal();
            renderAnimals();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao salvar animal:", error);
            formFeedback.textContent =
                error.message || "Não foi possível salvar. Verifique a conexão com o servidor.";
        } finally {
            saveButton.disabled = false;
            saveButton.innerHTML = '<i data-lucide="save"></i> Salvar animal';

            if (window.lucide) {
                window.lucide.createIcons();
            }
        }
    }

    // Edita um animal selecionado.
    function editAnimal(id) {
        const animal = animals.find(item => String(item.id) === String(id));

        if (animal) {
            openModal(animal);
        }
    }

    // Exclui um animal.
    async function deleteAnimal(id) {
        const animal = animals.find(item => String(item.id) === String(id));

        if (!animal) return;

        const confirmed = window.confirm(
            `Deseja realmente excluir o cadastro de ${animal.name}?`
        );

        if (!confirmed) return;

        try {
            if (usingDemoData) {
                animals = animals.filter(item => String(item.id) !== String(id));
            } else {
                await PetGestaoAPI.remove(`/animais/${id}/`);
                await loadAnimals();
            }

            renderAnimals();
            updateStatistics();

        } catch (error) {
            console.error("Erro ao excluir animal:", error);
            window.alert(error.message || "Não foi possível excluir o animal.");
        }
    }

    // Eventos dos filtros.
    animalSearch.addEventListener("input", renderAnimals);
    speciesFilter.addEventListener("change", renderAnimals);
    statusFilter.addEventListener("change", renderAnimals);

    // Botões de abertura e fechamento do modal.
    document.getElementById("openAnimalModal")
        .addEventListener("click", () => openModal());

    document.getElementById("closeAnimalModal")
        .addEventListener("click", closeModal);

    document.getElementById("cancelAnimal")
        .addEventListener("click", closeModal);

    animalModal.addEventListener("click", event => {
        if (event.target === animalModal) {
            closeModal();
        }
    });

    document.addEventListener("keydown", event => {
        if (event.key === "Escape" && !animalModal.hidden) {
            closeModal();
        }
    });

    // Eventos dos botões de ação da tabela.
    tableBody.addEventListener("click", event => {
        const button = event.target.closest("button[data-action]");

        if (!button) return;

        const id = button.dataset.id;
        const action = button.dataset.action;

        if (action === "edit") {
            editAnimal(id);
        }

        if (action === "delete") {
            deleteAnimal(id);
        }
    });

    // Evento de envio do formulário.
    animalForm.addEventListener("submit", saveAnimal);

    // Pesquisa global também filtra os animais.
    const globalSearch = document.getElementById("globalSearch");

    if (globalSearch) {
        globalSearch.addEventListener("input", () => {
            animalSearch.value = globalSearch.value;
            renderAnimals();
        });
    }

    // Inicializa a página.
    loadAnimals();
});
