
/* ========================================
   PETGESTÃO - LOGIN
======================================== */

document.addEventListener("DOMContentLoaded", () => {

    const loginForm = document.getElementById("loginForm");
    const passwordInput = document.getElementById("password");
    const togglePassword = document.getElementById("togglePassword");
    const loginFeedback = document.getElementById("loginFeedback");
    const loginButton = document.getElementById("loginButton");
    const forgotPassword = document.getElementById("forgotPassword");

    // MOSTRAR OU OCULTAR SENHA
    togglePassword.addEventListener("click", () => {

        const isPassword = passwordInput.type === "password";

        passwordInput.type = isPassword ? "text" : "password";

        togglePassword.innerHTML = isPassword
            ? '<i data-lucide="eye-off"></i>'
            : '<i data-lucide="eye"></i>';

        togglePassword.setAttribute(
            "aria-label",
            isPassword ? "Ocultar senha" : "Mostrar senha"
        );

        if (window.lucide) {
            window.lucide.createIcons();
        }
    });

    // EXIBIR MENSAGENS
    function showFeedback(message, type) {

        loginFeedback.textContent = message;
        loginFeedback.className = `login-feedback ${type}`;
    }

    // LOGIN
    loginForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const email = document.getElementById("email").value.trim();
        const password = passwordInput.value;
        const rememberMe = document.getElementById("rememberMe").checked;

        if (!email || !password) {
            showFeedback(
                "Preencha o e-mail e a senha.",
                "error"
            );
            return;
        }

        const originalContent = loginButton.innerHTML;

        loginButton.disabled = true;
        loginButton.querySelector("span").textContent = "Entrando...";

        try {

            if (typeof PetGestaoAPI === "undefined") {
                throw new Error("A comunicação com a API não está configurada.");
            }

            const response = await PetGestaoAPI.post("/auth/login/", {
                email,
                password
            });

            // VALIDAR RESPOSTA DA API
            if (!response || !response.access) {
                throw new Error(
                    "A autenticação não retornou um token de acesso válido."
                );
            }

            // SALVAR TOKEN DE ACESSO
            sessionStorage.setItem("access_token", response.access);

            // SALVAR TOKEN DE ATUALIZAÇÃO, SE DISPONÍVEL
            if (response.refresh) {
                sessionStorage.setItem("refresh_token", response.refresh);
            }

            // LEMBRAR E-MAIL
            if (rememberMe) {
                localStorage.setItem("petgestao_remember_email", email);
            } else {
                localStorage.removeItem("petgestao_remember_email");
            }

            showFeedback(
                "Login realizado com sucesso! Redirecionando...",
                "success"
            );

            loginButton.querySelector("span").textContent = "Acesso autorizado";

            // REDIRECIONAR PARA O DASHBOARD
            setTimeout(() => {
                window.location.href = "dashboard.html";
            }, 800);

        } catch (error) {

            console.error("Erro no login:", error);

            showFeedback(
                error.message || "Não foi possível entrar. Verifique seus dados.",
                "error"
            );

            loginButton.disabled = false;
            loginButton.innerHTML = originalContent;

            if (window.lucide) {
                window.lucide.createIcons();
            }
        }
    });

    // RECUPERAÇÃO DE SENHA
    forgotPassword.addEventListener("click", (event) => {

        event.preventDefault();

        showFeedback(
            "A recuperação de senha será disponibilizada em uma próxima etapa.",
            "error"
        );
    });

    // RECUPERAR E-MAIL SALVO
    const savedEmail = localStorage.getItem("petgestao_remember_email");

    if (savedEmail) {
        document.getElementById("email").value = savedEmail;
        document.getElementById("rememberMe").checked = true;
    }

    // INICIALIZAR ÍCONES
    if (window.lucide) {
        window.lucide.createIcons();
    }

});
