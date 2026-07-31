# Referência de configuração

## `.env` — credenciais

| Variável              | Descrição                        |
|------------------------|------------------------------------|
| `INSTAGRAM_USERNAME`   | Usuário da conta do Instagram      |
| `INSTAGRAM_PASSWORD`   | Senha da conta do Instagram        |

Nunca coloque credenciais em `config/settings.yaml` — o arquivo `.env` é ignorado pelo Git (`.gitignore`), enquanto `settings.yaml` é versionado.

## `config/settings.yaml`

### Raiz

| Campo      | Tipo   | Padrão               | Descrição                                              |
|------------|--------|------------------------|----------------------------------------------------------|
| `engine`   | string | `selenium`             | Motor de automação: `selenium` ou `instabot`             |
| `headless` | bool   | `true`                 | Roda o navegador Selenium sem interface gráfica          |
| `dry_run`  | bool   | `false`                | Se `true`, simula as ações sem executá-las de verdade    |
| `timezone` | string | `America/Sao_Paulo`    | Fuso horário usado para avaliar as janelas de `schedule` |

### `schedule` (lista de janelas)

Cada item define um bloco de dias + horário em que o bot tem permissão para agir. Fora de todas as janelas, o bot fica em espera.

```yaml
schedule:
  - days: [mon, tue, wed, thu, fri]
    start: "08:00"
    end: "12:00"
```

| Campo   | Tipo          | Descrição                                              |
|---------|---------------|-----------------------------------------------------------|
| `days`  | lista de dias | `mon`, `tue`, `wed`, `thu`, `fri`, `sat`, `sun`            |
| `start` | `"HH:MM"`     | Início da janela (hora local do `timezone` configurado)   |
| `end`   | `"HH:MM"`     | Fim da janela                                              |

### `actions`

| Campo               | Tipo | Padrão  | Descrição                                       |
|---------------------|------|---------|----------------------------------------------------|
| `like`               | bool | `true`  | Habilita curtidas automáticas                      |
| `follow`             | bool | `true`  | Habilita seguir automaticamente                    |
| `comment`            | bool | `false` | Habilita comentários automáticos                   |
| `unfollow.enabled`   | bool | `false` | Habilita deixar de seguir contas que o bot seguiu  |
| `unfollow.after_days`| int  | `3`     | Dias de espera antes de deixar de seguir           |

### `targets`

| Campo               | Tipo         | Descrição                                                |
|---------------------|--------------|-------------------------------------------------------------|
| `hashtags`          | lista de str | Hashtags usadas para buscar posts (curtir/comentar)          |
| `usernames`         | lista de str | Perfis específicos para seguir                               |
| `posts_per_source`  | int          | Quantos posts buscar por hashtag a cada ciclo                |

### `comments`

| Campo             | Tipo         | Descrição                                                      |
|-------------------|--------------|---------------------------------------------------------------------|
| `templates`       | lista de str | Textos possíveis para os comentários automáticos (escolha aleatória) |
| `blocklist_words` | lista de str | Templates contendo qualquer uma destas palavras são ignorados       |

### `limits`

Controlam o ritmo do bot para reduzir o risco de bloqueio — veja [`docs/AVISO_LEGAL.md`](AVISO_LEGAL.md).

| Campo                 | Tipo  | Padrão | Descrição                                                |
|------------------------|-------|--------|--------------------------------------------------------------|
| `likes_per_hour`       | int   | 30     | Máximo de curtidas por hora                                  |
| `likes_per_day`        | int   | 200    | Máximo de curtidas por dia                                   |
| `follows_per_hour`     | int   | 15     | Máximo de novos seguidos por hora                             |
| `follows_per_day`      | int   | 100    | Máximo de novos seguidos por dia                               |
| `unfollows_per_day`    | int   | 100    | Máximo de "deixar de seguir" por dia                          |
| `comments_per_hour`    | int   | 10     | Máximo de comentários por hora                                |
| `comments_per_day`     | int   | 60     | Máximo de comentários por dia                                 |
| `delay_seconds_min`    | float | 20     | Menor pausa (segundos) entre ações consecutivas               |
| `delay_seconds_max`    | float | 75     | Maior pausa (segundos) entre ações consecutivas               |
| `long_break_every`     | int   | 40     | A cada N ações, faz uma pausa mais longa                       |
| `long_break_seconds`   | [min, max] | [300, 900] | Intervalo (segundos) da pausa longa                    |

## Flags de linha de comando (`python main.py`)

| Flag         | Descrição                                                        |
|--------------|----------------------------------------------------------------------|
| `--config`   | Caminho do arquivo YAML de configuração (padrão: `config/settings.yaml`) |
| `--once`     | Executa um único ciclo e encerra, em vez de rodar continuamente       |
| `--dry-run`  | Força `dry_run: true`, ignorando o valor do YAML                      |
