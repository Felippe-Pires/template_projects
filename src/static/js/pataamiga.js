// Comportamentos simples do site. O resto (menu, modais, alertas) é do próprio Bootstrap.
document.addEventListener('DOMContentLoaded', () => {
  // Botão "Imprimir" do relatório (sem onclick no HTML)
  document.querySelectorAll('[data-imprimir]').forEach((botao) => {
    botao.addEventListener('click', () => window.print());
  });
});

// Preenche o endereço a partir do CEP (via rota do próprio site, que consulta o ViaCEP).
// Se a consulta falhar, o usuário continua podendo digitar tudo à mão.
document.addEventListener('DOMContentLoaded', () => {
  const formulario = document.querySelector('form[data-cep-url]');
  const campoCep = document.getElementById('id_cep');
  if (!formulario || !campoCep) return;

  const campos = {
    logradouro: document.getElementById('id_logradouro'),
    bairro: document.getElementById('id_bairro'),
    cidade: document.getElementById('id_cidade'),
    uf: document.getElementById('id_uf'),
  };
  const aviso = document.createElement('div');
  aviso.className = 'form-text';
  aviso.setAttribute('role', 'status');
  campoCep.insertAdjacentElement('afterend', aviso);

  campoCep.addEventListener('blur', async () => {
    const digitos = campoCep.value.replace(/\D/g, '');
    if (digitos.length !== 8) return;
    aviso.textContent = 'Buscando endereço...';
    try {
      const resposta = await fetch(formulario.dataset.cepUrl.replace('00000000', digitos));
      const dados = await resposta.json();
      if (!resposta.ok) {
        aviso.textContent = dados.erro || 'Não foi possível buscar o CEP.';
        return;
      }
      // Só preenche o que veio; ruas únicas (CEP geral da cidade) vêm sem logradouro/bairro
      for (const [nome, campo] of Object.entries(campos)) {
        if (campo && dados[nome]) campo.value = dados[nome];
      }
      aviso.textContent = 'Endereço preenchido. Confira os dados.';
    } catch (erro) {
      aviso.textContent = 'Sem conexão com o serviço de CEP. Preencha o endereço manualmente.';
    }
  });
});
