
/* =========================================
   PETGESTÃO - MAIN.JS
   Funcionalidades compartilhadas
========================================= */

document.addEventListener("DOMContentLoaded", () => {

    // =====================================
    // 1. INICIALIZAÇÃO DOS ÍCONES
    // =====================================

    function initializeIcons() {

        if (window.lucide) {
            window.lucide.createIcons();
        }
    }


    // =====================================
    // 2. DATA ATUAL
    // =====================================

    function updateCurrentDate() {

        const dateElement = document.getElementById("currentDate");

        if (!dateElement) {
            return;
        }

        const today = new Date();

        dateElement.textContent = today.toLocaleDateString("pt-BR", {
            weekday: "long",
            day: "numeric",
            month: "long",
            year: "numeric"
        });
    }


    // =====================================
    // 3. MENU LATERAL RESPONSIVO
    // =====================================

    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");
    const sidebarOverlay = document.getElementById("sidebarOverlay");

    function openMenu() {

        if (!sidebar || !menuToggle) {
            return;
        }

        sidebar.classList.add("open");

        if (sidebarOverlay) {
            sidebarOverlay.classList.add("active");
        }

        menuToggle.setAttribute("aria-expanded", "true");
        menuToggle.setAttribute("aria-label", "Fechar menu");
    }


    function closeMenu() {

        if (!sidebar || !menuToggle) {
            return;
        }

        sidebar.classList.remove("open");

        if (sidebarOverlay) {
            sidebarOverlay.classList.remove("active");
        }

        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute("aria-label", "Abrir menu");
    }


    function toggleMenu() {

        if (!sidebar) {
            return;
        }

        if (sidebar.classList.contains("open")) {
            closeMenu();
        } else {
            openMenu();
        }
    }


    // Só configura o menu se os elementos existirem.

    if (sidebar && menuToggle) {

        menuToggle.addEventListener("click", toggleMenu);

        if (sidebarOverlay) {
            sidebarOverlay.addEventListener("click", closeMenu);
        }

        // Fecha o menu ao clicar em uma opção.

        sidebar.querySelectorAll(".nav-link").forEach(link => {

            link.addEventListener("click", closeMenu);

        });

        // Fecha o menu ao pressionar ESC.

        document.addEventListener("keydown", event => {

            if (event.key === "Escape") {
                closeMenu();
            }

        });

        // Fecha o menu quando a tela volta a ficar grande.

        window.addEventListener("resize", () => {

            if (window.innerWidth > 850) {
                closeMenu();
            }

        });
    }


    // =====================================
    // 4. DESTAQUE DO MENU ATUAL
    // =====================================

    function highlightCurrentPage() {

        const currentPage = window.location.pathname
            .split("/")
            .pop();

        document.querySelectorAll(".sidebar .nav-link").forEach(link => {

            const linkPage = link.getAttribute("href");

            if (linkPage && linkPage === currentPage) {
                link.classList.add("active");
            } else {
                link.classList.remove("active");
            }

        });
    }


    // =====================================
    // 5. INICIALIZAÇÃO GERAL
    // =====================================

    initializeIcons();
    updateCurrentDate();
    highlightCurrentPage();

});


document.addEventListener("DOMContentLoaded", () => {

    // Inicializa os ícones
    function initializeIcons() {
        if (window.lucide) {
            window.lucide.createIcons();
        }
    }

    // Elementos do menu
    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");
    const sidebarOverlay = document.getElementById("sidebarOverlay");

    // Abre o menu
    function openMenu() {
        if (!sidebar || !sidebarOverlay) return;

        sidebar.classList.add("active");
        sidebarOverlay.classList.add("active");

        if (menuToggle) {
            menuToggle.setAttribute("aria-expanded", "true");
            menuToggle.setAttribute("aria-label", "Fechar menu");
        }
    }

    // Fecha o menu
    function closeMenu() {
        if (!sidebar || !sidebarOverlay) return;

        sidebar.classList.remove("active");
        sidebarOverlay.classList.remove("active");

        if (menuToggle) {
            menuToggle.setAttribute("aria-expanded", "false");
            menuToggle.setAttribute("aria-label", "Abrir menu");
        }
    }

    // Alterna o menu
    if (menuToggle) {
        menuToggle.addEventListener("click", () => {
            const isOpen = sidebar.classList.contains("active");

            if (isOpen) {
                closeMenu();
            } else {
                openMenu();
            }
        });
    }

    // Fecha ao clicar fora do menu
    if (sidebarOverlay) {
        sidebarOverlay.addEventListener("click", closeMenu);
    }

    // Fecha ao clicar em um link
    if (sidebar) {
        sidebar.querySelectorAll(".nav-link").forEach(link => {
            link.addEventListener("click", closeMenu);
        });
    }

    // Fecha ao pressionar ESC
    document.addEventListener("keydown", event => {
        if (event.key === "Escape") {
            closeMenu();
        }
    });

    // Ajusta ao voltar para desktop
    window.addEventListener("resize", () => {
        if (window.innerWidth > 850) {
            closeMenu();
        }
    });

    // Destaca a página atual
    function highlightCurrentPage() {
        const currentPage = window.location.pathname.split("/").pop();

        document.querySelectorAll(".sidebar .nav-link").forEach(link => {
            const linkPage = link.getAttribute("href");

            if (linkPage === currentPage) {
                link.classList.add("active");
            } else {
                link.classList.remove("active");
            }
        });
    }

    initializeIcons();
    highlightCurrentPage();

});
