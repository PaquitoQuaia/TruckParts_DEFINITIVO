# Truck Parts — versão corrigida

## 1. Banco de dados
1. Faça backup do banco atual antes de executar qualquer script.
2. Abra `database.sql` no MySQL Workbench.
3. Execute o arquivo inteiro. **Ele recria as tabelas** do banco `DB_truck_prts` e popula dados de demonstração.
4. O script exige MySQL 8.0 ou superior.

## 2. Configurar a conexão
Por padrão, o `app.py` usa:
- Host: `127.0.0.1`
- Usuário: `root`
- Senha: `senai105`
- Banco: `DB_truck_prts`

Se necessário, configure as variáveis `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD` e `MYSQL_DATABASE` no ambiente. Não publique senhas reais no GitHub.

## 3. Instalar dependências
No terminal, dentro da pasta `Truck_prts-main`:

```bash
python -m pip install -r ../../requirements.txt
```

Ou instale diretamente:

```bash
python -m pip install Flask mysql-connector-python
```

## 4. Executar
Dentro da pasta `Truck_prts-main`:

```bash
python app.py
```

Acesse `http://127.0.0.1:5000`.

## Correções principais
- Estrutura de `ENDERECO` alinhada ao cadastro, perfil e checkout.
- `USUARIO.id_endereco` aponta para o endereço do usuário.
- Cartões usam `CARTAO_CRED` de ponta a ponta e guardam somente titular, últimos quatro dígitos e validade. Número completo e CVV não são persistidos.
- Login exibe mensagem de erro na própria tela.
- Checkout grava `FORMA_PAG` e `FINAL_PAG`.
- A finalização não devolve ao estoque os itens já reservados pelo carrinho.
- Ajustada a validação de estoque ao aumentar/adicionar quantidades.
- Removido SQL de teste inválido e corrigida a view de cartões.
