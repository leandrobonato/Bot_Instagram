# Guia de uso

## Pré-requisitos

- Python 3.11 ou superior
- Google Chrome instalado (necessário apenas para o motor `selenium`)
- Uma conta do Instagram — recomenda-se fortemente uma **conta de testes**, não a conta principal (veja [`AVISO_LEGAL.md`](AVISO_LEGAL.md))

## Instalação

```bash
git clone <url-do-repositorio>
cd Bot_Instagram

python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

pip install -r requirements.txt
```

> A biblioteca `instabot` é antiga e pode falhar ao instalar em versões recentes do Python devido a dependências travadas. Se isso ocorrer e você só precisar do motor Selenium, remova a linha `instabot` de `requirements.txt` antes de instalar.

## Configuração das credenciais

```bash
copy .env.example .env        # Windows
# cp .env.example .env        # Linux/Mac
```

Edite `.env` com o usuário e a senha da conta:

```
INSTAGRAM_USERNAME=sua_conta_de_testes
INSTAGRAM_PASSWORD=sua_senha
```

## Ajustando as regras

Edite `config/settings.yaml`: hashtags-alvo, perfis para seguir, horários permitidos, templates de comentário e limites de segurança. Referência completa de cada campo em [`CONFIGURACAO.md`](CONFIGURACAO.md).

## Executando

### 1. Simulação (recomendado antes de rodar de verdade)

```bash
python main.py --dry-run --once
```

Executa um ciclo completo — respeitando horário, limites e histórico — mas sem realizar nenhuma ação real no Instagram. Ideal para validar a configuração e observar os logs.

### 2. Um único ciclo real

```bash
python main.py --once
```

### 3. Execução contínua

```bash
python main.py
```

O processo roda indefinidamente, executando um ciclo sempre que estiver dentro de uma janela de `schedule`, e aguardando nos períodos fora dela. Interrompa com `Ctrl+C` (o navegador é fechado corretamente e os cookies são salvos).

## Observando a execução

- **Console e `logs/bot.log`**: log detalhado de cada etapa.
- **`data/actions.csv`**: uma linha por ação executada (curtida, seguida, comentário, unfollow), com status e timestamp — útil para acompanhar o crescimento do perfil.

## Solução de problemas

| Sintoma                                                          | Causa provável e solução                                                                 |
|-------------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| `RuntimeError: Não foi possível confirmar o login`                | O Instagram pediu uma verificação de segurança (checkpoint). Faça login manualmente em um navegador comum uma vez para liberar o dispositivo, depois rode o bot novamente. |
| Pede código de verificação no terminal                            | Conta com 2FA ativado. Digite o código recebido por SMS/app quando solicitado.              |
| `ImportError` ao usar `engine: instabot`                          | A biblioteca `instabot` não instalou corretamente. Use `engine: selenium` ou reinstale com uma versão de Python compatível (3.9–3.11 costuma ser mais estável para essa lib). |
| Selenium não abre o Chrome / erro de driver                       | Verifique se o Google Chrome está instalado; o `webdriver-manager` baixa o driver compatível automaticamente na primeira execução. |
| Bot não faz nada e só loga "Fora da janela de horário configurada" | Ajuste `schedule` em `config/settings.yaml` para incluir o dia/horário atual, ou aguarde a próxima janela. |

## Reiniciando o estado

Para "zerar" o histórico (permitir curtir/seguir/comentar os mesmos alvos novamente) ou os limites de taxa, apague os arquivos correspondentes em `data/` (`history.json`, `rate_state.json`). Isso não afeta a conta do Instagram, apenas o controle interno do bot.
