# Segurança – SAST e DAST

Esta pasta vai guardar as evidências da análise de segurança do PataAmiga (Etapa 5):

| Arquivo | Conteúdo |
| --- | --- |
| `relatorio_seguranca.md` | Relatório completo (antes, durante, depois e verificação) |
| `bandit_antes.json` / `bandit_depois.json` | Saída do Bandit (SAST) antes e depois das correções |
| `pip_audit_antes.json` / `pip_audit_depois.json` | Vulnerabilidades conhecidas nas dependências |
| `zap_antes.html` / `zap_depois.html` | Relatórios do OWASP ZAP Baseline Scan (DAST) |

> O ZAP só pode ser executado contra a URL pública do próprio PataAmiga. Nunca rodar contra sites de terceiros.
