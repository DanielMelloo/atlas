<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

## Permissões e isolamento

**ACL-01 · Negue por padrão.** Mantenha uma matriz de ações permitidas por papel, organização, recurso e estado. Valide no servidor a cada solicitação, inclusive em rotas administrativas, buscas, operações em lote, exportações, conexões em tempo real e tarefas agendadas. Esconder um botão ou usar um identificador difícil de adivinhar não restringe o acesso.

**ACL-02 · Confira a propriedade do recurso.** Por padrão, cada usuário só lê e modifica os próprios dados. Compartilhamento exige uma permissão explícita por recurso e ação. Obtenha a identidade da sessão validada e confirme a associação ativa à organização selecionada. Filtre leituras e alterações pelo escopo autorizado, inclusive nos registros relacionados. Inclua organização, usuário e permissões relevantes nas chaves de cache. Revalide o acesso antes de executar tarefas adiadas e entregar resultados.

**ACL-03 · Controle cada campo.** Defina listas explícitas de campos aceitos e retornados por operação. Uma edição de perfil não pode gravar `role`, `tenant_id`, `saldo`, `plano` ou `email_verificado`. Exclua hashes, tokens, dados internos e informações pessoais desnecessárias das respostas, mesmo quando a tela não os exibir.

**ACL-04 · Restrinja a administração.** Exija sessão válida, MFA concluído e permissão administrativa específica no servidor para cada tela, rota de API e ação do painel. Bloqueie o acesso direto de usuários comuns. Separe suporte, financeiro e administração técnica. Acesso excepcional a uma conta deve ser temporário, justificado e auditado, preservando a identidade do operador. Exija nova autenticação para ações críticas e dupla aprovação para operações de alto impacto definidas pela equipe.

**Exemplo de política para um pedido** — Adapte esta matriz ao negócio e transforme cada linha em testes de permissão e recusa.

| Identidade | Consultar | Alterar | Reembolsar |
| --- | --- | --- | --- |
| Visitante | Negado | Negado | Negado |
| Comprador | Somente o próprio pedido | Cancelar quando permitido | Pode solicitar, sem executar |
| Outro comprador | Negado | Negado | Negado |
| Suporte | Campos mínimos do atendimento atribuído | Anotações de suporte | Negado |
| Financeiro | Pedidos de sua organização | Somente ações financeiras autorizadas | Dentro do limite e com auditoria |

## Banco de dados

**BD-01 · Separe privilégios.** Restrinja o acesso de rede ao banco e exija conexões criptografadas com validação do certificado. Nenhum banco, cache, fila, mecanismo de busca ou painel de administração de dados (como PostgreSQL, MySQL, MongoDB, Redis ou Elasticsearch) deve aceitar conexões da internet, e todos exigem senha forte mesmo na rede interna. Use identidades distintas para a aplicação, migrações, leitura analítica e backups. A aplicação opera sem privilégios de administrador, criação de usuários ou alteração do esquema.

**BD-02 · Parametrize consultas.** Use parâmetros ou métodos seguros do ORM, inclusive em relatórios e SQL manual. Para nomes de colunas, direção de ordenação e outros itens que não aceitam parâmetros, mapeie opções permitidas no servidor. Não use funções de SQL bruto do ORM com texto montado por concatenação ou interpolação. Em bancos de documentos, valide tipos e construa filtros com operadores definidos pela aplicação.

**BD-03 · Proteja as regras no próprio banco.** Use chaves estrangeiras, restrições de unicidade, campos obrigatórios e limites de domínio. Garanta que vínculos entre registros respeitem a organização. Use transações, alterações condicionais ou bloqueios para que duas operações concorrentes não gastem o mesmo saldo, convite, estoque ou cupom.

**BD-04 · Verifique o acesso direto.** Se o cliente usa uma API de dados, como no Supabase, ative segurança por linha (RLS) ou regras equivalentes em cada recurso exposto. Controle leitura, inclusão, alteração e exclusão, incluindo os valores novos. Revise funções, views e arquivos. No PostgreSQL, proprietários e papéis com `BYPASSRLS` podem escapar dessas políticas. Teste com as identidades reais do aplicativo. Chaves de serviço privilegiadas ficam apenas no servidor.

**BD-05 · Prepare migrações seguras.** Versione alterações, revise permissões de novas tabelas e ensaie com volume representativo em ambiente isolado. Para mudanças destrutivas, valide a recuperação antes de executar. Prefira criar a nova estrutura, migrar, conferir a integridade e só então remover a antiga.

