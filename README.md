# contratado.ai — SaaS Flask vulnerável para CP de Coding for Security

Aplicação web estilo SaaS que analisa currículos com uma "IA" simulada, permite usar o serviço rapidamente sem cadastro e, depois do resultado, oferece criação de conta para salvar histórico e desbloquear Premium.

## O que o projeto atende

- Flask com Blueprints: `main`, `auth`, `dashboard`, `premium`.
- Flask Extensions: Flask-Login e Flask-SQLAlchemy.
- SQLite como banco de dados.
- Autenticação com cadastro, login e logout.
- Área protegida: `/app` e compra Premium.
- CRUD completo da entidade `ResumeAnalysis`:
  - CREATE: criar/analisar currículo logado.
  - READ: listar/ver análises.
  - UPDATE: editar título/texto da análise.
  - DELETE: apagar análise.
- Cookies:
  - sessão/login via Flask/Flask-Login;
  - cookie `theme` para preferência visual;
  - cookie `trial_count` para contador de análises rápidas sem conta.
- Rotas GET e POST com formulários e redirecionamentos.
- Vulnerabilidade proposital: **falha de lógica de negócio / manipulação de preço no Premium**.
- Container obrigatório: Dockerfile + docker-compose.

## Como rodar com Docker

```bash
docker compose up --build
```

Abra:

```text
http://localhost:5000
```

Na primeira execução o banco SQLite é criado automaticamente em `instance/contratado.sqlite3`.

## Fluxo de uso rápido

1. Abra a página inicial.
2. Cole um currículo ou envie um `.txt`, `.pdf` ou `.docx`.
3. Clique em **Fazer análise grátis**.
4. Veja a nota, pontos fortes e pontos de atenção sem criar conta.
5. Depois do resultado, clique em **Criar conta e salvar análise**.
6. Ao cadastrar, a análise feita como visitante é salva no histórico do usuário.

## Demonstração da vulnerabilidade

A vulnerabilidade está no checkout Premium. No modo vulnerável, o backend confia no campo escondido `price_cents` enviado pelo formulário:

```html
<input type="hidden" name="price_cents" value="1990">
```

Ataque didático:

1. Crie uma conta e faça login.
2. Acesse `/premium/checkout`.
3. Abra o DevTools do navegador.
4. Inspecione o formulário.
5. Altere o campo escondido:

```html
<input type="hidden" name="price_cents" value="1">
```

6. Clique em **Confirmar compra**.
7. O sistema concede Premium por R$ 0,01.

Impacto: o atacante compra um plano de R$ 19,90 por qualquer valor alterado no cliente.

## Correção ao vivo

Opção rápida para apresentar a correção: no `docker-compose.yml`, altere:

```yaml
environment:
  SECURE_CHECKOUT: "0"
```

para:

```yaml
environment:
  SECURE_CHECKOUT: "1"
```

Depois rode:

```bash
docker compose down
docker compose up --build
```

Com `SECURE_CHECKOUT=1`, o backend ignora o preço vindo do navegador e usa sempre o valor definido no servidor:

```python
price_cents = current_app.config["PREMIUM_PRICE_CENTS"]
```

Ou seja, mesmo que o usuário altere `price_cents` no DevTools, a compra será registrada com R$ 19,90.

## Login de teste

Você pode criar qualquer conta pela interface. Não há conta padrão.

## Observação importante

Este projeto é propositalmente vulnerável para fins didáticos. Não coloque esta versão em produção com `SECURE_CHECKOUT=0`.
