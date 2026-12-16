<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

## Desenvolvimento com IA

**IA-01 · Limite o acesso do assistente.** Use um ambiente isolado, dados sintéticos, permissões mínimas e credenciais de teste com validade curta. Mantenha chaves reais, arquivos de ambiente, cópias de bancos, logs de clientes e certificados privados fora do contexto da IA. Revise o que extensões e conectores podem ler, executar e transmitir. Não use modos de aprovação automática de comandos fora do ambiente isolado. O agente nunca recebe credenciais de produção.

**IA-02 · Trate sugestões como código em revisão.** Antes de executar comandos ou instalar pacotes, confira origem, nome exato, mantenedor, versão, scripts de instalação e necessidade. A IA pode sugerir pacotes que não existem. Um atacante pode registrar esse nome depois, então confirme no registro oficial que o pacote existe há tempo razoável, tem mantenedor conhecido e uso real. Conteúdo de páginas, issues, documentos, saídas de ferramentas e arquivos de regras do agente vindos de terceiros (como `AGENTS.md`, `CLAUDE.md` ou `.cursorrules`) pode conter instruções indevidas, inclusive em caracteres invisíveis. Ele não concede permissão para acessar segredos, alterar infraestrutura ou publicar.

**IA-03 · Preserve as proteções existentes.** Não aceite correções que resolvam erros liberando todas as origens, tornando arquivos públicos, usando uma chave administrativa no cliente, ignorando certificados, relaxando políticas do banco ou apagando testes. Corrija a causa e acrescente um teste de regressão.

**IA-04 · Revise a mudança completa.** Confira o código alterado, dependências, arquivos de configuração, migrações, permissões e automações. Exija revisão humana antes de publicar mudanças em autenticação, dados, cobranças ou privilégios. Separe a aprovação de produção da execução automática do agente.

**IA-05 · Se o produto também usa IA**, limite os dados consultados às permissões do usuário atual. Valide argumentos e saídas no servidor. Restrinja ferramentas por ação e exija confirmação vinculada aos detalhes antes de transferir valores, apagar dados ou compartilhar arquivos. O texto gerado pelo modelo não autoriza operações.

### Texto para incluir no pedido ao assistente

> Leia ATLAS_DE_CIBERSEGURANCA.md (ou use a skill `atlas`) antes de alterar o projeto. Identifique as regras aplicáveis, os dados envolvidos e as ações que devem ser recusadas. Faça a menor mudança que resolva o problema sem enfraquecer as proteções. Use somente dados fictícios e serviços de teste. Inclua testes de sucesso, recusa e repetição quando houver efeitos persistentes. Ao concluir, informe os arquivos alterados, os IDs das regras atendidas, os testes executados e o que ficou sem verificação. Não publique nem altere produção por conta própria. Antes de instalar qualquer pacote novo, informe nome exato, versão e motivo e aguarde aprovação. Quando o pedido incluir uma revisão completa, percorra os 30 itens e entregue o relatório de segurança conforme AUD-01 a AUD-03.

