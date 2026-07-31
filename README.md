# Bot_Instagram

Bot de automação para Instagram escrito em Python, com motor duplo (**Selenium** e **instabot**), regras de segurança configuráveis (limites por hora/dia, pausas humanizadas) e agendamento por dias/horários definidos pelo usuário. Projeto de portfólio para demonstrar arquitetura de automação web, boas práticas de engenharia (configuração validada, testes automatizados, logging estruturado) e organização de código em Python.

> ⚠️ **Aviso importante**: automatizar curtidas, seguidas e comentários viola os [Termos de Uso do Instagram](https://help.instagram.com/581066165581870) e pode levar a limitações ou banimento da conta. Este projeto tem finalidade **educacional e demonstrativa de portfólio**. Use por sua conta e risco, preferencialmente em uma conta de testes, com limites conservadores. Veja [`docs/AVISO_LEGAL.md`](docs/AVISO_LEGAL.md) para detalhes.

## Funcionalidades

- **Curtidas automáticas** em posts recentes de hashtags configuráveis.
- **Seguir automaticamente** perfis definidos pelo usuário (lista de alvos).
- **Comentários automáticos** a partir de um banco de templates, com filtro de palavras bloqueadas.
- **Deixar de seguir** (unfollow) automático, após N dias, apenas contas que o próprio bot seguiu.
- **Regras de horário**: o bot só age dentro das janelas de dias/horas definidas em `config/settings.yaml`.
- **Limites de segurança**: limites por hora e por dia para cada ação, com persistência em disco (sobrevivem a reinícios).
- **Pausas humanizadas**: atrasos aleatórios entre ações e pausas mais longas periódicas, para reduzir o padrão robótico de uso.
- **Histórico anti-duplicação**: evita curtir/seguir/comentar o mesmo alvo duas vezes.
- **Modo `dry-run`**: simula um ciclo completo sem executar nenhuma ação real no Instagram.
- **Dois motores intercambiáveis**: `selenium` (navegador real, mais resiliente) ou `instabot` (API privada, mais leve).
- **Log de ações em CSV** (`data/actions.csv`) para acompanhar o crescimento do perfil ao longo do tempo.

## Stack tecnológica

| Categoria         | Tecnologia                          |
|-------------------|--------------------------------------|
| Linguagem         | Python 3.11+                         |
| Automação web     | Selenium + webdriver-manager         |
| API privada       | instabot                             |
| Validação/config  | Pydantic v2 + PyYAML + python-dotenv |
| Testes            | pytest                               |

## Arquitetura

```
main.py
  └── igbot/cli.py          orquestra o ciclo: schedule → ações → rate limit → delay
        ├── config.py       carrega e valida config/settings.yaml + .env
        ├── scheduler.py    decide se o bot pode agir agora
        ├── safety.py       limites por hora/dia + pausas humanizadas
        ├── session_state.py histórico anti-duplicação e fila de unfollow
        ├── logger.py       logs em arquivo + CSV de ações
        ├── engines/        implementações intercambiáveis (Selenium / instabot)
        └── actions/        curtir, seguir, comentar, deixar de seguir
```

## Início rápido

```bash
# 1. Ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# 2. Dependências
pip install -r requirements.txt

# 3. Credenciais
copy .env.example .env        # Windows
# cp .env.example .env        # Linux/Mac
# edite .env com seu usuário e senha do Instagram

# 4. Ajuste as regras em config/settings.yaml
#    (hashtags, horários, limites, templates de comentário)

# 5. Rodar em modo de simulação (não executa nada de verdade)
python main.py --dry-run --once

# 6. Rodar de verdade, um único ciclo
python main.py --once

# 7. Rodar continuamente, respeitando os horários configurados
python main.py
```

Guia completo de instalação, uso e solução de problemas em [`docs/GUIA_DE_USO.md`](docs/GUIA_DE_USO.md). Referência de todos os campos de configuração em [`docs/CONFIGURACAO.md`](docs/CONFIGURACAO.md).

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

Cobrem: parsing/validação de configuração, janelas de horário, limitador de taxa (persistência inclusa) e histórico de estado — sem depender de rede ou de uma conta real do Instagram.

## Estrutura do projeto

```
Bot_Instagram/
├── main.py
├── config/settings.yaml
├── .env.example
├── igbot/
│   ├── config.py, scheduler.py, safety.py, session_state.py, logger.py, cli.py
│   ├── engines/ (base.py, selenium_engine.py, instabot_engine.py)
│   └── actions/ (like.py, follow.py, comment.py, unfollow.py)
├── tests/
└── docs/
```

## Roadmap

- Suporte a proxies rotativos por conta.
- Dashboard web para visualizar `data/actions.csv`.
- Estratégia de targeting por seguidores de contas concorrentes.

## Licença

Projeto disponibilizado para fins de portfólio. Sem garantias — veja o [aviso legal](docs/AVISO_LEGAL.md).
