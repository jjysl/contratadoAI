# Relatório resumido — contratado.ai

## Descrição

O contratado.ai é um SaaS fictício para análise de currículos com IA. O usuário pode testar a análise rapidamente sem cadastro, recebendo nota ATS, pontos fortes e pontos de melhoria. Após o resultado, ele pode criar uma conta para salvar a análise no histórico.

## Funcionalidades

- Página inicial com upload/colagem de currículo.
- Análise gratuita sem cadastro.
- Cadastro, login e logout.
- Área autenticada com histórico.
- CRUD de análises salvas.
- Página Premium e checkout.
- Preferência de tema salva em cookie.
- Contador de análises rápidas salvo em cookie.

## Banco de Dados

SQLite com as tabelas principais:

- `user`: usuários cadastrados.
- `resume_analysis`: análises de currículo salvas.
- `premium_purchase`: compras Premium simuladas.

## Vulnerabilidade escolhida

Falha de lógica de negócio por manipulação de parâmetro de preço no checkout Premium.

No modo vulnerável, o servidor aceita o campo `price_cents` enviado pelo formulário HTML. Como esse campo fica no navegador, o atacante consegue alterar o valor pelo DevTools antes de enviar o formulário.

## Ataque demonstrado

1. Usuário logado entra no checkout Premium.
2. Abre o DevTools.
3. Altera o hidden input `price_cents` de `1990` para `1`.
4. Envia o formulário.
5. O sistema registra a compra e libera Premium por R$ 0,01.

## Impacto

O atacante consegue pagar um valor diferente do preço real do plano. Em um SaaS real, isso causaria prejuízo financeiro e liberação indevida de funcionalidades pagas.

## Correção

O backend não deve confiar no preço enviado pelo cliente. O valor correto deve vir do servidor, de uma constante, banco de dados ou integração segura com gateway de pagamento.

Correção aplicada no projeto quando `SECURE_CHECKOUT=1`:

```python
price_cents = current_app.config["PREMIUM_PRICE_CENTS"]
```

Assim, mesmo que o usuário altere o HTML, o servidor ignora o valor manipulado.

## Como rodar

```bash
docker compose up --build
```

Acesse `http://localhost:5000`.
