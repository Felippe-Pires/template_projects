
/* ========================================
   PETGESTÃO - CADASTRO
======================================== */

document.addEventListener("DOMContentLoaded", () => {

    const organizationOption = document.getElementById("organizationOption");
    const memberOption = document.getElementById("memberOption");

    const organizationForm = document.getElementById("organizationForm");
    const memberForm = document.getElementById("memberForm");

    // ALTERNAR ENTRE OS TIPOS DE CADASTRO
    function switchRegistration(type) {

        const isOrganization = type === "organization";

        organizationOption.classList.toggle("active", isOrganization);
        memberOption.classList.toggle("active", !isOrganization);

        organizationOption.setAttribute(
            "aria-selected",
            String(isOrganization)
        );

        memberOption.setAttribute(
            "aria-selected",
            String(!isOrganization)
        );

        organizationForm.hidden = !isOrganization;
        memberForm.hidden = isOrganization;
    }

    organizationOption.addEventListener("click", () => {
        switchRegistration("organization");
    });

    memberOption.addEventListener("click", () => {
        switchRegistration("member");
    });

    // MOSTRAR E OCULTAR SENHAS
    document.querySelectorAll(".password-toggle").forEach(button => {

        button.addEventListener("click", () => {

            const input = document.getElementById(
                button.dataset.password
            );

            const showing = input.type === "text";

            input.type = showing ? "password" : "text";

            button.innerHTML = showing
                ? '<i data-lucide="eye"></i>'
                : '<i data-lucide="eye-off"></i>';

            button.setAttribute(
                "aria-label",
                showing ? "Mostrar senha" : "Ocultar senha"
            );

            if (window.lucide) {
                window.lucide.createIcons();
            }
        });
    });

    // FEEDBACK DOS FORMULÁRIOS
    function showFeedback(element, message, type) {

        element.textContent = message;
        element.className = `register-feedback ${type}`;
    }

    // VALIDAR SENHAS
    function validatePasswords(password, confirmation, feedback) {

        if (password.value.length < 8) {
            showFeedback(
                feedback,
                "A senha precisa ter pelo menos 8 caracteres.",
                "error"
            );

            password.focus();
            return false;
        }

        if (password.value !== confirmation.value) {
            showFeedback(
                feedback,
                "As senhas informadas não são iguais.",
                "error"
            );

            confirmation.focus();
            return false;
        }

        return true;
    }

    // CONVERTER FORMULÁRIO EM OBJETO
    function getFormData(form) {

        return Object.fromEntries(
            new FormData(form).entries()
        );
    }

    // ENVIAR REQUISIÇÃO PARA O BACKEND
    async function submitRegistration(endpoint, data, button, feedback) {

        const originalContent = button.innerHTML;

        button.disabled = true;
        button.textContent = "Enviando cadastro...";

        feedback.textContent = "";
        feedback.className = "register-feedback";

        try {

            if (typeof PetGestaoAPI === "undefined") {
                throw new Error(
                    "A comunicação com a API não está configurada."
                );
            }

            const response = await PetGestaoAPI.post(endpoint, data);

            showFeedback(
                feedback,
                response.message || "Cadastro realizado com sucesso! Você será direcionado para o login.",
                "success"
            );

            // IMPEDIR NOVOS ENVIOS DURANTE O REDIRECIONAMENTO
            button.textContent = "Cadastro concluído";

            // REDIRECIONAR PARA A TELA DE LOGIN
            setTimeout(() => {
                window.location.href = "login.html";
            }, 1500);

            return true;

        } catch (error) {

            console.error("Erro no cadastro:", error);

            showFeedback(
                feedback,
                error.message || "Não foi possível realizar o cadastro. Tente novamente.",
                "error"
            );

            button.disabled = false;
            button.innerHTML = originalContent;

            if (window.lucide) {
                window.lucide.createIcons();
            }

            return false;
        }
    }

    // CADASTRAR ORGANIZAÇÃO E ADMINISTRADOR
    organizationForm.addEventListener("submit", async event => {

        event.preventDefault();

        const feedback = document.getElementById("organizationFeedback");

        const password = document.getElementById("adminPassword");
        const confirmation = document.getElementById("adminPasswordConfirm");

        if (!validatePasswords(password, confirmation, feedback)) {
            return;
        }

        const data = getFormData(organizationForm);

        delete data.password_confirm;

        await submitRegistration(
            "/auth/registrar-organizacao/",
            data,
            document.getElementById("organizationSubmit"),
            feedback
        );
    });

    // CADASTRAR COLABORADOR
    memberForm.addEventListener("submit", async event => {

        event.preventDefault();

        const feedback = document.getElementById("memberFeedback");

        const password = document.getElementById("memberPassword");
        const confirmation = document.getElementById("memberPasswordConfirm");

        if (!validatePasswords(password, confirmation, feedback)) {
            return;
        }

        const data = getFormData(memberForm);

        delete data.password_confirm;

        await submitRegistration(
            "/auth/registrar-colaborador/",
            data,
            document.getElementById("memberSubmit"),
            feedback
        );
    });

    // INICIALIZAR ÍCONES
    if (window.lucide) {
        window.lucide.createIcons();
    }

});
