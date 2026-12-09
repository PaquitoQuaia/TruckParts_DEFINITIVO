document.addEventListener("DOMContentLoaded", () => {

    const pagamento = document.getElementById("pagamento");
    const extrasCartao = document.getElementById("extras-cartao");

    const opcoesCartao = document.querySelectorAll(
        'input[name="opcao_cartao"]'
    );

    const cartaoSalvoContainer = document.getElementById(
        "cartao-salvo-container"
    );

    const novoCartaoContainer = document.getElementById(
        "novo-cartao-container"
    );

    const cartaoCadastrado = document.getElementById(
        "cartao_cadastrado"
    );

    const nome = document.getElementById("nome_cartao");
    const numero = document.getElementById("numero_cartao");
    const validade = document.getElementById("validade");
    const codigo = document.getElementById("codigo");

    const salvarCartao = document.getElementById("salvar_cartao");


    function atualizarCartao() {

        const pagamentoCartao = pagamento.value === "cartao";

        extrasCartao.hidden = !pagamentoCartao;

        if (!pagamentoCartao) {
            [cartaoCadastrado, nome, numero, validade, codigo].forEach(campo => {
                if (campo) {
                    campo.required = false;
                }
            });

            if (salvarCartao) {
                salvarCartao.disabled = false;
            }

            return;
        }

        const opcaoSelecionada = document.querySelector(
            'input[name="opcao_cartao"]:checked'
        );

        const usarCartaoSalvo =
            opcaoSelecionada &&
            opcaoSelecionada.value === "cadastrado";

        if (cartaoSalvoContainer) {
            cartaoSalvoContainer.hidden = !usarCartaoSalvo;
        }

        if (novoCartaoContainer) {
            novoCartaoContainer.hidden = usarCartaoSalvo;
        }

        if (cartaoCadastrado) {
            cartaoCadastrado.required = usarCartaoSalvo;
        }

        [nome, numero, validade, codigo].forEach(campo => {
            if (campo) {
                campo.required = !usarCartaoSalvo;
            }
        });

        if (salvarCartao) {
            salvarCartao.disabled = usarCartaoSalvo;
        }
    }


    if (pagamento) {
        pagamento.addEventListener("change", atualizarCartao);

        opcoesCartao.forEach(opcao => {
            opcao.addEventListener("change", atualizarCartao);
        });

        if (numero) {
            numero.addEventListener("input", () => {
                let valor = numero.value
                    .replace(/\D/g, "")
                    .slice(0, 19);

                numero.value = valor.replace(/(\d{4})(?=\d)/g, "$1 ");
            });
        }

        if (validade) {
            validade.addEventListener("input", () => {
                let valor = validade.value
                    .replace(/\D/g, "")
                    .slice(0, 4);

                if (valor.length > 2) {
                    valor = valor.slice(0, 2) + "/" + valor.slice(2);
                }

                validade.value = valor;
            });
        }

        if (codigo) {
            codigo.addEventListener("input", () => {
                codigo.value = codigo.value
                    .replace(/\D/g, "")
                    .slice(0, 4);
            });
        }

        atualizarCartao();
    }


    const opcoesEndereco = document.querySelectorAll(
        'input[name="opcao_endereco"]'
    );

    const novoEnderecoContainer = document.getElementById(
        "novo-endereco-container"
    );

    const camposNovoEndereco = novoEnderecoContainer
        ? novoEnderecoContainer.querySelectorAll("input")
        : [];

    const botaoFinalizar = document.querySelector(".painel-pagamento .botao");

    function atualizarEndereco() {
        const opcaoSelecionada = document.querySelector(
            'input[name="opcao_endereco"]:checked'
        );

        const usarNovoEndereco =
            opcaoSelecionada && opcaoSelecionada.value === "novo";

        if (novoEnderecoContainer) {
            novoEnderecoContainer.hidden = !usarNovoEndereco;
        }

        camposNovoEndereco.forEach(campo => {
            campo.required = usarNovoEndereco;
        });

        
        const complemento = document.getElementById("novo_complemento");
        if (complemento) {
            complemento.required = false;
        }

        if (botaoFinalizar) {
            botaoFinalizar.disabled = false;
        }
    }

    opcoesEndereco.forEach(opcao => {
        opcao.addEventListener("change", atualizarEndereco);
    });

    const novoCep = document.getElementById("novo_cep");
    if (novoCep) {
        novoCep.addEventListener("input", () => {
            const valor = novoCep.value
                .replace(/\D/g, "")
                .slice(0, 8);

            novoCep.value = valor.length > 5
                ? valor.slice(0, 5) + "-" + valor.slice(5)
                : valor;
        });
    }

    atualizarEndereco();

});
