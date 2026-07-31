# Aviso legal e uso responsável

## Finalidade do projeto

Este repositório foi desenvolvido como **projeto de portfólio**, para demonstrar competências técnicas em:

- Automação web com Selenium;
- Integração com APIs privadas (instabot);
- Arquitetura de software (separação entre configuração, regras de negócio e motores de execução);
- Boas práticas de engenharia: validação de configuração com Pydantic, testes automatizados, logging estruturado, controle de taxa (*rate limiting*) e persistência de estado.

Não é um produto comercial pronto para uso em produção contra contas reais em larga escala.

## Termos de Uso do Instagram

O Instagram proíbe explicitamente o uso de bots e ferramentas de automação de terceiros para curtir, seguir, comentar ou interagir em nome de um usuário. Consulte os [Termos de Uso](https://help.instagram.com/581066165581870) e as [Diretrizes da Comunidade](https://help.instagram.com/477434105621119) da plataforma.

Usar este bot pode resultar em:

- Bloqueios temporários de ação ("action blocked");
- Exigência de verificação de segurança (checkpoint / 2FA forçado);
- Suspensão ou banimento permanente da conta;
- Degradação do alcance orgânico do perfil.

## Recomendações

1. **Nunca use em uma conta principal ou de um cliente sem autorização explícita e ciência dos riscos.** Prefira uma conta de testes.
2. **Comece sempre em `dry_run: true`** para validar a configuração antes de executar ações reais.
3. **Mantenha os limites (`limits`) conservadores.** Os valores padrão em `config/settings.yaml` já são moderados — aumentá-los eleva o risco de bloqueio.
4. **Respeite os horários configurados** (`schedule`) para simular um padrão de uso mais humano.
5. **Não use comentários genéricos em massa** como estratégia de spam. Isso prejudica outros usuários e a experiência da plataforma.
6. **Você é responsável** pelas contas e conteúdos com os quais o bot interage.

## Isenção de responsabilidade

O código é fornecido "como está", sem garantias de qualquer tipo. O autor não se responsabiliza por bloqueios, banimentos, perdas de dados ou quaisquer danos decorrentes do uso deste software. Ao utilizá-lo, você concorda em assumir todos os riscos envolvidos.
