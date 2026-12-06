
/* =========================================
   PETGESTÃO - API.JS
   Comunicação entre frontend e backend
========================================= */

const PetGestaoAPI = (() => {

    // =====================================
    // 1. CONFIGURAÇÃO DA API
    // =====================================

    /*
     * Endereço padrão do Django.
     *
     * Se o backend estiver em outra porta ou endereço,
     * altere esta configuração.
     *
     * Exemplo:
     * http://127.0.0.1:8000/api
     */

    const API_BASE_URL =
        window.PETGESTAO_CONFIG?.apiBaseUrl ||
        "http://127.0.0.1:8000/api";


    // =====================================
    // 2. CABEÇALHOS DA REQUISIÇÃO
    // =====================================

    function getHeaders(customHeaders = {}) {

        const headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            ...customHeaders
        };

        /*
         * Caso o projeto utilize JWT,
         * o token poderá ser enviado no cabeçalho.
         *
         * O nome access_token deverá corresponder
         * à estratégia de autenticação adotada.
         */

        const token = sessionStorage.getItem("access_token");

        if (token) {
            headers.Authorization = `Bearer ${token}`;
        }

        return headers;
    }


    // =====================================
    // 3. FUNÇÃO PRINCIPAL DE REQUISIÇÃO
    // =====================================

    async function request(endpoint, options = {}) {

        const url = `${API_BASE_URL}${endpoint}`;

        const config = {
            ...options,
            headers: getHeaders(options.headers),
            credentials: "include"
        };

        /*
         * Evita enviar Content-Type application/json
         * quando o corpo for FormData (upload de fotos).
         */

        if (options.body instanceof FormData) {
            delete config.headers["Content-Type"];
        }

        let response;

        try {
            response = await fetch(url, config);

        } catch (error) {
            throw new Error(
                "Não foi possível conectar ao servidor. Verifique se o backend está funcionando."
            );
        }

        // Trata respostas sem conteúdo.

        if (response.status === 204) {
            return null;
        }

        const contentType = response.headers.get("content-type") || "";

        let responseData = null;

        if (contentType.includes("application/json")) {
            responseData = await response.json();
        } else {
            responseData = await response.text();
        }

        // Trata erros HTTP.

        if (!response.ok) {

            let message = `Erro na requisição: ${response.status}`;

            if (typeof responseData === "string" && responseData) {
                message = responseData;
            } else if (responseData?.detail) {
                message = responseData.detail;
            } else if (responseData?.message) {
                message = responseData.message;
            }

            const error = new Error(message);

            error.status = response.status;
            error.data = responseData;

            throw error;
        }

        return responseData;
    }


    // =====================================
    // 4. MÉTODOS HTTP
    // =====================================

    function get(endpoint, params = {}) {

        const query = new URLSearchParams();

        Object.entries(params).forEach(([key, value]) => {
            if (value !== undefined && value !== null && value !== "") {
                query.append(key, value);
            }
        });

        const queryString = query.toString();

        const url = queryString
            ? `${endpoint}?${queryString}`
            : endpoint;

        return request(url, {
            method: "GET"
        });
    }


    function post(endpoint, data) {

        const isFormData = data instanceof FormData;

        return request(endpoint, {
            method: "POST",
            body: isFormData ? data : JSON.stringify(data)
        });
    }


    function put(endpoint, data) {

        const isFormData = data instanceof FormData;

        return request(endpoint, {
            method: "PUT",
            body: isFormData ? data : JSON.stringify(data)
        });
    }


    function patch(endpoint, data) {

        const isFormData = data instanceof FormData;

        return request(endpoint, {
            method: "PATCH",
            body: isFormData ? data : JSON.stringify(data)
        });
    }


    function remove(endpoint) {

        return request(endpoint, {
            method: "DELETE"
        });
    }


    // =====================================
    // 5. DASHBOARD
    // =====================================

    async function getDashboardResumo(filters = {}) {

        return get("/dashboard/resumo/", {
            periodo: filters.period,
            data_inicio: filters.startDate,
            data_fim: filters.endDate
        });
    }


    // =====================================
    // 6. ANIMAIS
    // =====================================

    async function getAnimais(filters = {}) {
        return get("/animais/", filters);
    }

    async function getAnimal(id) {
        return get(`/animais/${id}/`);
    }

    async function cadastrarAnimal(data) {
        return post("/animais/", data);
    }

    async function atualizarAnimal(id, data) {
        return put(`/animais/${id}/`, data);
    }

    async function atualizarParcialAnimal(id, data) {
        return patch(`/animais/${id}/`, data);
    }

    async function excluirAnimal(id) {
        return remove(`/animais/${id}/`);
    }


    // =====================================
    // 7. PETCARE
    // =====================================

    async function getCuidados(filters = {}) {
        return get("/petcare/", filters);
    }

    async function cadastrarCuidado(data) {
        return post("/petcare/", data);
    }

    async function atualizarCuidado(id, data) {
        return put(`/petcare/${id}/`, data);
    }

    async function excluirCuidado(id) {
        return remove(`/petcare/${id}/`);
    }


    // =====================================
    // 8. AJUDAPET
    // =====================================

    async function getDoacoes(filters = {}) {
        return get("/ajudapet/doacoes/", filters);
    }

    async function cadastrarDoacao(data) {
        return post("/ajudapet/doacoes/", data);
    }

    async function getEstoque(filters = {}) {
        return get("/ajudapet/estoque/", filters);
    }

    async function cadastrarItemEstoque(data) {
        return post("/ajudapet/estoque/", data);
    }


    // =====================================
    // 9. VOLUNTPET
    // =====================================

    async function getVoluntarios(filters = {}) {
        return get("/voluntpet/", filters);
    }

    async function cadastrarVoluntario(data) {
        return post("/voluntpet/", data);
    }

    async function atualizarVoluntario(id, data) {
        return put(`/voluntpet/${id}/`, data);
    }

    async function excluirVoluntario(id) {
        return remove(`/voluntpet/${id}/`);
    }


    // =====================================
    // 10. LAR TEMPORÁRIO
    // =====================================

    async function getLaresTemporarios(filters = {}) {
        return get("/lares-temporarios/", filters);
    }

    async function cadastrarLarTemporario(data) {
        return post("/lares-temporarios/", data);
    }

    async function atualizarLarTemporario(id, data) {
        return put(`/lares-temporarios/${id}/`, data);
    }

    async function excluirLarTemporario(id) {
        return remove(`/lares-temporarios/${id}/`);
    }


    // =====================================
    // 11. AUTENTICAÇÃO
    // =====================================

    async function login(credentials) {
        return post("/auth/login/", credentials);
    }

    async function logout() {
        return post("/auth/logout/", {});
    }

    async function getUsuarioLogado() {
        return get("/auth/me/");
    }


    // =====================================
    // 12. EXPORTAÇÃO DOS MÉTODOS
    // =====================================

    return {
        request,
        get,
        post,
        put,
        patch,
        remove,

        getDashboardResumo,

        getAnimais,
        getAnimal,
        cadastrarAnimal,
        atualizarAnimal,
        atualizarParcialAnimal,
        excluirAnimal,

        getCuidados,
        cadastrarCuidado,
        atualizarCuidado,
        excluirCuidado,

        getDoacoes,
        cadastrarDoacao,
        getEstoque,
        cadastrarItemEstoque,

        getVoluntarios,
        cadastrarVoluntario,
        atualizarVoluntario,
        excluirVoluntario,

        getLaresTemporarios,
        cadastrarLarTemporario,
        atualizarLarTemporario,
        excluirLarTemporario,

        login,
        logout,
        getUsuarioLogado
    };

})();

