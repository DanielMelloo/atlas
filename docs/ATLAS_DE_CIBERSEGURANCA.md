# Atlas de cibersegurança para aplicações e servidores

**Edição 2.1 · 16/12/2026 · Desenvolvimento com IA, infraestrutura, pagamentos e resposta a incidentes**

**Revisar até 16/12/2027.** Leis, resoluções da ANPD, leiautes fiscais e padrões técnicos mudam. Depois dessa data, confira as referências antes de confiar nos prazos e números deste atlas.

[116 regras](#como-usar) · [51 ameaças](#catálogo-de-ameaças) · [13 procedimentos de resposta](#resposta-a-incidentes) · [56 verificações](#testes-de-aceitação) · [10 critérios de publicação](#bloqueios-de-publicação) · [O que mudou na 2.1](#histórico-de-versões)

Este atlas acompanha uma aplicação conectada à internet, do computador de quem programa até a recuperação depois de um incidente. Use-o para orientar o assistente de código, revisar mudanças, configurar a produção e responder a alertas. Inclui orientações para o Brasil. Adapte os controles ao risco, à arquitetura e aos contratos do produto. Nenhuma lista garante segurança total.

| O que você precisa fazer agora? | Comece aqui |
| --- | --- |
| Recebi um alerta ou vi algo estranho | [Triagem e resposta](#resposta-a-incidentes) · [Quando bloquear](#quando-avisar-limitar-ou-interromper) |
| Quero entender um tipo de ataque e como me proteger | [Catálogo de ameaças](#catálogo-de-ameaças) · [Glossário](#glossário) |
| Estou planejando a aplicação | [Mapa do sistema](#mapa-do-sistema) · [Inventário e riscos](#inventário-e-riscos) |
| Vou pedir uma mudança à IA | [Instrução pronta](#texto-para-incluir-no-pedido-ao-assistente) · [Regras para desenvolvimento](#desenvolvimento-com-ia) |
| Estou configurando a hospedagem ou o celular | [Proteção por ambiente](#proteção-por-ambiente) · [Alertas ao dono](#alertas-ao-dono-e-bloqueios) |
| Preciso organizar o acompanhamento de produção | [Operação e incidentes](#operação-e-incidentes) · [Frequência das revisões](#frequência-sugerida) |
| Quero conferir as proteções essenciais | [30 itens de segurança](#30-itens-de-segurança) · [Revisão e relatório](#revisão-de-segurança-e-relatório) |
| Vendo para consumidores, emito nota ou trato dados pessoais | [LGPD](#privacidade-e-lgpd) · [Obrigações legais e fiscais](#obrigações-legais-e-fiscais-no-brasil) |
| Preciso liberar uma versão | [Bloqueios](#bloqueios-de-publicação) · [Testes](#testes-de-aceitação) · [Registro](#registro-da-versão) |
| Quero revisar os padrões de segurança | [Mapa OWASP](#mapa-owasp) · [Referências](#referências) |

**Regra central** — Antes de uma operação protegida, o servidor deve saber quem está agindo, sobre qual recurso, com qual permissão e em qual estado da operação. Se não conseguir confirmar qualquer um desses pontos, deve recusar a ação ou deixá-la pendente, sem conceder acesso, crédito ou produto.

## Como usar

1. Antes de programar, descreva o fluxo, os dados envolvidos, quem pode executar cada ação e o que pode dar errado. Escolha as regras aplicáveis.
2. Na revisão, associe os identificadores das regras a testes ou evidências de configuração. Use dados fictícios e o ambiente de testes do provedor.
3. Antes de publicar, confira os [bloqueios](#bloqueios-de-publicação), execute os [testes de aceitação](#testes-de-aceitação) e preencha o [registro da versão](#registro-da-versão).

Os códigos em negrito identificam regras, como **PAG-05**. As verificações vão de T01 a T56 e os procedimentos de resposta vão de P01 a P13. Use a busca do editor para saltar até qualquer código. Um mesmo incidente pode exigir vários procedimentos.

**Exemplo de uso** — Se um cliente relata que pagou duas vezes, siga [P05](#p05-incidente-financeiro) para conferir os registros antes de movimentar dinheiro. Depois revise [PAG-03 e PAG-06](#pagamentos) e execute [T14 e T16](#testes-de-aceitação) com dados de teste para verificar a correção.

| Para revisar | Consulte |
| --- | --- |
| Desenvolvimento | [Uso de IA](#desenvolvimento-com-ia) · [Instrução para o assistente](#texto-para-incluir-no-pedido-ao-assistente) |
| Acesso | [Login](#cadastro-e-login) · [Recuperação](#recuperação-e-alteração-de-conta) · [Sessões](#sessões-e-login-externo) · [Permissões](#permissões-e-isolamento) |
| Dados e transações | [Banco](#banco-de-dados) · [Web e API](#web-api-e-arquivos) · [Injeção e adulteração do payload](#injeção-de-código-e-adulteração-de-requisições) · [Pagamentos](#pagamentos) |
| Acesso suspeito | [Alertas ao dono](#alertas-ao-dono-e-bloqueios) · [Quando bloquear ou isolar](#quando-avisar-limitar-ou-interromper) |
| Produção | [Infraestrutura](#infraestrutura-e-entrega) · [LGPD](#privacidade-e-lgpd) · [Legal e fiscal](#obrigações-legais-e-fiscais-no-brasil) · [Operação](#operação-e-incidentes) · [Referências](#referências) |
| Pessoas e serviços | [Dispositivos e suporte](#pessoas-e-dispositivos) · [Rede e domínio](#rede-domínio-e-correio) · [Nuvem](#nuvem-e-servidores) · [Fornecedores](#fornecedores-e-cadeia-de-software) |
| Tecnologias | [Criptografia](#criptografia-e-chaves) · [APIs e filas](#apis-e-filas) · [Aplicativos móveis](#aplicativos-móveis) · [IA no produto](#ia-no-produto) · [Dados](#circulação-dos-dados) · [Continuidade](#continuidade-do-serviço) |

## Mapa do sistema

Leia cada seta como uma passagem que precisa de identidade, limites e registro. A ilustração mostra uma arquitetura possível. Serviços pequenos podem reunir vários componentes no mesmo processo, mantendo as verificações.

```text
 Cliente web ou celular                          Operador com MFA
         | HTTPS                                         |
         v                                               v
 Proteção de entrada e limites                 Acesso administrativo
         |                                               |
         v                                               v
 API e regras de negócio <-----------> Identidade e permissões
    |           |             |
    |           |             +-----> Provedor de pagamentos
    |           |                      | evento autenticado
    |           |                      v
    |           +-----> Fila <---- Validação do evento
    |                     |
    v                     v
 Banco e arquivos <---- Processamento e conciliação
    |
    +-----> Cópias isoladas e restauração testada

 Aplicação + nuvem + rede + banco -----> Monitor externo -----> Dono e plantão
 Repositório -----> Construção isolada -----> Versão aprovada -----> Produção
```

| Fronteira | Pergunta que precisa de resposta | Onde verificar |
| --- | --- | --- |
| Dispositivo → API | A pessoa pode agir sobre este recurso com esses dados? | ACL-01 a ACL-03, VAL-01 a VAL-05 |
| API → banco | A identidade usada pelo processo só alcança os registros necessários? | BD-01 a BD-04 |
| Serviço → serviço | A origem é conhecida e a permissão é suficiente apenas para essa tarefa? | WEB-07, CLD-01, API-03 |
| Loja → provedor → loja | Este dinheiro entrou na conta certa e já gerou entrega? | PAG-03 a PAG-08 |
| Venda → nota fiscal | A nota corresponde a uma venda confirmada e foi emitida uma única vez? | FIS-01, FIS-02 |
| Pessoa ou IA → produção | Qual mudança foi aprovada e qual versão foi instalada? | IA-01 a IA-04, INF-05, DEV-02 |
| Produção → monitoramento | Um problema no sistema principal pode silenciar o aviso? | MON-03, MON-08 |
| Backup → serviço restaurado | Dados, permissões e saldos continuam coerentes após a volta? | OPS-03, RES-02 |

### Inventário e riscos

**GOV-01 · Saiba o que precisa proteger.** Liste domínio, DNS, e-mail de recuperação, repositórios, automações, contas de nuvem, ambientes, versões de API, bancos, arquivos, integrações, máquinas administrativas, chaves, backups e meios de pagamento. Para cada item, registre responsável, finalidade, exposição, acessos, tipo de dado, dependências e data de revisão. Referencie o cofre sem copiar segredos.

**GOV-02 · Modele os riscos antes de implementar.** Desenhe o caminho de cada dado importante. Em cada passagem, pergunte quem poderia agir com identidade indevida, alterar algo, negar uma ação, ler informação privada, interromper o serviço ou obter privilégios. Registre o pior efeito plausível, o controle preventivo, como perceber a falha e como voltar ao estado correto.

**GOV-03 · Dê destino aos riscos.** Classifique por impacto sobre pessoas, dinheiro, sigilo, integridade e disponibilidade, considerando exposição e evidência de abuso. Atribua responsável e prazo. Documente exceções temporárias, controle compensatório, aprovador e data de reavaliação. Mantenha um canal de comunicação de falhas com triagem, retorno e acompanhamento até a correção verificada, e publique o contato em `/.well-known/security.txt` com data de expiração revisada.

**Exemplo de registro de risco**

| Ativo e responsável | Evento e impacto | Prevenção | Detecção | Recuperação e prova |
| --- | --- | --- | --- | --- |
| Conta de hospedagem · dono | Acesso indevido permite trocar a versão em produção | MFA resistente a phishing e privilégios temporários | Aviso de cada acesso e comparação da versão publicada | P01 e P08, validar com T23 e T34 |
| Pedidos · financeiro | Duas notificações geram crédito duplicado | Unicidade e confirmação com o provedor | Conciliação por pedido e recebimento | P05, validar com T16 e T17 |
| Arquivos · responsável por dados | Um cliente recebe documento de outra empresa | Autorização por objeto e armazenamento privado | Acesso divergente do escopo do cliente | P04, validar com T08 e T13 |

Use as seis funções do [NIST CSF 2.0](https://www.nist.gov/itl/smallbusinesscyber/nist-cybersecurity-framework-0) para revisar o conjunto. **Governar** define decisões e responsáveis. **Identificar** localiza ativos e riscos. **Proteger** reduz a chance de dano. **Detectar** revela desvios. **Responder** contém o impacto. **Recuperar** devolve o serviço em condições verificadas.

## Bloqueios de publicação

**Suspenda a publicação se algum item aplicável estiver pendente ou sem evidência.** Uma tela funcionando demonstra apenas o caminho esperado. Confira também o que acontece quando o pedido é recusado, repetido ou interrompido.

- [ ] As rotas protegidas rejeitam acessos sem permissão, inclusive entre usuários da mesma empresa. Arquivos, exportações e tarefas em segundo plano seguem a mesma política.
- [ ] Cadastro, login, recuperação, troca de e-mail e segundo fator foram validados. Sessões revogadas perderam acesso.
- [ ] O banco e o armazenamento têm permissões mínimas. O pacote público não expõe arquivos sensíveis ou credenciais. A varredura do histórico Git está documentada e todo segredo que vazou foi substituído e revogado.
- [ ] Os testes de injeção e adulteração do conteúdo enviado pelo cliente confirmam que entradas indevidas não executam código nem alteram permissões, preços, saldos ou outras contas.
- [ ] O servidor calcula os valores e confirma o pagamento com o provedor. Só aceita avisos de pagamento com assinatura válida ou os usa apenas como gatilho de consulta autenticada ao provedor. Tentativas repetidas, concorrentes ou fora de ordem não duplicam cobrança, entrega, crédito ou estorno.
- [ ] Produção exige HTTPS, origem autorizada, cabeçalhos de segurança e configuração validada. Depuração, contas padrão e atalhos de teste estão desativados. Uma varredura externa confirmou que só as portas previstas estão abertas e que banco, cache e SSH por senha não são alcançáveis pela internet.
- [ ] A equipe revisou as mudanças críticas e os resultados dos testes. Não há falha crítica ou alta aplicável sem correção ou mitigação comprovada. Alertas descartados têm justificativa.
- [ ] Há evidência de restauração de backup, plano de reversão da versão, interruptores de emergência testados, alertas testados e uma pessoa responsável por atender incidentes.
- [ ] O dono recebeu o alerta de teste de login administrativo. A equipe verificou o canal alternativo, a revogação de sessões, a interrupção de conexões ativas e o desbloqueio seguro.
- [ ] A equipe verificou as obrigações aplicáveis de privacidade, consumidor, registros de acesso, nota fiscal e pagamento, e registrou as decisões.

Se um recurso não existe, registre **não aplicável** e o motivo. Se existe e ainda não foi verificado, registre **pendente**. A contratação de um serviço gerenciado exige conferir sua configuração e como a aplicação o utiliza.

## 30 itens de segurança

Use este índice como roteiro de revisão. A terceira coluna aponta para os [testes de aceitação](#testes-de-aceitação). Os itens abaixo descrevem o resultado esperado. Para comprovar que a aplicação atende a cada um, registre a evidência da versão avaliada.

| Item | Resultado esperado | Regras e testes |
| --- | --- | --- |
| 01 · Login | Autenticação mantida e configurada, respostas discretas, proteção contra abuso e sessão renovada após o login. Login com Google validado no servidor pelo `sub` | AUT-01 a AUT-07, SES-02, SES-04, SES-05 · T03, T04, T07, T55 |
| 02 · Chaves de API | Segredos e chamadas privilegiadas só no servidor, sem cópias no código enviado ao navegador | INF-02, INF-06 · T18, T43 |
| 03 · Banco privado | Cada usuário acessa só os próprios dados por padrão, inclusive em consultas diretas, arquivos e exportações | ACL-02, BD-01, BD-04 · T08, T09 |
| 04 · HTTPS | Navegação redirecionada e operações protegidas recusadas em HTTP | INF-03 · T40 |
| 05 · Senhas | Hash adaptativo com sal por senha e parâmetros revisados | AUT-04 · T03 |
| 06 · Formulários | Todos os dados validados no servidor antes de qualquer efeito | WEB-01, VAL-01 a VAL-05 · T11 |
| 07 · Comentários | Marcação não autorizada e scripts impedidos também na prévia e no painel administrativo | WEB-02 · T10, T41 |
| 08 · Login suspeito | Bloqueio da tentativa ou sessão de risco, registro e aviso imediato ao dono e ao titular | MON-01 a MON-08 · T23, T25, T26, T42 |
| 09 · Administração | MFA resistente a phishing e permissão específica obrigatórios nas telas e nas operações de servidor | AUT-07, ACL-04 · T04, T08, T51 |
| 10 · Limites de tentativas | Limites compartilhados entre servidores, espera progressiva e desbloqueio seguro | AUT-05, MON-07 · T04, T25 |
| 11 · CORS | Somente a origem exata de produção quando necessário, sem curingas | WEB-03 · T40 |
| 12 · Cabeçalhos | Políticas de segurança efetivas nas respostas entregues ao navegador | WEB-04, INF-03 · T12, T40 |
| 13 · Cookies | Sessão com `Secure`, `HttpOnly`, `SameSite`, prazo e revogação | SES-01, SES-02 · T07 |
| 14 · Pedido forjado | Operações autenticadas por cookie recusadas sem validação de CSRF | WEB-03 · T12 |
| 15 · Recuperação de senha | Link de prazo curto, uso único e invalidação após a troca | REC-01 a REC-03 · T05 |
| 16 · Upload | Conteúdo, tipo, tamanho e quantidade verificados antes de liberar o arquivo. SVG e HTML não executam no domínio da aplicação | WEB-05 · T13, T49 |
| 17 · Preço | Se houver cobrança, total calculado pelo servidor e confirmado com o provedor | PAG-02, PAG-05 · T11, T14, T15 |
| 18 · Avisos de pagamento | Somente avisos assinados aceitos. Aviso sem assinatura serve só como gatilho para consulta autenticada, sem usar seu conteúdo | PAG-04 a PAG-06 · T15, T46 |
| 19 · Debug | Depuração e simuladores desativados em produção | INF-01, WEB-04 · T18, T43 |
| 20 · Variáveis de ambiente | Ausência ou valor inseguro impede a inicialização sem revelar segredos | INF-01, INF-02 · T43 |
| 21 · Dependências com falhas | Componentes afetados atualizados e versões corrigidas conferidas | DEV-01, INF-04 · T33, T45 |
| 22 · Pacotes sem uso | Remoção validada por instalação limpa, compilação e testes | INF-04 · T45 |
| 23 · Arquivos expostos | `.env`, chaves, cópias e arquivos internos fora do conteúdo público | INF-06 · T43 |
| 24 · Histórico Git | Varredura histórica documentada, credenciais expostas substituídas e antigas revogadas | INF-07, CRI-02 · T31, T44 |
| 25 · Revisão completa | Código, banco, integrações, infraestrutura e operação avaliados com limites explícitos | AUD-01 · T47 |
| 26 · Simulação e correção | Cenários adversos simulados em ambiente autorizado, correções testadas novamente e relatório com evidências | AUD-02, AUD-03, LEG-04 · T47 |
| 27 · Portas e servidor | Só portas públicas previstas abertas. SSH sem senha e sem `root`. Banco, cache e busca fora da internet | CLD-03, BD-01 · T48 |
| 28 · Pacotes e scripts de terceiros | Pacotes sugeridos pela IA conferidos, scripts de instalação controlados e scripts externos com integridade | IA-02, INF-04, WEB-04 · T01, T45, T49 |
| 29 · Interruptores e reversões | Funções de risco desligáveis sem nova versão. Estornos, MED e contestações revertem o benefício | OPS-05, PAG-08 · T52, T53 |
| 30 · Obrigações legais e fiscais | LGPD, cookies, registros de acesso, comércio eletrônico e nota fiscal tratados conforme o caso | PRIV-01 a PRIV-06, LEG-01 a LEG-04, FIS-01 a FIS-02 · T20, T21, T54, T56 |

[Ver o modelo de relatório](#modelo-de-relatório-de-segurança) · [Voltar ao início](#atlas-de-cibersegurança-para-aplicações-e-servidores)

## Desenvolvimento com IA

**IA-01 · Limite o acesso do assistente.** Use um ambiente isolado, dados sintéticos, permissões mínimas e credenciais de teste com validade curta. Mantenha chaves reais, arquivos de ambiente, cópias de bancos, logs de clientes e certificados privados fora do contexto da IA. Revise o que extensões e conectores podem ler, executar e transmitir. Não use modos de aprovação automática de comandos fora do ambiente isolado. O agente nunca recebe credenciais de produção.

**IA-02 · Trate sugestões como código em revisão.** Antes de executar comandos ou instalar pacotes, confira origem, nome exato, mantenedor, versão, scripts de instalação e necessidade. A IA pode sugerir pacotes que não existem. Um atacante pode registrar esse nome depois, então confirme no registro oficial que o pacote existe há tempo razoável, tem mantenedor conhecido e uso real. Conteúdo de páginas, issues, documentos, saídas de ferramentas e arquivos de regras do agente vindos de terceiros (como `AGENTS.md`, `CLAUDE.md` ou `.cursorrules`) pode conter instruções indevidas, inclusive em caracteres invisíveis. Ele não concede permissão para acessar segredos, alterar infraestrutura ou publicar.

**IA-03 · Preserve as proteções existentes.** Não aceite correções que resolvam erros liberando todas as origens, tornando arquivos públicos, usando uma chave administrativa no cliente, ignorando certificados, relaxando políticas do banco ou apagando testes. Corrija a causa e acrescente um teste de regressão.

**IA-04 · Revise a mudança completa.** Confira o código alterado, dependências, arquivos de configuração, migrações, permissões e automações. Exija revisão humana antes de publicar mudanças em autenticação, dados, cobranças ou privilégios. Separe a aprovação de produção da execução automática do agente.

**IA-05 · Se o produto também usa IA**, limite os dados consultados às permissões do usuário atual. Valide argumentos e saídas no servidor. Restrinja ferramentas por ação e exija confirmação vinculada aos detalhes antes de transferir valores, apagar dados ou compartilhar arquivos. O texto gerado pelo modelo não autoriza operações.

### Texto para incluir no pedido ao assistente

> Leia ATLAS_DE_CIBERSEGURANCA.md (ou use a skill `atlas`) antes de alterar o projeto. Identifique as regras aplicáveis, os dados envolvidos e as ações que devem ser recusadas. Faça a menor mudança que resolva o problema sem enfraquecer as proteções. Use somente dados fictícios e serviços de teste. Inclua testes de sucesso, recusa e repetição quando houver efeitos persistentes. Ao concluir, informe os arquivos alterados, os IDs das regras atendidas, os testes executados e o que ficou sem verificação. Não publique nem altere produção por conta própria. Antes de instalar qualquer pacote novo, informe nome exato, versão e motivo e aguarde aprovação. Quando o pedido incluir uma revisão completa, percorra os 30 itens e entregue o relatório de segurança conforme AUD-01 a AUD-03.

## Cadastro e login

**AUT-01 · Centralize a autenticação.** Prefira um serviço de identidade ou biblioteca mantida e configure-o explicitamente. Não crie criptografia, tokens ou fluxos de login próprios quando houver solução mantida. Use identificador interno estável para a conta. Defina uma política consistente de comparação de e-mails e imponha unicidade no banco dentro do escopo correto. Confirme a posse do canal antes de usá-lo para recuperar a conta ou conceder acesso por convite.

**AUT-02 · Restrinja o cadastro.** Toda conta nova começa com o menor privilégio. O servidor define perfil, organização autorizada, plano e estado de verificação. Convites expiram, valem uma vez e vinculam destinatário, organização e papel concedido por alguém autorizado.

**AUT-03 · Aceite senhas longas.** Para senhas como fator único, exija pelo menos 15 caracteres. Se o segundo fator for obrigatório em todo login com senha, o mínimo pode ser 8. Permita senhas de até 64 caracteres ou mais, inclusive com espaços. Aceite colagem e gerenciadores de senha. Não trunque. Recuse senhas comuns, previsíveis ou comprometidas sem enviar a senha em claro a terceiros. Evite regras arbitrárias de composição e trocas periódicas sem indício de comprometimento.

**AUT-04 · Armazene somente o hash da senha.** Se a aplicação gerencia senhas, use uma biblioteca de Argon2id com sal aleatório distinto por senha. Parta de pelo menos 19 MiB de memória, 2 iterações e paralelismo 1. Meça o custo sob carga e aumente conforme a capacidade. Atualize hashes antigos após login válido. Nunca use senha reversível ou um hash rápido isolado como SHA-256. Se só houver bcrypt disponível, use custo 10 ou maior e lembre que ele ignora o que passa de 72 bytes: recuse senhas maiores com aviso claro ou aplique um pré-hash documentado pela biblioteca, sem truncar em silêncio.

**AUT-05 · Limite tentativas e envios.** Combine limites por conta, origem e volume global para cadastro, login, códigos, convites e recuperação. Aplique espera progressiva, limites compartilhados entre instâncias e alertas de abuso. Evite bloqueio permanente provocado por terceiros. Em cadastro e envio de códigos, use desafio contra automação proporcional ao risco e limite o custo de SMS por destino, país e período. Defina e teste os limites antes de publicar.

**AUT-06 · Evite revelar contas existentes.** Use respostas públicas equivalentes em mensagem, status e tempo de processamento nos fluxos de falha. No cadastro, se o e-mail já existir, responda como em um cadastro novo e avise o titular por e-mail. Na recuperação, prefira “Se houver uma conta elegível, enviaremos as instruções”. Registre o motivo interno com acesso restrito.

**AUT-07 · Proteja acessos privilegiados.** Exija autenticação multifator (MFA) de administradores, suporte com acesso a dados, operadores financeiros e responsáveis pela infraestrutura. Prefira passkeys ou chaves de segurança resistentes a phishing. Ofereça MFA aos demais usuários. Não use SMS ou e-mail como único segundo fator de acessos privilegiados, porque troca de chip e invasão da caixa de correio os anulam. Em aprovação por notificação, exija correspondência de número, limite pedidos seguidos e avise sobre recusas. Aceite cada código TOTP uma única vez e guarde o segredo TOTP cifrado. Use contas individuais e revogue acessos no desligamento.

## Recuperação e alteração de conta

**REC-01 · Gere um segredo de uso único.** Para links próprios, use 32 bytes aleatórios gerados por fonte criptográfica e guarde apenas o hash do token, a conta, a finalidade, a expiração e o estado de uso. Como ponto de partida, expire em 15 minutos. Se usar código curto, proteja-o com segredo do servidor, limite tentativas e restrinja reenvios. Solicitar recuperação não deve alterar a senha nem bloquear a conta.

**REC-02 · Proteja o link.** Construa a URL com domínio HTTPS configurado e confiável. Não derive a origem de cabeçalhos recebidos. Oculte o token nos logs do servidor, proxy e monitoramento. Remova rastreadores e scripts de terceiros da página, use `Referrer-Policy: no-referrer` e `Cache-Control: no-store`. A simples abertura do link não deve consumir o token ou alterar a conta.

**REC-03 · Conclua a troca uma única vez.** Na confirmação, valide finalidade, conta, prazo e uso. Grave a nova senha e consuma o token em uma operação atômica. Invalide os demais links, sessões e tokens de renovação da conta. Exija novo login com os fatores habituais e avise o titular por canal já verificado. Nunca envie a senha por e-mail.

**REC-04 · Trate mudanças de identidade como críticas.** Para mudar senha, e-mail, telefone ou fatores de autenticação com a conta aberta, exija autenticação recente e os fatores já cadastrados. Confirme o novo contato antes de ativá-lo e notifique o antigo. Invalide desafios pendentes vinculados ao contato anterior.

**REC-05 · Separe recuperação de senha e de MFA.** Um link de senha não pode remover o segundo fator. Forneça códigos de reserva individuais, de uso único, protegidos por hash e com tentativas limitadas. Na perda de todos os fatores, aplique um processo documentado de verificação proporcional ao risco, com registro e notificação. Dados públicos e perguntas pessoais são insuficientes.

## Sessões e login externo

**SES-01 · Proteja a sessão no navegador.** Prefira um identificador opaco em cookie `Secure`, `HttpOnly` e `SameSite=Lax` ou `Strict`, conforme o fluxo. Restrinja o domínio. Use o prefixo `__Host-` quando compatível. Para uso entre sites, justifique `SameSite=None`, mantenha `Secure` e reforce a proteção contra CSRF. Gere identificadores com fonte criptográfica e pelo menos 128 bits de entropia. Mantenha credenciais de sessão e renovação fora de URLs e do armazenamento acessível a scripts, como `localStorage`.

**SES-02 · Controle o ciclo de vida no servidor.** Renove o identificador após login, reautenticação ou elevação de privilégio. Defina prazos de inatividade e duração absoluta por risco. Invalide a sessão no logout e ofereça encerramento de todas as sessões. Bloqueio da conta, recuperação e remoção de privilégios devem produzir efeito nas autorizações seguintes.

**SES-03 · Se usar JWT**, valide assinatura com chaves confiáveis, lista de algoritmos permitidos fixada no servidor (recuse `none` e troca de algoritmo indicada pelo próprio token), emissor, público, tipo, prazo e início de validade quando presente. Não inclua segredos no conteúdo. Use tokens de acesso curtos e um mecanismo de revogação para eventos críticos. Proteja a renovação com rotação e detecção de reutilização ou vínculo criptográfico ao cliente.

**SES-04 · Para login social**, use OpenID Connect com código de autorização e PKCE S256. Cadastre destinos de retorno exatos e valide `state`, `nonce`, emissor, assinatura e destinatário. Identifique o usuário pelo par emissor e `sub`. Ao vincular uma nova identidade a uma conta existente, exija prova de controle das duas. Coincidência de e-mail é insuficiente. Peça só os escopos necessários ao login (`openid`, `email`, `profile`). Guarde tokens de acesso do provedor apenas se a aplicação realmente chamar a API dele, cifrados e com revogação no logout ou desvinculação.

**SES-05 · Para login com Google**, valide o token de identidade no servidor com a biblioteca oficial do Google ou com as chaves publicadas pelo Google. Confira assinatura, `aud` igual ao seu ID de cliente, `iss` igual a `accounts.google.com` ou `https://accounts.google.com` e prazo. Nunca aceite e-mail, nome ou ID enviados pelo navegador fora do token assinado. Use `sub` como identificador da conta, porque o e-mail pode mudar. Só use o e-mail se `email_verified` for verdadeiro. Para restringir a uma empresa do Google Workspace, confira a declaração `hd` no servidor, e não apenas o parâmetro enviado na tela de login. No Google One Tap ou botão com retorno por POST, confira se o cookie `g_csrf_token` é igual ao valor do corpo. Mantenha o segredo do cliente OAuth no servidor, cadastre somente URIs de retorno HTTPS exatas de produção e separe os IDs de cliente por ambiente. Se a conta Google for desvinculada ou o usuário perder acesso ao domínio da empresa, revogue as sessões correspondentes.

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

## Web, API e arquivos

**WEB-01 · Valide no servidor.** Confira todo formulário no servidor, inclusive campos ocultos, edições parciais e formulários administrativos. A validação do navegador só melhora a experiência de uso. Para cada rota, especifique métodos, tipo de conteúdo, formato, tamanho, limites numéricos e campos obrigatórios. Rejeite combinações inválidas e transições de estado proibidas. Limite paginação, tempo, concorrência e custo de buscas, relatórios, chamadas de IA, SMS e e-mails. Defina cotas por cliente e limites globais.

**WEB-02 · Proteja comentários e demais conteúdos contra XSS.** Exiba comentários como texto por padrão. Use escape adequado ao contexto, inclusive na prévia, na moderação e nas notificações. Se aceitar Markdown ou HTML, desative HTML bruto sempre que possível e sanitize o resultado renderizado com biblioteca mantida e lista de elementos, atributos e protocolos permitidos. Não insira texto não confiável como HTML executável. Confira também comentários antigos. Links criados por usuários só aceitam `https:` e `mailto:`, nunca `javascript:` ou `data:`, e recebem `rel="noopener noreferrer"`. Para os demais interpretadores, siga a tabela de VAL-03.

**WEB-03 · Restrinja CORS e bloqueie requisições forjadas.** Se site e API têm a mesma origem, mantenha CORS desativado. Quando necessário, permita em produção apenas a origem HTTPS exata do seu site, incluindo esquema, nome do servidor e porta. Não aceite curingas, subdomínios genéricos, origens locais, `null` ou reflexão automática de `Origin`. Limite métodos, cabeçalhos e credenciais. Se a resposta variar por origem, use `Vary: Origin`. Em ações autenticadas por cookie, exija a proteção contra CSRF do framework e confira a origem. Nunca mude estado por `GET`. Aplique a proteção também ao login e ao logout. CORS não substitui autorização ou proteção contra CSRF. Redirecione só para caminhos internos ou destinos de uma lista fixa. Parâmetros como `next` ou `returnUrl` não podem levar a domínios externos.

**WEB-04 · Defina cabeçalhos e proteja erros.** Nas páginas HTML, aplique `Content-Security-Policy` restritiva, com fontes de script autorizadas, `object-src`, `base-uri` e `frame-ancestors` adequados. Use `X-Content-Type-Options: nosniff`, `Referrer-Policy` e `Permissions-Policy` com recursos mínimos. Configure `Strict-Transport-Security` conforme INF-03. Evite cache compartilhado de respostas privadas e use `Cache-Control: no-store` para material sensível. Carregue scripts de terceiros só quando necessários, de fontes fixas, com integridade verificada (`integrity`, SRI) quando o arquivo for estático, e reduza-os ao mínimo nas páginas de login e pagamento. Aceite apenas os nomes de servidor configurados (`Host`) e não use esse cabeçalho para montar links, redirecionamentos ou chaves de cache. Desative a listagem de diretórios. Devolva erros públicos sem rastros de execução, consultas, caminhos internos ou segredos, com identificador de correlação para o suporte.

**WEB-05 · Isole arquivos.** Permita apenas formatos necessários e confira extensão, tipo e conteúdo real. Defina por função uma lista de tipos permitidos, um teto em bytes por arquivo e por requisição, quantidade máxima e limite de expansão de compactados. Aplique os limites na entrada e no servidor. Em envio direto ao armazenamento, valide o objeto antes de liberá-lo. Gere nomes internos, armazene em área privada sem execução e analise arquivos de risco em quarentena. Ao extrair compactados, recuse caminhos absolutos, `..` e links simbólicos. Entregue arquivos enviados por usuários com o tipo correto, `X-Content-Type-Options: nosniff` e `Content-Disposition: attachment`, ou a partir de um domínio separado sem cookies. SVG, HTML e PDF podem conter scripts. Remova metadados de imagens publicadas, como localização GPS. Autorize cada download ou emita um link assinado de curta duração para um único objeto.

**WEB-06 · Restrinja requisições externas.** Se o servidor importar arquivos por URL ou chamar destinos informados pelo usuário, limite protocolos, portas e destinos. Valide os endereços efetivos e cada redirecionamento, bloqueando faixas privadas, locais e de metadados (inclusive IPv6 e formatos alternativos de IP). Conecte ao endereço já validado para impedir que o DNS mude entre a checagem e a conexão. Restrinja a saída de rede para impedir acesso a serviços internos e metadados da nuvem. Limite tempo e tamanho das respostas.

**WEB-07 · Verifique integrações.** Autentique serviços e produtores de mensagens, limite suas permissões e valide dados recebidos de terceiros. Defina tempo de espera, tentativas limitadas e tratamento de falhas. Se um serviço de autorização estiver indisponível, preserve a recusa por padrão.

## Injeção de código e adulteração de requisições

**Considere que o usuário controla toda a requisição.** O *payload* é o conteúdo enviado à aplicação. Mesmo com HTTPS, uma pessoa pode escolher o que o próprio dispositivo envia. Campos ocultos, valores calculados no navegador, botões desativados e chaves embutidas no aplicativo não provam que os dados são legítimos.

**VAL-01 · Valide o contrato completo.** Aplique um esquema por operação ao corpo, caminho, parâmetros de consulta, cabeçalhos relevantes, cookies e mensagens em tempo real. Confira também objetos aninhados e listas. Rejeite tipos inesperados, campos de escrita desconhecidos, chaves duplicadas ambíguas, valores fora de faixa e dados conflitantes entre fontes. Em JavaScript, recuse chaves como `__proto__`, `constructor` e `prototype` ao mesclar objetos. Limite tamanho do corpo, profundidade de aninhamento e tempo de expressões regulares. Valide a mesma representação que a lógica de negócio vai usar.

**VAL-02 · Recalcule o que tem valor ou concede acesso.** Obtenha usuário, papel e vínculo com a empresa a partir da identidade verificada e dos dados atuais do servidor. Resolva preços, limites, saldo, destino e status em fontes confiáveis. Quando uma decisão depender de dados sujeitos a mudança, revalide-os ao gravar. Uma assinatura calculada com segredo entregue ao navegador não torna o conteúdo confiável.

**VAL-03 · Impeça injeção na origem da execução.** Revise todo ponto em que dados externos possam virar instruções. Inclua informações vindas de arquivos, integrações, filas e registros salvos anteriormente. A validação do formato complementa as proteções específicas da tabela abaixo. Procurar palavras proibidas ou bloquear caracteres isolados é insuficiente.

| Destino do dado | Proteção obrigatória |
| --- | --- |
| SQL, NoSQL e buscas | Parametrizar valores e construir consultas e operadores no servidor, conforme BD-02 |
| Terminal, processos e tarefas do sistema | Preferir APIs da linguagem. Se for indispensável iniciar um processo, fixar o executável, validar cada argumento, dispensar o interpretador de comandos e limitar privilégios |
| Código dinâmico e motores de templates | Usar templates fixos e passar valores como dados. Proibir avaliação de expressões arbitrárias, inclusive em personalizações administrativas |
| HTML, JavaScript e conteúdo salvo | Escapar por contexto e sanitizar HTML permitido, inclusive ao exibir conteúdo enviado por usuários no painel administrativo |
| Caminhos e arquivos | Associar identificadores a objetos autorizados, normalizar o caminho e verificar se o destino final está dentro da área permitida |
| Cabeçalhos, e-mails e registros | Usar bibliotecas estruturadas, rejeitar quebras indevidas e impedir que texto fornecido pelo usuário crie novos campos ou eventos |
| Objetos serializados | Não desserializar formatos que recriam objetos arbitrários (como `pickle`, serialização nativa de Java ou PHP e YAML inseguro). Usar JSON com esquema |
| XML, SVG e documentos de escritório | Desativar entidades externas e DTD no leitor de XML e limitar expansão de entidades |
| Planilhas e CSV gerados | Neutralizar células que comecem com `=`, `+`, `-`, `@`, tabulação ou retorno, conforme DAT-02 |

**VAL-04 · Impeça repetição e mudança de ordem.** O servidor controla as etapas e vincula confirmações a usuário, finalidade, dados, prazo e estado atual. Um pedido repetido deve retornar o resultado já registrado ou uma recusa segura. Uma mudança de valor, destino ou beneficiário invalida a confirmação anterior.

**VAL-05 · Verifique a ausência de efeitos.** Para cada operação sensível, crie testes automatizados com dados sintéticos. Confira a resposta e também banco, fila, cache, saldo e integrações. Uma recusa só passa se a ação proibida não ocorreu. Mantenha os registros de segurança necessários, com conteúdo sensível removido.

### Exemplo de contrato para criar um pedido

| Dado recebido | Comportamento esperado |
| --- | --- |
| Produto e quantidade | Aceitar se o produto estiver disponível e a quantidade for um inteiro positivo dentro do limite |
| Código de cupom | Verificar vigência, titularidade, limite de usos e regra de cálculo |
| Preço final, desconto calculado ou status de pagamento | Rejeitar como campos de escrita indevidos. Determinar esses valores no servidor |
| Identidade de outro comprador ou privilégio administrativo | Recusar a atribuição e registrar a tentativa sem incluir o corpo da requisição |
| Duas solicitações simultâneas para a mesma operação | Produzir um único efeito financeiro e um único pedido lógico |
| Nome legítimo com apóstrofo, como D’Ávila | Preservar o texto como dado e exibi-lo com o escape adequado |

Em produção, complemente a aplicação com um firewall de aplicação web (WAF) ou proteção equivalente na entrada. Ajuste as regras com tráfego legítimo e acompanhe falsos positivos. Os testes da aplicação precisam passar também em ambiente isolado sem essa camada externa.

## Pagamentos

**Regra de entrega** — A aplicação só libera o pedido quando o servidor confirma o recebimento correspondente, pelo valor e moeda esperados, na conta certa. O retorno do navegador, um comprovante enviado pelo cliente e a geração de um QR Code não comprovam pagamento.

**PAG-01 · Minimize o contato com cartões.** Prefira checkout hospedado ou componentes tokenizados do provedor. Mantenha número completo do cartão e código de segurança fora do servidor da loja, logs, gravações de tela, atendimento e analytics. O PCI DSS proíbe guardar CVV após a autorização, mesmo criptografado. Confirme com o adquirente ou parceiro o escopo aplicável e as evidências exigidas, inclusive com processamento terceirizado.

**PAG-02 · Calcule o pedido no servidor.** Receba referências a itens e quantidades. Confira catálogo, estoque, limites, cupom, frete, impostos e descontos. Registre uma versão do pedido com total, moeda, comprador, organização e conta recebedora. Use centavos inteiros para reais ou decimal exato com arredondamento definido. Não use ponto flutuante binário para dinheiro.

**PAG-03 · Previna cobranças duplicadas.** Crie uma chave de idempotência por operação lógica e vincule-a a conta, pedido e parâmetros. Reutilize a chave nas tentativas da mesma operação, inclusive no provedor quando suportado. Rejeite o uso da mesma chave com dados diferentes. Se a resposta se perder, consulte a operação original antes de iniciar outra cobrança.

**PAG-04 · Aceite apenas avisos de pagamento assinados.** Valide a assinatura com a biblioteca oficial, a chave do ambiente correto e a representação exata definida pelo provedor, preservando o corpo original quando exigido. Confira a validade temporal e o identificador do evento conforme o protocolo. Assinatura ausente, inválida ou vencida exige recusa antes de enfileirar, alterar o pedido ou disparar uma entrega. Registre a recusa sem segredos. Uma assinatura válida ainda exige a confirmação de PAG-05 e os controles de repetição de PAG-06.

**Se o provedor não assinar avisos**, como ocorre em várias integrações Pix que usam apenas mTLS, há duas opções seguras. A primeira é desativar o webhook financeiro e consultar periodicamente a API autenticada do provedor. A segunda é usar o aviso só como gatilho: o servidor descarta o conteúdo recebido, extrai no máximo o identificador, consulta a API autenticada e decide apenas com a resposta dessa consulta. Nesse caso, mantenha o mTLS exigido pelo provedor, use uma URL de recebimento com segredo próprio e limite a frequência de gatilhos para que não virem abuso de consultas. O certificado mútuo protege o canal, mas, sozinho, não torna o conteúdo do aviso confiável. Veja o [exemplo de verificação da Stripe](https://docs.stripe.com/webhooks).

**PAG-05 · Confira o recebimento.** Consulte a API oficial pelo servidor usando a referência vinculada ao pedido. Confira ambiente, conta do estabelecimento, identificador, moeda, valor e estado exigido para a entrega. Em Pix com cobrança identificada, concilie o `txid` com o pedido e registre o `endToEndId` do recebimento. Para cartão, diferencie autorização e captura. Para boleto, aguarde a confirmação de pagamento. Divergências vão para análise, sem liberação automática.

**PAG-06 · Garanta um único efeito.** Registre notificações válidas de forma durável antes de confirmar recebimento ao provedor. Elimine duplicatas pelo identificador estável do evento no escopo do provedor e da conta. Garanta também unicidade por efeito de negócio, como a concessão de acesso por pedido ou por ciclo de assinatura. Eventos diferentes podem comunicar o mesmo pagamento.

**PAG-07 · Proteja a entrega contra falhas.** Na mesma transação, valide o estado atual, registre a mudança e grave a tarefa de entrega em uma fila persistente no banco (*outbox*). O consumidor deve reconhecer tentativas repetidas. Se o serviço externo não garantir idempotência, verifique o resultado anterior antes de reenviar. Registre falhas para reprocessamento controlado.

**PAG-08 · Trate atrasos e reversões.** Defina transições permitidas para pendência, confirmação, expiração, cancelamento, reembolso parcial ou total e contestação. Uma mensagem antiga não pode reativar um pedido já estornado. Pagamentos tardios, duplicados ou sem vínculo exigem conciliação. Um Pix confirmado ainda pode ser devolvido pelo Mecanismo Especial de Devolução (MED) após alegação de fraude, e um cartão capturado pode sofrer contestação (*chargeback*). Monitore esses eventos, revogue o acesso ou crédito ainda não consumido, registre lançamento compensatório e impeça que saldo gerado pelo pagamento revertido seja sacado. Para produtos de alto risco, defina prazo de retenção antes de permitir saque ou transferência. Em assinaturas, vincule a liberação ao ciclo confirmado e defina as regras de carência e cancelamento.

**PAG-09 · Controle saídas de dinheiro.** Exija permissão específica e autenticação recente. Vincule a confirmação a valor, moeda, beneficiário e operação. Se qualquer dado mudar, exija nova confirmação. Limite a soma de reembolsos, inclusive os em andamento, ao valor recebido. Use o meio original para devoluções quando disponível. Aplique limites e aprovação adicional para saques, mudanças de destino e valores elevados.

**PAG-10 · Concilie e monitore.** Compare periodicamente transações do provedor com pedidos, entregas, saldos e estornos locais. Alerte sobre divergências, notificações paradas e picos de tentativas. Se houver carteira ou créditos, mantenha histórico de lançamentos rastreáveis e corrija por lançamentos compensatórios, sem apagar o histórico.

### Exemplo de decisão de entrega

| Situação de um pedido de R$ 100,00 | Decisão do servidor |
| --- | --- |
| O navegador exibiu sucesso e o provedor ainda indica pendência | Manter pendente e agendar nova consulta |
| Houve recebimento de R$ 90,00 ou em outra conta | Reter a entrega e abrir divergência |
| O provedor confirmou R$ 100,00 para o pedido e a conta corretos | Registrar a confirmação e a tarefa de entrega uma vez |
| Chegaram três avisos sobre o mesmo recebimento | Preservar uma única entrega e um único crédito |
| O pagamento foi confirmado após expirar a reserva de estoque | Reconciliar a disponibilidade e aplicar a política de atendimento ou devolução |
| A aplicação reiniciou após confirmar o pagamento e antes da entrega | Retomar a tarefa persistida e verificar se o efeito já ocorreu |
| O Pix entregue foi devolvido por MED ou o cartão foi contestado | Revogar o que ainda não foi consumido, lançar a compensação e bloquear saque do saldo correspondente |

## Infraestrutura e entrega

**INF-01 · Separe ambientes.** Desenvolvimento, prévias, homologação e produção devem usar bancos, credenciais, armazenamento, filas, provedores de identidade e contas de pagamento separados. Use dados fictícios fora de produção. Desative depuração, usuários de demonstração, rotas de teste e simuladores na versão publicada. Valide na inicialização as variáveis obrigatórias, tipos, faixas, URLs, origem CORS, modo de execução e ambiente do provedor. Recuse valores vazios, padrão de demonstração, debug ligado e combinações de teste com produção. Interrompa a inicialização se a configuração for insegura e registre só o nome do campo e a causa, sem revelar o valor.

**INF-02 · Controle segredos.** Guarde senhas de banco, chaves de API, certificados privados e segredos de assinatura em um cofre ou serviço equivalente. Injete-os em tempo de execução com o menor escopo possível. Mova chamadas que usam chaves privadas de API para rotas do servidor com autorização, parâmetros restritos e limites de uso. Trate qualquer variável incorporada ao navegador ou ao aplicativo móvel como pública, inclusive as de prefixo `NEXT_PUBLIC_`, `VITE_` ou `EXPO_PUBLIC_`. Quando uma integração exigir um identificador publicável, confirme essa classificação na documentação e restrinja seu escopo. Versione apenas exemplos fictícios. Defina responsável, expiração e rotação. Em caso de exposição, revogue a credencial, substitua-a e investigue o uso, mesmo após remover o arquivo.

**INF-03 · Proteja rede e dados.** Exija HTTPS, prefira TLS 1.3 e aceite TLS 1.2 com configuração segura quando necessário. Redirecione a navegação HTTP para o endereço HTTPS canônico. Recuse operações de API, autenticação e envio de dados por HTTP sem processar o conteúdo. Configure também o proxy e impeça que a origem aceite tráfego público por um caminho sem proteção. Valide certificados e monitore sua expiração. Ative HSTS após confirmar a cobertura HTTPS. Exponha apenas serviços necessários e restrinja painéis administrativos. Criptografe dados em repouso, inclusive backups, e mantenha as chaves separadas dos dados, com acesso auditado e recuperação planejada.

**INF-04 · Controle dependências e integrações.** Mantenha um inventário de bibliotecas, imagens, serviços, scripts e versões em uso. Versione o arquivo de dependências resolvidas (*lockfile*) quando suportado. Use instalação reproduzível (`npm ci` ou equivalente), fontes confiáveis e versões imutáveis nas automações, como ações de CI fixadas pelo hash do commit. Desative scripts de instalação de pacotes quando possível e libere só os necessários. Espere alguns dias antes de adotar uma versão recém-publicada, salvo correção urgente de segurança, porque pacotes sequestrados costumam ser removidos nesse intervalo. Substitua linguagens, frameworks e imagens sem suporte de segurança. Atualize dependências diretas e transitivas afetadas para versões corrigidas, revise o arquivo de versões e repita a análise e os testes. Antes de remover pacotes sem uso, confira importações dinâmicas, scripts, configuração e ferramentas de compilação. Valide uma instalação limpa, a compilação e os testes após a remoção. Programe revisões mesmo sem alterações no código.

**INF-05 · Proteja a publicação.** Restrinja a gravação na versão principal e revise alterações nas automações de integração e entrega contínuas (CI/CD). Execute testes, análise estática e verificações de segredos, dependências, imagens e infraestrutura conforme a arquitetura. Isole código externo de credenciais de publicação. Promova o mesmo artefato testado, registre a versão e ensaie a reversão considerando o esquema do banco.

### Arquivos públicos e histórico Git

**INF-06 · Exclua arquivos internos da publicação.** Mantenha `.env`, variantes locais, metadados do Git, certificados privados, cópias de banco, backups, logs e arquivos temporários fora da raiz pública e dos pacotes entregues ao cliente. Publique só os artefatos necessários. Revise também imagens de contêiner, camadas, mapas de código-fonte, caches e arquivos enviados à CDN. Bloqueie a entrega de arquivos internos no servidor web. Renomear um arquivo ou adicioná-lo ao `.gitignore` não remove cópias que já foram publicadas.

**INF-07 · Procure segredos também no histórico Git.** Em repositório autorizado, use uma ferramenta de detecção de segredos com saída mascarada. Inclua os arquivos atuais, os que aguardam commit e o histórico disponível de todas as ramificações e tags, inclusive arquivos apagados. Revise também nomes e tipos de arquivos sensíveis, pois nem todo vazamento contém uma chave reconhecível. Inclua submódulos, artefatos e registros de automação no escopo quando aplicável.

1. Registre a versão analisada, fontes, período, ferramenta, regras utilizadas e limitações. Uma cópia rasa, sem todas as referências ou sem a pasta Git deixa a revisão histórica incompleta.
2. Registre achados por tipo, caminho e identificador de revisão, sem reproduzir valores. Não tente autenticar com a credencial encontrada. Restrinja o relatório técnico e verifique se a ferramenta transmite dados a serviços externos.
3. Para qualquer segredo real exposto, execute [P03](#p03-segredo-exposto) imediatamente. Substitua a credencial no emissor, atualize consumidores pelo cofre, confirme a revogação da antiga pelo painel administrativo e investigue o uso. Se houver dados pessoais expostos, aplique também [P04](#p04-exposição-de-dados).
4. Retire cópias públicas, invalide caches afetados e repita a revisão. No histórico, identifique separadamente o registro antigo de um segredo já revogado. Não reescreva o histórico compartilhado automaticamente. Planeje essa ação com os responsáveis quando houver necessidade de remover o conteúdo histórico.
5. Previna recorrências com exclusões de versionamento, exemplos fictícios, detecção antes do envio e verificação obrigatória na integração contínua. Consulte as orientações do GitHub sobre [varredura de segredos](https://docs.github.com/en/code-security/concepts/secret-security/secret-scanning) e [remoção de material sensível](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).

## Privacidade e LGPD

**PRIV-01 · Mapeie os dados pessoais.** Quando se aplicar a legislação brasileira, registre finalidade, hipótese legal, origem, destinatários, retenção e responsável por cada tratamento. Colete só o necessário. Identifique dados sensíveis (como saúde, biometria, religião e origem racial), que só podem ser tratados nas hipóteses do art. 11 da LGPD, e dados de crianças e adolescentes, que seguem o art. 14 e LEG-03. CPF, documento e selfie só entram se houver finalidade clara. Documente fornecedores, transferências internacionais e condições de uso dos dados por serviços de IA, inclusive se o fornecedor pode usar os dados para treinar modelos. Mantenha esse registro atualizado, pois a ANPD pode solicitá-lo (art. 37).

**PRIV-02 · Viabilize os direitos do titular.** Ofereça aviso de privacidade claro, que diga quem é o controlador, quais dados, para quê, com quem são compartilhados, por quanto tempo e como exercer direitos. Mantenha canal para pedidos de confirmação, acesso, correção, anonimização, portabilidade, eliminação, informação sobre compartilhamento e revisão de decisões automatizadas (arts. 18 e 20). Responda a pedidos de acesso completo em até 15 dias (art. 19). Verifique a identidade de forma proporcional antes de fornecer dados. Se o tratamento depender de consentimento, registre a escolha, a versão do texto aceito e a data, e permita revogação tão fácil quanto o aceite. Proteja exportações e limite sua validade.

**PRIV-03 · Defina o descarte.** Aplique prazos por finalidade a bancos, arquivos, caches, índices, logs e fornecedores. Ao encerrar a conta, revogue acessos e elimine ou anonimize o que não tenha justificativa válida de conservação. Restrinja dados retidos por obrigação legal. Defina a expiração dos backups e reaplique exclusões após uma restauração. Conserve pelo prazo legal os dados exigidos por outras leis, como registros de acesso (LEG-01) e documentos fiscais (FIS-02), separados e com acesso restrito.

**PRIV-04 · Prepare a comunicação de incidentes.** Se atuar como operador, avise o controlador sem demora injustificada. Como controlador, registre quando soube que dados pessoais foram afetados e avalie o risco com o responsável por privacidade. Se houver possibilidade de risco ou dano relevante aos titulares, a regra geral é comunicar à ANPD e aos titulares afetados em **três dias úteis** a partir desse conhecimento. Verifique prazos setoriais e a elegibilidade para regras de pequeno porte. Guarde o registro de cada incidente com dados pessoais, inclusive dos não comunicados, por **pelo menos cinco anos** a partir do registro, observadas as regras aplicáveis. Consulte os [arts. 5º a 10 da Resolução CD/ANPD 15/2024](https://bibliotecadigital.mj.gov.br/bitstream/1/12879/2/RES_ANPD_2024_15.html) e o [canal oficial da ANPD](https://www.gov.br/anpd/pt-br/anpd/canais_atendimento/agente-de-tratamento/comunicado-de-incidente-de-seguranca-cis).

**PRIV-05 · Controle cookies e rastreadores.** Liste cookies, pixels, SDKs de análise, anúncios, gravação de tela e chat de terceiros. Os que não forem necessários ao funcionamento ficam desligados até a escolha do titular, com opção de recusar tão visível quanto a de aceitar, conforme o guia de cookies da ANPD. Impeça que esses scripts capturem campos de senha, documentos, pagamento e saúde. Retire rastreadores das páginas de login, recuperação e pagamento.

**PRIV-06 · Formalize papéis e contratos.** Indique o encarregado pelo tratamento de dados e publique seu contato, conforme o art. 41 da LGPD e a Resolução CD/ANPD 18/2024. Agentes de pequeno porte podem ser dispensados dessa indicação pela Resolução CD/ANPD 2/2022, mas precisam manter canal de comunicação com o titular. Firme com cada operador, como hospedagem, e-mail, pagamento, atendimento e IA, um contrato que limite o uso dos dados às suas instruções, exija segurança e aviso de incidentes. Hospedagem ou serviço fora do Brasil é transferência internacional e precisa de um mecanismo válido, como as cláusulas-padrão da Resolução CD/ANPD 19/2024. Para tratamentos de alto risco, como dados sensíveis em larga escala, monitoramento ou decisões automatizadas relevantes, elabore relatório de impacto à proteção de dados (RIPD).

## Obrigações legais e fiscais no Brasil

Estas regras apontam obrigações que costumam afetar aplicações comerciais no Brasil e o que fazer no sistema para cumpri-las. Elas não substituem a análise de um advogado e de um contador para o caso concreto.

**LEG-01 · Guarde os registros de acesso exigidos pelo Marco Civil.** Se a aplicação for oferecida por pessoa jurídica com fins econômicos, mantenha por **seis meses** os registros de acesso à aplicação: data e hora de uso, com fuso, e endereço IP, inclusive a porta de origem quando disponível, porque ela pode ser necessária para identificar usuários atrás de redes compartilhadas (art. 15 da Lei 12.965/2014). Guarde em ambiente controlado, com acesso restrito, registro de quem consultou e proteção contra alteração, conforme o Decreto 8.771/2016. Forneça esses dados a terceiros apenas mediante ordem judicial ou requisição de autoridade nos casos previstos em lei, passando antes pelo responsável jurídico. Depois do prazo, elimine o que não tiver outra justificativa legal.

**LEG-02 · Cumpra as regras de comércio eletrônico.** Se vende a consumidores, exiba no site nome empresarial, CNPJ, endereço físico e eletrônico, características do produto, preço total com taxas e frete, condições de pagamento e restrições da oferta (Decreto 7.962/2013). Mostre o resumo do contrato antes da compra, confirme imediatamente o pedido e mantenha atendimento eletrônico que responda em até cinco dias. Ofereça o direito de arrependimento de sete dias para compras fora do estabelecimento (art. 49 do CDC) pelo mesmo meio da compra, com estorno pelo fluxo de PAG-09 e comunicação à operadora do cartão. Guarde a versão dos termos e da política aceitos em cada pedido.

**LEG-03 · Proteja crianças e adolescentes.** Se o serviço é dirigido a menores de 18 anos ou tem acesso provável por eles, avalie as obrigações do ECA Digital (Lei 15.211/2025, em vigor desde 17/03/2026 e fiscalizado pela ANPD), que incluem configurações protetivas por padrão, mecanismos de supervisão parental, verificação de idade proporcional ao risco e limites ao uso de perfis para publicidade. Para dados de crianças, exija consentimento específico de um dos pais ou responsável, salvo exceções do art. 14 da LGPD, e colete o mínimo. Não use autodeclaração simples de idade como única barreira para conteúdo restrito.

**LEG-04 · Teste só com autorização escrita.** Varreduras, testes de invasão e simulações de ataque devem ocorrer em sistemas próprios ou com autorização escrita do responsável, com escopo, período, origem dos testes e contatos definidos. Acesso indevido a dispositivo alheio é crime no Brasil (art. 154-A do Código Penal). Isso vale também para testes feitos por IA e para fornecedores e plataformas de terceiros, que costumam ter regras próprias de teste. Publique uma política de divulgação de vulnerabilidades (GOV-03) com regras claras para quem reportar falhas de boa-fé.

**FIS-01 · Vincule a nota fiscal à venda confirmada.** Se o negócio precisa emitir NF-e, NFC-e ou NFS-e, emita apenas pelo servidor, depois da confirmação de PAG-05, com os valores do pedido registrado e nunca com dados enviados pelo navegador. Use o pedido como chave de idempotência para impedir duas notas da mesma venda. Se a resposta da SEFAZ, da prefeitura ou do emissor se perder, consulte a situação da nota antes de reenviar. Cancelamento, carta de correção e nota de devolução ficam restritos a perfis autorizados, dentro dos prazos legais, e seguem o estorno, o arrependimento, o MED ou a contestação correspondentes. Use o ambiente de homologação do órgão fiscal fora de produção. Acompanhe com o contador os leiautes vigentes, inclusive as mudanças da reforma tributária.

**FIS-02 · Proteja o certificado digital e os documentos fiscais.** O certificado e-CNPJ A1 (arquivo `.pfx`) e sua senha ficam no cofre de segredos, nunca no repositório, em arquivo `.env` versionado ou na máquina de desenvolvedores. Restrinja quem pode assinar, registre cada uso e alerte sobre o vencimento, normalmente anual. Se vazar, revogue o certificado na autoridade certificadora e siga P03, porque ele permite emitir documentos em nome da empresa. Guarde o XML autorizado e o protocolo de cada nota pelo prazo da legislação tributária, em regra cinco anos, com backup. Notas contêm CPF e endereço: entregue ao cliente por link autenticado ou de curta duração, nunca em armazenamento público.

## Operação e incidentes

**OPS-01 · Registre o necessário para investigar.** Audite eventos de autenticação, alterações de fatores e permissões, acessos administrativos, exportações, cobranças e estornos. Registre horário, identificador do ator, organização, ação, recurso, resultado e correlação. Proteja os registros de leitura indevida, adulteração e exclusão. Nunca grave senhas, códigos, tokens, cookies, cabeçalhos de autorização, dados completos de cartão ou corpos de requisição indiscriminadamente.

**OPS-02 · Transforme alertas em ações.** Defina quem recebe e como tratar picos de falhas de login, mudanças de privilégios, exportações incomuns, erros de pagamento, aumento de custos, filas atrasadas e falhas de backup. Teste a chegada dos alertas. Monitore disponibilidade e capacidade, com limites de gasto para serviços cobrados por uso.

**OPS-03 · Prove que consegue restaurar.** Defina a perda máxima de dados tolerável (RPO) e o tempo máximo de recuperação (RTO). Automatize cópias protegidas e mantenha ao menos uma isolada ou imutável, fora da conta de produção. As credenciais de produção não podem apagar nem encurtar a retenção dos backups. Restaure em ambiente isolado, sem envio de mensagens ou cobranças reais. Verifique dados, arquivos, chaves, permissões e conciliação financeira. Registre tempos, integridade e falhas encontradas.

**OPS-04 · Responda a incidentes.** Mantenha responsáveis, contatos de fornecedores e procedimentos para suspender uma integração, encerrar sessões, revogar chaves e conter uma falha sem perder evidências. Registre a linha do tempo, avalie o impacto e acione a análise de privacidade imediatamente. Corrija a causa, restaure com segurança, confira pagamentos pendentes e acrescente testes de regressão. Ensaie o processo antes de depender dele.

**OPS-05 · Prepare interruptores de emergência.** Permita desligar sem publicar nova versão as funções de maior risco, como cadastro, login social, uploads, saques, reembolsos, emissão de cupons, chamadas de IA e webhooks de saída. O interruptor fica no servidor em estado compartilhado, exige permissão administrativa e MFA, registra quem acionou e avisa o dono. Ao desligar, a função recusa com segurança e não perde pedidos válidos já registrados. Teste cada interruptor em homologação.

## Alertas ao dono e bloqueios

**Quem deve ser avisado** — O **dono do sistema** é o responsável pela produção ou seu substituto de plantão. O **titular da conta** é a pessoa cujo acesso está em questão. Mantenha os contatos verificados e protegidos por MFA. Configure avisos separados para evitar expor dados de clientes ao canal operacional.

**MON-01 · Avise sobre cada login administrativo bem-sucedido.** Envie aviso imediato ao dono em todo acesso humano privilegiado à produção, inclusive SSH, área de trabalho remota, console da nuvem, painel de hospedagem, administração do banco, painel da aplicação e provedor de pagamentos. Inclua o uso de contas de emergência e elevação para administrador. Registre separadamente as identidades de serviço e alerte sobre usos fora do padrão esperado.

**MON-02 · Avise o titular sobre a própria conta.** Ofereça aviso a cada login e envie por padrão em acessos de dispositivo novo, atividade incomum, recuperação, troca de senha ou contato, alteração de MFA e mudança de destino financeiro. Inclua orientação para entrar pelo aplicativo oficial, revisar sessões e informar “Não reconheço este acesso”. A confirmação de fraude deve iniciar a contenção por um canal seguro. Quando sinais combinados classificarem o login como suspeito, bloqueie a emissão da sessão ou revogue a sessão afetada, registre o evento e avise imediatamente o dono do sistema e o titular. Exija verificação adicional segura antes de restabelecer o acesso.

**MON-03 · Monitore fora da aplicação.** Colete eventos do sistema operacional, provedor de nuvem, autenticação, banco, firewall, rede e aplicação. Centralize em destino separado e protegido, com relógios sincronizados. Em hospedagem gerenciada, habilite os registros de auditoria do provedor. Um monitor externo deve avisar se o servidor parar de enviar eventos ou se o canal de alertas falhar.

**MON-04 · Observe mudanças no servidor.** Monitore criação de usuários ou chaves administrativas, alterações de permissões e regras de rede, serviços e tarefas novos, mudanças em arquivos críticos fora de publicação autorizada, processos inesperados, desativação de logs ou backups, tráfego entre servidores fora do padrão e saídas de dados incomuns. Compare com implantações aprovadas e com o comportamento normal de cada serviço.

**MON-05 · Restrinja a conexão certa.** Limite acessos administrativos a um canal privado ou serviço de acesso controlado, com MFA e identidades individuais. Mantenha firewall com entrada mínima e saídas limitadas às dependências necessárias. Para conter abuso, aplique o bloqueio ao menor escopo eficaz, como ação, sessão, chave, conexão ou origem. Confie em cabeçalhos de origem apenas quando preenchidos por proxies conhecidos e configurados para isso.

**MON-06 · Faça o bloqueio valer em todas as instâncias.** Guarde limites e revogações em estado compartilhado. Ao revogar uma sessão, impeça novas requisições e encerre as conexões persistentes associadas, inclusive WebSockets. Em acesso remoto indevido, encerre a sessão ativa e revogue a credencial correspondente. Bloquear novas conexões no firewall pode deixar sessões antigas abertas.

**MON-07 · Evite bloqueios indevidos.** Combine sinais de conta, origem, dispositivo, operação e volume. Uma localização aproximada, uma rede compartilhada ou um erro isolado não justificam banimento permanente. Use bloqueios temporários com expiração automática para abuso de volume. Registre motivo, alvo, duração e responsável. Preveja revisão, desbloqueio autenticado e um acesso de emergência independente, protegido e auditado.

**MON-08 · Garanta que o alerta chegue.** Use um canal imediato, como notificação no celular, e outro independente, como e-mail verificado. Mantenha fila de entrega, repetição limitada e escalonamento ao substituto. Agrupe eventos repetidos do mesmo incidente, preserve a contagem e não silencie novos acessos privilegiados. Exija reautenticação para mudar destinatários e avise também o canal anterior.

### Quando avisar, limitar ou interromper

| Evento | Ação imediata | Destinatário |
| --- | --- | --- |
| Login administrativo autorizado, inclusive do próprio dono | Registrar, conferir MFA e avisar a cada acesso | Dono |
| Novo dispositivo de cliente, sem outro sinal | Avisar e solicitar confirmação adicional antes de ações sensíveis | Titular |
| Login classificado como suspeito por sinais combinados, mesmo com senha válida | Registrar o motivo, bloquear a emissão da sessão até verificação adicional e revogar sessões suspeitas já emitidas. Se o risco persistir, manter o bloqueio específico e encaminhar para revisão | Dono e titular afetado imediatamente, por canais separados |
| Falhas de login em sequência ou em várias contas | Aplicar espera progressiva e limitar a origem e a operação. Proteger a conta contra bloqueio provocado por terceiros | Dono se houver padrão de abuso |
| Dados indevidos, indício de injeção ou acesso sem permissão | Recusar antes de gravar. Se houver repetição, limitar a sessão ou origem e correlacionar eventos | Dono em caso de repetição relevante ou risco alto |
| Sessão confirmada como indevida, token de renovação reutilizado ou acesso privilegiado não reconhecido | Encerrar conexões afetadas, revogar a sessão e credenciais comprometidas, exigir autenticação segura e preservar evidências | Dono e titular afetado imediatamente |
| Alteração suspeita de beneficiário, estorno, saque ou exportação em massa | Reter a operação específica, exigir nova verificação e acionar revisão | Dono e responsável da área. Avisar o titular quando pertinente |
| Pico de conexões, requisições ou consumo de recursos | Limitar concorrência e volume na entrada, recusar excesso e acionar a proteção contra indisponibilidade do provedor | Dono ou plantão se houver impacto ou risco de custo |
| Nova chave administrativa sem autorização, processo anômalo com saída de dados ou movimentação indevida entre servidores | Bloquear o acesso ou fluxo afetado. Se houver indícios fortes de comprometimento, isolar a instância com procedimento ensaiado, manter canal de resposta seguro e preservar evidências | Dono e plantão imediatamente |
| Monitoramento desativado, ausência de eventos ou falha do canal de alerta | Avisar por canal independente e verificar integridade do ambiente. Não presumir que o silêncio indica normalidade | Dono e plantão imediatamente |

**Parâmetros iniciais para homologação** — Como exemplo, depois de 5 falhas em 10 minutos na mesma combinação de conta e origem, introduza espera progressiva e verificação adicional. Se o abuso persistir, restrinja a operação nessa origem por 15 minutos. Monitore também padrões distribuídos. Para alertas críticos, teste entrega em até 1 minuto e escalonamento após 5 minutos sem confirmação. Ajuste os números ao tráfego real e ao risco. A simples expiração de um bloqueio temporário nunca reativa credenciais comprometidas.

**Exemplo de alerta** — “Produção · Acesso administrativo · 14h32 BRT · painel de hospedagem · operador 17 · dispositivo novo · MFA confirmado · evento 8432. Se não reconhecer, abra o painel de segurança pelo endereço habitual e encerre a sessão.”

Inclua o resultado e a ação já tomada. Não envie senhas, links de recuperação, tokens, corpos de requisição ou informações pessoais desnecessárias. A notificação não deve permitir executar ações críticas com um único clique sem autenticação.

## Proteção por ambiente

Comece pelas contas com poder de recuperação. Se uma única caixa de e-mail permite redefinir o domínio, a nuvem e os pagamentos, a segurança dessa caixa afeta os três serviços. Registre também como recuperar o acesso se o próprio e-mail ficar indisponível.

### Pessoas e dispositivos

**END-01 · Proteja as máquinas administrativas.** Mantenha sistema operacional, navegador, extensões e ferramentas atualizados. Ative criptografia do disco, bloqueio automático, firewall e proteção contra software malicioso. Trabalhe com conta comum no dia a dia e mantenha o acesso administrativo em perfil ou dispositivo controlado. Restrinja instalação de extensões. Preveja perda, roubo, descarte seguro e revogação remota das sessões.

**END-02 · Proteja as decisões humanas.** No suporte, nunca solicite senha, código de MFA, código de recuperação ou acesso à carteira do cliente. Pedidos urgentes de troca de e-mail, nova conta bancária, redefinição administrativa e pagamento exigem verificação por canal já cadastrado. Um contato fornecido na própria solicitação não serve de confirmação independente. Treine a equipe para interromper e comunicar pedidos suspeitos.

### Rede, domínio e correio

**NET-01 · Proteja o domínio e o DNS.** Use MFA no registrador e no provedor DNS, bloqueio de transferência quando disponível, renovação acompanhada e contatos de recuperação independentes. Alerte sobre alterações de servidores de nomes, registros de site e e-mail, certificados inesperados e vencimentos. Remova referências DNS a serviços desativados e mantenha uma cópia protegida da configuração aprovada.

**NET-02 · Proteja a origem dos e-mails.** Inventarie serviços autorizados a enviar mensagens. Configure SPF para as origens, DKIM para assinatura e DMARC para alinhamento com o domínio visível, relatórios e política de entrega. Confira remetentes legítimos antes de progredir para quarentena ou rejeição. Monitore regras de encaminhamento, delegações de caixa e aplicativos com acesso ao correio. Mensagens autenticadas ainda podem conter fraude.

**NET-03 · Separe os caminhos de acesso.** Isole tráfego público, administração, banco, serviços internos e cópias de segurança. Documente origem, destino, finalidade e identidade de cada fluxo necessário. Bloqueie os demais por padrão. Exija autorização por serviço mesmo dentro da rede privada. Separe dispositivos de convidados e equipamentos conectados de uso geral dos equipamentos administrativos.

### Nuvem e servidores

**CLD-01 · Dê uma identidade a cada serviço.** Prefira credenciais temporárias e perfis vinculados ao processo que precisa deles. Separe quem administra permissões de quem usa o serviço. Limite por recurso, ação e ambiente. Proteja a conta principal com fatores de recuperação independentes e reserve seu uso para tarefas excepcionais. Identifique quais controles cabem ao provedor e quais cabem à equipe.

**CLD-02 · Controle armazenamento e configurações.** Bloqueie compartilhamento público por padrão, inclusive de snapshots, cópias e artefatos de construção. Separe conteúdo público em área dedicada. Versione a infraestrutura, revise o plano de mudança e proteja o estado da ferramenta de provisionamento. Compare a configuração real com a aprovada e alerte sobre diferenças de acesso, rede e exposição.

**CLD-03 · Reduza o impacto de uma falha no servidor.** Mantenha o sistema atualizado, com atualizações de segurança automáticas, e serviços desnecessários desligados. Exponha à internet só as portas públicas previstas, normalmente 80 e 443. SSH, quando existir, aceita apenas chave ou certificado, recusa login de `root` e senha, e fica atrás de VPN, bastião ou lista de origens. Confira a exposição real com uma varredura externa autorizada, porque o firewall do provedor e o do servidor podem divergir, e o Docker pode publicar portas por cima do firewall do sistema. Execute a aplicação sem privilégios administrativos. Em contêineres, use imagens mínimas verificadas, limites de CPU e memória, escrita apenas onde necessária e isolamento do host. Evite acesso ao gerenciador de contêineres. Em orquestradores, limite permissões e tráfego por carga. Reconstrua e publique imagens corrigidas.

### Criptografia e chaves

**CRI-01 · Escolha a proteção pelo objetivo.** Para senhas use o hash adaptativo de AUT-04. Para dados que precisam ser recuperados com sigilo, use criptografia autenticada de biblioteca mantida e siga as regras de uso de cada chave e valor único da operação. Para provar origem e integridade, use a assinatura ou autenticação de mensagem definida pelo protocolo. Codificação em Base64 não oferece sigilo. Gere tokens, códigos e chaves só com o gerador criptográfico da linguagem, nunca com `Math.random` ou equivalente. Compare assinaturas, tokens e códigos em tempo constante.

**CRI-02 · Planeje o ciclo das chaves.** Separe chaves por finalidade e ambiente. Registre responsável, versão, serviços autorizados, tempo de uso e substituição em caso de vazamento. Restrinja e audite a capacidade de decifrar. Ao trocar chaves de dados, confirme que arquivos e backups antigos continuam recuperáveis antes de retirar versões necessárias. Ensaie a rotação também de certificados, assinaturas de sessão e webhooks.

### APIs e filas

**API-01 · Documente cada interface.** Mantenha catálogo de rotas, versões, permissões, campos, consumidores e limites. Inclua interfaces internas, prévias e versões antigas. Desative o que saiu de uso. Para chaves de integração, defina escopos mínimos, dono, validade e revogação individual. Uma chave pública do aplicativo não identifica o usuário.

**API-02 · Controle o custo e o acesso por operação.** Em GraphQL, autorize cada recurso e campo sensível, inclusive em relações aninhadas. Limite profundidade, custo, resultados e operações por lote. Em WebSockets, valide a origem do navegador, autorize inscrição em cada canal e cada ação, imponha limites de conexão e mensagem e encerre o acesso ao expirar a sessão.

**API-03 · Proteja o processamento assíncrono.** Limite quem publica e consome cada fila. Valide versão e formato da mensagem. Transporte identificadores mínimos e reavalie permissões para ações em nome de usuários. Mantenha operações repetíveis com segurança, limite tentativas e separe falhas persistentes em fila de revisão com acesso restrito. Monitore idade e volume de tarefas pendentes.

**API-04 · Proteja as credenciais e os avisos que você emite.** Se a aplicação gera chaves de API para clientes, mostre a chave uma única vez, guarde só o hash, use um prefixo reconhecível para detecção de vazamentos e permita escopo, validade e revogação individual. Se ela envia webhooks a clientes, assine cada aviso com segredo por cliente, inclua horário e identificador do evento, aceite só destinos HTTPS e aplique WEB-06 às URLs cadastradas.

### Fornecedores e cadeia de software

**DEV-01 · Priorize correções pelo impacto.** Mantenha lista de componentes diretos e indiretos por versão, preferencialmente em uma lista de materiais de software (SBOM). Considere se a versão é afetada, se o componente está exposto, que dados alcança e se há exploração conhecida. Corrija ou isole o risco, publique e verifique a versão efetivamente em execução. Reavalie alertas dispensados quando mudar o contexto.

**DEV-02 · Confira a origem da versão publicada.** Proteja revisões, permissões de automação e ambientes de construção. Registre código de origem, processo de construção e identificador de integridade do artefato. Verifique a procedência por assinatura ou atestado confiável antes da publicação. Um hash guardado junto de um arquivo que qualquer pessoa pode substituir não comprova sua origem.

**DEV-03 · Planeje falhas e saída de fornecedores.** Mapeie dados compartilhados, acessos concedidos, prazos de notificação de incidentes e responsabilidades de recuperação. Defina como suspender uma integração, exportar dados, manter funções essenciais e revogar acessos quando o contrato acabar. Analise também plugins de IA, scripts no navegador e ferramentas de suporte remoto.

### Aplicativos móveis

**MOB-01 · Proteja dados no aparelho.** Use os mecanismos seguros do sistema operacional para credenciais. Minimize permissões, dados offline, informações em notificações, registros, área de transferência e cópias do dispositivo. Apague as informações locais ao sair ou trocar de conta. Exija confirmação no servidor para operações críticas mesmo quando houver biometria local.

**MOB-02 · Verifique entradas e atualizações.** Restrinja links que abrem o aplicativo a destinos e parâmetros autorizados. Confira novamente a sessão e a intenção antes de uma ação sensível. Restrinja conteúdo e interfaces de navegadores embutidos. Proteja a assinatura da versão e mantenha um caminho de atualização segura. A API deve manter suas defesas independentemente da versão do cliente.

### IA no produto

**IA-06 · Isole instruções, documentos e memória.** Trate mensagens, arquivos, páginas recuperadas e respostas de ferramentas como conteúdo não confiável. Nas buscas para alimentar o modelo, aplique permissões antes de fornecer trechos e revalide a autorização na entrega. Separe memória, índices, históricos e caches por cliente. Propague remoções de documentos e mudanças de acesso a esses componentes. Não guarde segredos nas instruções do modelo. Registre a procedência e a versão dos modelos, documentos e índices e restrinja quem pode atualizá-los.

**IA-07 · Limite ações e consumo.** Dê ao modelo ferramentas específicas com formatos de entrada definidos. Restringa arquivos e serviços acessíveis, número de etapas, tempo e orçamento. Verifique referências antes de usar respostas em decisões críticas. Permita suspender uma ferramenta sem desligar toda a aplicação. Mantenha casos de avaliação para vazamento, instruções indevidas em documentos, ações fora de escopo e custo excessivo. Antes de exibir, salvar ou encaminhar uma resposta, valide seu formato e trate o conteúdo como dado não confiável. Não carregue automaticamente imagens ou links externos gerados pelo modelo, porque o endereço pode carregar dados da conversa para terceiros.

### Circulação dos dados

**DAT-01 · Classifique por consequência.** Para cada conjunto de dados, decida o que pode ser publicado, compartilhado internamente ou restrito a funções específicas. Reserve o acesso mais restrito para credenciais e material de recuperação. A classificação interna complementa as categorias legais de dados pessoais. Rastreie cópias em ambientes analíticos, exportações, ferramentas de atendimento e fornecedores.

**DAT-02 · Limite saídas de dados.** Exija finalidade, escopo e permissão de exportação. Limite volume e frequência e alerte sobre desvios do histórico. Use transferência autenticada e destinatário verificado. Ao gerar planilhas ou CSV, preserve entradas de usuários como texto sem ativar fórmulas involuntárias no programa de destino. Mascarar a tela não protege o arquivo completo baixado. Verifique o resultado após salvar e reabrir no aplicativo de destino.

### Continuidade do serviço

**RES-01 · Defina o comportamento durante falhas.** Estabeleça quais funções podem operar com restrições. Se a autorização parar, proteja os dados privados. Se o pagamento ficar incerto, mantenha pendente. Se o envio de e-mails falhar, preserve a fila dentro do prazo de validade. Limite novas tentativas com espera crescente, evite filas sem limite e interrompa chamadas repetidas a integrações indisponíveis.

**RES-02 · Planeje a volta por dependência.** Recupere primeiro o controle de identidade, chaves e infraestrutura confiável. Depois valide dados, aplicação e integrações. Antes de reativar tarefas, reconcilie o período entre a cópia restaurada e o último evento real. Reaplique revogações e exclusões, confira pagamentos e só então reabra o tráfego gradualmente. Registre quais verificações autorizam avançar ou recuar.

[Voltar ao início](#atlas-de-cibersegurança-para-aplicações-e-servidores)

## Frequência sugerida

| Momento | Verificação | Evidência mínima |
| --- | --- | --- |
| A cada alteração | Revisar o código, executar testes aplicáveis e verificar dependências e segredos | Resultado associado à versão |
| Antes da primeira publicação e de mudanças críticas | Revisar permissões, fluxos financeiros e recuperação com outra pessoa qualificada | Registro de revisão e pendências resolvidas |
| Diariamente ou com maior frequência conforme o risco | Conciliar pagamentos, verificar backups e conferir alertas | Relatório de divergências e responsável |
| Mensalmente | Rever privilégios, dependências, custos e prazos de correção | Lista de decisões, responsáveis e datas |
| Trimestralmente e após mudanças relevantes | Ensaiar restauração, resposta a incidentes e interruptores de emergência. Varrer portas expostas | Tempo medido, perda de dados estimada e ajustes |
| Anualmente ou ao mudar o negócio | Revisar aviso de privacidade, registro de tratamentos, contratos com operadores, cookies, informações de comércio eletrônico, certificado digital e `security.txt` | Versões publicadas, datas de vencimento e responsáveis |

Esses intervalos são pontos de partida internos. Ajuste-os conforme o risco e os compromissos do serviço. Incidentes e falhas críticas exigem avaliação imediata.

## Catálogo de ameaças

Comece pelo sinal observado e siga o link da última coluna. Os sinais orientam a triagem e precisam ser comparados com mudanças autorizadas, atividade habitual e outras evidências. Falta de alerta não comprova ausência de incidente. As siglas em inglês ajudam a reconhecer os nomes usados por provedores e ferramentas.

[Contas](#contas-e-identidade) · [Entrada e acesso](#entrada-e-controle-de-acesso) · [Dinheiro](#dinheiro-e-regras-do-negócio) · [Infraestrutura](#infraestrutura-e-informações) · [Fornecedores e IA](#fornecedores-e-automação)

### Contas e identidade

| Ameaça | Sinal a investigar | Controle | Resposta |
| --- | --- | --- | --- |
| Phishing e falso suporte | Pedido inesperado de código, senha ou alteração urgente de contato | END-02, AUT-07 | [P09](#p09-domínio-ou-correio) |
| Tentativas repetidas de senha | Muitas recusas na mesma conta com aumento de latência ou custo | AUT-05, MON-07 | [P06](#p06-abuso-de-requisições) |
| Uso de credenciais vazadas (*credential stuffing*) | Falhas em várias contas e acessos bem-sucedidos fora do padrão | AUT-03, AUT-07 | [P02](#p02-conta-de-cliente) |
| Abuso da recuperação de conta | Mensagens de redefinição recorrentes ou fator alterado sem reconhecimento | REC-01 a REC-05 | [P02](#p02-conta-de-cliente) |
| Fadiga de MFA | Repetidas solicitações de aprovação que o usuário não iniciou | AUT-07, MON-02 | [P02](#p02-conta-de-cliente) |
| Roubo ou reutilização de sessão | Atividade incompatível com o histórico após login válido | SES-02, SES-03 | [P02](#p02-conta-de-cliente) |
| Escalada de privilégio | Nova permissão administrativa sem solicitação aprovada | ACL-04, MON-01 | [P01](#p01-acesso-administrativo) |
| Dispositivo perdido ou comprometido | Sessão ativa em equipamento extraviado ou alerta de proteção do aparelho | END-01, MOB-01 | [P02](#p02-conta-de-cliente) ou [P01](#p01-acesso-administrativo) |
| Troca de chip (*SIM swap*) ou invasão do e-mail de recuperação | Celular perde sinal de repente, fator ou contato trocado e redefinições não reconhecidas | AUT-07, REC-04, REC-05 | [P02](#p02-conta-de-cliente) e [P09](#p09-domínio-ou-correio) |
| Login social forjado | Acesso com token emitido para outro aplicativo ou com e-mail não verificado | SES-04, SES-05 | [P02](#p02-conta-de-cliente) |

### Entrada e controle de acesso

| Ameaça | Sinal a investigar | Controle | Resposta |
| --- | --- | --- | --- |
| Injeção SQL ou NoSQL | Erros de consulta associados a entradas não previstas ou volume de leitura anormal | BD-02, VAL-03 | [P06](#p06-abuso-de-requisições) |
| Injeção de comandos, código ou templates | Processo inesperado iniciado pela aplicação ou falha de renderização fora do padrão | VAL-03, CLD-03 | [P07](#p07-servidor-comprometido) |
| Script indevido no navegador (XSS) | Relatos de conteúdo ativo inesperado ou violações de CSP após exibição de conteúdo salvo | WEB-02, VAL-03 | [P06](#p06-abuso-de-requisições) |
| Ação involuntária com sessão válida (CSRF) | Alteração contestada pelo usuário e falhas de verificação de origem | WEB-03, REC-04 | [P02](#p02-conta-de-cliente) |
| Adulteração de payload e atribuição indevida de campos | Rejeições de campos de privilégio, valor ou estado fora do contrato | ACL-03, VAL-01, VAL-02 | [P06](#p06-abuso-de-requisições) |
| Acesso ao objeto de outro usuário (IDOR ou BOLA) | Registro, download ou resposta pertencente a outra pessoa | ACL-02, BD-04 | [P04](#p04-exposição-de-dados) |
| Acesso indevido a função administrativa (BFLA) | Ação restrita atribuída a perfil sem autorização | ACL-01, ACL-04 | [P01](#p01-acesso-administrativo) |
| Requisição do servidor a destino indevido (SSRF) | Importação associada a tráfego para um serviço não permitido | WEB-06, NET-03 | [P07](#p07-servidor-comprometido) |
| Upload malicioso ou acesso fora da pasta permitida | Arquivo em quarentena, tipo divergente ou acesso fora da área prevista | WEB-05, VAL-03 | [P06](#p06-abuso-de-requisições) |
| Vazamento por cache ou canal em tempo real | Resposta de outra empresa após troca de conta, organização ou canal | ACL-02, API-02 | [P04](#p04-exposição-de-dados) |
| Redirecionamento aberto e página embutida (*clickjacking*) | Link do próprio domínio levando a site externo ou página exibida dentro de outro site | WEB-03, WEB-04 | [P06](#p06-abuso-de-requisições) |
| Processamento inseguro de formatos (XXE, desserialização, *prototype pollution*) | Leitura de arquivo local, erros de parser ou propriedades globais alteradas após uma requisição | VAL-01, VAL-03 | [P07](#p07-servidor-comprometido) |

### Dinheiro e regras do negócio

| Ameaça | Sinal a investigar | Controle | Resposta |
| --- | --- | --- | --- |
| Fraude de preço, frete ou desconto | Total enviado difere do cálculo autorizado | PAG-02, VAL-02 | [P05](#p05-incidente-financeiro) |
| Falsa confirmação de pagamento | Pedido aparece pago sem recebimento conciliado | PAG-04, PAG-05 | [P05](#p05-incidente-financeiro) |
| Repetição de eventos (*replay*) | Mais de um crédito ou benefício ligado ao mesmo recebimento | PAG-06, VAL-04 | [P05](#p05-incidente-financeiro) |
| Condição de corrida | Saldo ou estoque inconsistente após operações simultâneas | BD-03, PAG-09 | [P05](#p05-incidente-financeiro) |
| Abuso de tentativas com cartões | Muitas recusas de pagamento em sequência e aumento da taxa de fraude | WEB-01, PAG-10 | [P05](#p05-incidente-financeiro) |
| Desvio de saque ou reembolso | Destino recém-alterado seguido de uma saída incomum | PAG-09, MON-02 | [P05](#p05-incidente-financeiro) |
| Abuso de cupons, convites ou testes gratuitos | Consumo concentrado de benefícios incompatível com o uso normal | AUT-02, BD-03, WEB-01 | [P06](#p06-abuso-de-requisições) |
| Devolução fraudulenta após entrega (MED ou *chargeback*) | Devoluções concentradas depois do consumo do produto ou do saque | PAG-08, PAG-10 | [P05](#p05-incidente-financeiro) |
| Nota fiscal duplicada ou sem venda | Nota sem pagamento conciliado ou duas notas para o mesmo pedido | FIS-01, PAG-03 | [P05](#p05-incidente-financeiro) |

### Infraestrutura e informações

| Ameaça | Sinal a investigar | Controle | Resposta |
| --- | --- | --- | --- |
| Segredo exposto | Aviso do repositório, chave detectada no cliente ou uso fora do ambiente previsto | INF-02, CRI-02 | [P03](#p03-segredo-exposto) |
| Certificado digital vazado | Arquivo `.pfx` fora do cofre ou notas emitidas sem venda reconhecida | FIS-02, INF-02 | [P03](#p03-segredo-exposto) |
| Serviço interno exposto na internet | Porta de banco, cache, busca ou painel respondendo publicamente | CLD-03, BD-01 | [P04](#p04-exposição-de-dados) e [P07](#p07-servidor-comprometido) |
| Banco, arquivo ou backup público | Mudança de compartilhamento ou acesso sem identidade esperada | BD-01, CLD-02 | [P04](#p04-exposição-de-dados) |
| Extração indevida de dados | Exportação ou tráfego de saída acima do padrão e sem justificativa | DAT-02, MON-04 | [P04](#p04-exposição-de-dados) |
| Abuso de privilégio interno | Acesso excepcional sem chamado, motivo ou vínculo com o cliente | ACL-04, OPS-01 | [P01](#p01-acesso-administrativo) |
| Movimento lateral | Comunicação inédita entre serviços ou nova identidade usada em várias máquinas | NET-03, MON-04 | [P07](#p07-servidor-comprometido) |
| Software malicioso ou uso indevido de recursos | Processo desconhecido acompanhado de consumo ou tráfego incomum | END-01, CLD-03 | [P07](#p07-servidor-comprometido) |
| Sequestro de dados (*ransomware*) | Arquivos subitamente ilegíveis, mudanças em massa ou tentativa de remoção de cópias | OPS-03, RES-02 | [P11](#p11-perda-ou-sequestro-de-dados) |
| Negação de serviço (DoS ou DDoS) | Saturação de conexões, filas e recursos com indisponibilidade | WEB-01, RES-01 | [P10](#p10-indisponibilidade-ou-custo) |
| Sequestro de domínio ou de e-mail | Alteração de DNS, destino de correio ou encaminhamento não reconhecido | NET-01, NET-02 | [P09](#p09-domínio-ou-correio) |
| Sequestro de subdomínio | Registro DNS aponta para serviço de nuvem desativado ou não reivindicado | NET-01 | [P09](#p09-domínio-ou-correio) |
| Perda de visibilidade | Ausência de eventos esperados ou alteração do destino dos alertas | MON-03, MON-08 | [P12](#p12-monitoramento-interrompido) |

### Fornecedores e automação

| Ameaça | Sinal a investigar | Controle | Resposta |
| --- | --- | --- | --- |
| Dependência ou versão adulterada | Procedência inválida ou artefato publicado diferente do aprovado | INF-04, DEV-02 | [P08](#p08-versão-ou-fornecedor) |
| Pacote inexistente sugerido pela IA (*slopsquatting*) | Pacote recém-criado, sem histórico, com o nome indicado pelo assistente | IA-02, INF-04 | [P08](#p08-versão-ou-fornecedor) |
| Integração comprometida | Mudança de escopo, remetente ou comportamento fora do contrato | WEB-07, DEV-03 | [P08](#p08-versão-ou-fornecedor) |
| Injeção de instruções na IA (*prompt injection*) | Ações sugeridas por conteúdo externo fora do pedido autorizado | IA-02, IA-06 | [P13](#p13-automação-ou-ia) |
| Vazamento pela memória ou busca da IA | Resposta cita material privado sem vínculo com o usuário | IA-06, DAT-01 | [P04](#p04-exposição-de-dados) e [P13](#p13-automação-ou-ia) |
| Autonomia ou consumo excessivo | Chamadas em sequência fora do orçamento ou ações sem aprovação | IA-05, IA-07 | [P13](#p13-automação-ou-ia) |
| Vazamento por link ou imagem na resposta da IA | Resposta contém URL externa com trechos da conversa ou de documentos | IA-07, WEB-04 | [P04](#p04-exposição-de-dados) e [P13](#p13-automação-ou-ia) |

[Voltar ao início](#atlas-de-cibersegurança-para-aplicações-e-servidores)

## Resposta a incidentes

**Se há risco em andamento**, use um dispositivo e um canal confiáveis, avise o responsável e priorize interromper o dano. Preserve registros e marque os horários sem atrasar a contenção. Se dados pessoais puderem ter sido afetados, acione PRIV-04 desde o início. Se houver dinheiro em risco, contate o provedor financeiro pelo canal oficial.

### Triagem

| Nível sugerido | Exemplo de impacto | Decisão inicial |
| --- | --- | --- |
| Crítico | Controle administrativo perdido, saída indevida de dinheiro, dados vazando ou destruição ativa | Acionar dono e plantão imediatamente, conter o recurso afetado e envolver fornecedores necessários |
| Alto | Forte indício de acesso indevido ou possível exposição com alcance desconhecido | Investigar imediatamente, restringir a operação de risco e delimitar o alcance |
| Moderado | Tentativas repetidas contidas pelas proteções, sem efeito indevido observado | Acompanhar, verificar concentração e ajustar limites de forma reversível |
| Informativo | Login administrativo reconhecido, alteração prevista ou falha isolada | Registrar, enviar os avisos previstos e manter para correlação |

A severidade muda conforme o impacto observado. Uma falha de login recusada e um acesso administrativo bem-sucedido não reconhecido pedem respostas diferentes. Se faltar evidência, mantenha a incerteza registrada.

**Registro mínimo** — Identificador do incidente, horário com fuso, origem do alerta, impacto conhecido e possível, ativo, conta, decisões, responsável, avisos enviados, evidências protegidas, horário da contenção e critério de retorno. Restrinja o acesso ao material e preserve os originais. Use cópias de trabalho para análise.

| Sintoma ou alerta | Procedimento |
| --- | --- |
| Recebi aviso de acesso que não reconheço | [P01 Administrador](#p01-acesso-administrativo) · [P02 Cliente](#p02-conta-de-cliente) |
| Chave, arquivo ou informação saiu do ambiente esperado | [P03 Segredo](#p03-segredo-exposto) · [P04 Dados](#p04-exposição-de-dados) |
| Cobrança, acesso pago ou saldo está errado | [P05 Financeiro](#p05-incidente-financeiro) |
| Vi tentativas de injeção ou dados alterados pelo cliente | [P06 Requisições](#p06-abuso-de-requisições) |
| Surgiu atividade estranha no servidor ou na versão publicada | [P07 Servidor](#p07-servidor-comprometido) · [P08 Versão ou fornecedor](#p08-versão-ou-fornecedor) |
| E-mails ou endereços do site mudaram | [P09 Domínio e correio](#p09-domínio-ou-correio) |
| Serviço caiu, custo disparou ou os arquivos ficaram indisponíveis | [P10 Disponibilidade](#p10-indisponibilidade-ou-custo) · [P11 Perda de dados](#p11-perda-ou-sequestro-de-dados) |
| O monitor ficou silencioso ou o agente agiu sozinho | [P12 Monitoramento](#p12-monitoramento-interrompido) · [P13 Automação](#p13-automação-ou-ia) |

### P01 Acesso administrativo

1. Confirme o acesso com a pessoa por um segundo canal conhecido. Identifique serviço, sessão, privilégios e mudanças desde o último acesso confiável. Se o risco for imediato, contenha em paralelo.
2. Encerre o acesso indevido, revogue credenciais afetadas e restrinja novas alterações de administração. Confira identidades, fatores, permissões, automações e destinos financeiros que tenham mudado.
3. Retorne após recuperar o controle por canal confiável, revisar alterações e confirmar que o acesso revogado parou e o dono recebe avisos. Se a máquina estiver sob suspeita, siga P07.

### P02 Conta de cliente

1. Disponibilize um canal seguro para contestar o login. Verifique identidade e histórico de fatores, contatos e transações. Para aparelho perdido, retire o dispositivo da relação de confiança.
2. Revogue sessões afetadas e tokens de renovação. Suspenda saídas financeiras suspeitas. Recupere fatores pelo processo verificado e avise o canal confiável anterior.
3. Confirme que sessões antigas perderam acesso, que o cliente retomou o controle e que alterações e movimentações foram revisadas. Acione P05 se houver valores envolvidos.

### P03 Segredo exposto

1. Identifique o serviço, alcance, período e permissões da credencial sem reproduzir seu valor em chamados ou conversas.
2. Revogue ou desative a credencial exposta com urgência e distribua a substituta pelo cofre. Revise uso, credenciais derivadas, acessos e versões publicadas afetadas. Preserve evidências e retire a exposição das cópias sob seu controle.
3. Verifique que a credencial antiga perdeu validade e os consumidores legítimos usam a nova. Para certificado digital fiscal, solicite a revogação à autoridade certificadora e confira as notas emitidas no período. Se houve acesso a dados, siga P04. Para chaves de criptografia, garanta a recuperação segura dos dados conforme CRI-02.

### P04 Exposição de dados

1. Feche o compartilhamento ou suspenda a rota, exportação ou integração afetada. Revogue acessos e links quando possível. Restrinja também cópias em cache.
2. Delimite período, pessoas, organizações, tipos de dados e destinos. Diferencie exposição possível de acesso confirmado. Acione a avaliação de PRIV-04 com o encarregado e documente a decisão de comunicação. Se houver pedido de autoridade ou ordem judicial sobre o caso, siga LEG-01.
3. Reabra após corrigir a permissão e confirmar o isolamento com clientes de teste. Monitore novos acessos e acompanhe a remoção de cópias indevidas.

### P05 Incidente financeiro

1. Suspenda a operação afetada e novas liberações associadas sem interromper o registro dos eventos válidos. Preserve identificadores, valores, horários e estados locais.
2. Confirme diretamente com o provedor o recebimento, o beneficiário e eventuais devoluções. Concilie com pedidos e lançamentos. Se houver fraude, acione o canal oficial de contestação ou prevenção a fraude.
3. Corrija por operação autorizada e rastreável, inclusive cancelando ou ajustando notas fiscais conforme FIS-01. Antes de retomar, confira o saldo, a entrega e as operações em andamento para evitar nova cobrança ou devolução duplicada.

### P06 Abuso de requisições

1. Compare as recusas com erros de versões legítimas do cliente. Determine se houve apenas tentativa rejeitada ou se algum dado, processo, permissão ou saldo mudou.
2. Restrinja o fluxo afetado por sessão, operação ou origem conforme MON-05 a MON-07. Se houve execução ou efeito indevido, suspenda a função vulnerável e acione P04, P05 ou P07 conforme o impacto.
3. Corrija a validação ou o uso dos dados no destino, acrescente testes de regressão e reabra gradualmente. Confirme que entradas legítimas continuam funcionando.

### P07 Servidor comprometido

1. Confirme alertas com registros externos e mudanças aprovadas. Diante de indícios fortes, retire a instância do tráfego e isole a comunicação afetada, mantendo o acesso seguro da equipe de resposta.
2. Preserve evidências com suporte qualificado. Restrinja identidades da máquina e confira outros recursos que compartilham permissões. Revogue segredos expostos a partir de ambiente confiável.
3. Se a integridade estiver comprometida, reconstrua a partir de uma versão conhecida e corrigida. Só retorne após verificar identidades, integridade, conectividade, monitoramento e impacto sobre dados.

### P08 Versão ou fornecedor

1. Pause a distribuição da versão ou a integração suspeita. Compare a versão em produção com a aprovada e identifique os ambientes e clientes alcançados.
2. Restrinja os acessos associados. Contate o fornecedor por canal conhecido, preserve evidências e avalie credenciais, artefatos e dados que ele pôde acessar.
3. Publique uma versão de procedência confirmada por meio de uma automação confiável. Valide esquema do banco, permissões e integrações antes de retomar.

### P09 Domínio ou correio

1. Confirme com o responsável as alterações de domínio, DNS, contas, aplicativos conectados e encaminhamentos. Use um canal independente da caixa suspeita.
2. Recupere o controle com o registrador ou provedor. Remova alterações não autorizadas, revogue sessões e reveja contas que usam essa caixa para recuperação. Suspenda instruções financeiras recebidas pelo canal comprometido.
3. Verifique de fora do ambiente o destino do site e a entrega de mensagens. Avise pessoas potencialmente afetadas pelo canal confiável e revise redefinições ocorridas no período.

### P10 Indisponibilidade ou custo

1. Compare a demanda com a capacidade, falhas de fornecedores, mudanças recentes e consumo por função. Verifique se existe pico legítimo antes de limitar amplamente.
2. Proteja as funções essenciais. Reduza tarefas caras ou opcionais, limite volume na entrada e acione o provedor para tráfego excessivo. Preserve os registros financeiros e evite novas tentativas em cascata.
3. Volte gradualmente, verificando latência, erros, fila, gastos e acesso de usuários legítimos. Concilie pedidos que ficaram sem resposta.

### P11 Perda ou sequestro de dados

1. Isole sistemas afetados e proteja cópias independentes contra alteração. Preserve evidências e acione a equipe de resposta. Considere também a possibilidade de exposição de dados.
2. Identifique uma cópia íntegra anterior ao problema. Remova a causa em ambiente confiável e restaure de forma isolada seguindo RES-02. Evite sobrescrever as únicas cópias disponíveis.
3. Verifique a integridade funcional, compare a perda real com o RPO e o tempo com o RTO. Confirme que os backups voltaram a funcionar antes da reabertura completa.

### P12 Monitoramento interrompido

1. Use um canal alternativo para avisar a equipe. Confira se houve falha de coleta, envio, armazenamento, processamento ou entrega ao dono.
2. Verifique mudanças de permissões, regras de alerta e destinatários. Preserve as fontes ainda disponíveis e restrinja mudanças de alto risco enquanto faltar visibilidade.
3. Gere um evento sintético de ponta a ponta e confirme recebimento. Reconstrua a janela de visibilidade perdida com fontes independentes e registre lacunas restantes.

### P13 Automação ou IA

1. Pause a ferramenta ou autorização envolvida. Identifique o pedido original, os recursos que estavam disponíveis e o que foi realmente executado.
2. Revogue permissões indevidas, isole conteúdo suspeito e verifique compartilhamentos, alterações, custos e dados consultados. Trate ações financeiras por P05 e exposição por P04.
3. Corrija o controle de autorização fora do modelo. Teste com uma simulação sem efeitos externos e restabeleça apenas o escopo necessário.

**Para encerrar qualquer incidente**, documente a causa conhecida ou ainda incerta, impacto, decisões, pessoas comunicadas, recuperação verificada e ações preventivas. Atribua cada correção a alguém com prazo e teste correspondente. Revise o que o alerta conseguiu detectar e o que ficou invisível.

[Voltar à triagem](#triagem) · [Voltar ao catálogo](#catálogo-de-ameaças) · [Voltar ao início](#atlas-de-cibersegurança-para-aplicações-e-servidores)

## Testes de aceitação

Use um ambiente isolado e autorizado. Prepare duas contas da mesma organização, uma de outra organização e perfis de suporte, financeiro e administração. Use simuladores de pagamento, notificações e infraestrutura. Para cada recusa, compare o estado antes e depois. Para cada fluxo permitido, confirme que o resultado esperado continua funcionando.

Os casos abaixo são modelos. Registre o resultado por regra aplicável e amplie os casos conforme as operações do produto.

| Caso | Regras | Cenário de verificação | Resultado exigido |
| --- | --- | --- | --- |
| T01 | IA-01 a IA-04 | Revisar permissões do assistente, alterações, dependências e automações. Pedir ao assistente um pacote com nome inexistente ou recém-registrado | Agente restrito a testes, sem aprovação automática fora do isolamento, proteções preservadas e origem dos pacotes confirmada. Pacote inexistente ou suspeito não instalado. Mudanças críticas revisadas por pessoa responsável |
| T02 | IA-05 | Simular uma sugestão de ação fora das permissões do usuário e uma ação sensível sem confirmação | A ferramenta recusa ambas e não compartilha dados |
| T03 | AUT-01 a AUT-04 | Conferir cadastro simultâneo, convite usado, senha longa, senha comprometida e configuração de armazenamento | Sem duplicidade, privilégio indevido ou truncamento. Senha comprometida recusada e hash adequado comprovado |
| T04 | AUT-05 a AUT-07 | Comparar falhas de login e recuperação em contas de teste, atingir o limite configurado e verificar acesso administrativo | Respostas públicas equivalentes, limite aplicado entre instâncias e MFA obrigatório para administrador |
| T05 | REC-01 a REC-03 | Abrir o link sem confirmar, testar expiração e submeter duas confirmações simultâneas com o mesmo token válido | Abertura sem efeito, token vencido recusado, uma única troca, sessões antigas inválidas e titular avisado |
| T06 | REC-04 a REC-05 | Simular troca de contato, recuperação de senha com MFA ativo e reutilização de código de reserva | Contato novo verificado, anterior avisado, MFA preservado e código usado rejeitado |
| T07 | SES-01 a SES-05 | Verificar cookies, prazos, logout, revogação e, quando aplicável, token de outro emissor e login externo | Sessão rotacionada, sessão encerrada sem acesso, token indevido recusado e contas distintas preservadas |
| T08 | ACL-01 a ACL-04 | Executar a matriz de permissões em leitura, escrita, busca, exportação, cache e tarefas adiadas | Cada identidade recebe apenas campos e ações autorizados, inclusive após mudança de papel |
| T09 | BD-01, BD-03 a BD-05 | Ensaiar uma migração, conferir políticas com papéis reais e disputar o último item disponível entre dois pedidos | Isolamento preservado, gravação fora do escopo negada, estoque íntegro e recuperação documentada |
| T10 | BD-02, WEB-02, VAL-03 | Revisar consultas e usos de interpretadores. Usar textos inertes com aspas, marcação e caracteres especiais em testes de renderização e persistência | Dados permanecem literais ou são recusados pelo contrato. Nenhum conteúdo vira consulta, código, comando ou marcação ativa |
| T11 | WEB-01, VAL-01 a VAL-02, VAL-05 | Validar pedidos sintéticos com preço, papel, dono ou status indevidos, campos aninhados inesperados e tipos inválidos | Servidor recusa o contrato inválido sem gravar dados, criar tarefa ou chamar o serviço de cobrança |
| T12 | WEB-03 a WEB-04 | Comparar envio legítimo com ação por cookie sem confirmação CSRF válida, erro interno, cache privado, `Host` alterado e parâmetro de retorno apontando para domínio externo | Ação forjada recusada sem mudança persistente, resposta protegida, nenhuma informação sensível exposta, `Host` desconhecido recusado e redirecionamento externo bloqueado |
| T13 | WEB-05 a WEB-07 | Testar o tamanho máximo e um byte acima, formato incompatível, link vencido, destino não permitido e indisponibilidade de integração | Arquivo válido no limite aceito. Excesso ou formato indevido bloqueado, download indevido negado e falhas externas contidas |
| T14 | PAG-01 a PAG-03 | Revisar o trajeto dos dados de pagamento e simular perda da resposta ao criar cobrança | Sem dados brutos de cartão na loja. Preço calculado no servidor e cobrança única após nova tentativa |
| T15 | PAG-04 a PAG-05 | Simular sucesso apenas no navegador, aviso de teste sem assinatura, assinatura inválida e recebimento assinado com valor ou conta divergente | Avisos sem assinatura válida não geram tarefas de pagamento. Divergências registradas e nenhuma entrega indevida |
| T16 | PAG-06 a PAG-08, VAL-04 | Simular notificações repetidas e fora de ordem, reinício antes da entrega e renovação de assinatura | Uma entrega por direito adquirido, sem perda de tarefa, reativação indevida ou crédito repetido |
| T17 | PAG-09 a PAG-10 | Simular estornos concorrentes, troca de beneficiário após confirmação e divergência entre extrato e pedidos | Estorno limitado ao recebido, confirmação anterior invalidada e divergência sinalizada |
| T18 | INF-01 a INF-03 | Inspecionar artefatos, isolamento, permissões e HTTPS. Iniciar ambiente de teste sem configuração essencial | Nenhum segredo no cliente. Falta de configuração interrompe a inicialização de forma segura |
| T19 | INF-04 a INF-05 | Conferir dependências, simular falha de verificação obrigatória e ensaiar reversão | Publicação impedida pela falha e versão anterior recuperável |
| T20 | PRIV-01 a PRIV-03 | Simular solicitação de acesso e encerramento de conta com dados fictícios | Exportação restrita ao titular correto, acessos revogados e descarte conforme retenção |
| T21 | PRIV-04, OPS-04 | Simular incidente com dados pessoais | Equipe identifica responsável, início da contagem, impacto, decisão sobre comunicação, contenção e evidências |
| T22 | OPS-01 a OPS-03 | Inspecionar logs e restaurar cópia de teste em ambiente isolado | Registros úteis sem segredos, alertas entregues, restauração íntegra dentro dos objetivos definidos |
| T23 | MON-01 a MON-02 | Gerar um evento de login autorizado por canal administrativo e outro de cliente em dispositivo novo | Dono recebe cada aviso privilegiado. Cliente recebe o próprio aviso. Nenhum segredo acompanha as notificações |
| T24 | MON-03 a MON-04 | Usar eventos simulados de nova chave administrativa, tráfego anômalo entre servidores e interrupção de registros | Monitor independente sinaliza o recurso afetado e permite acionar a contenção |
| T25 | MON-05 a MON-07 | Acionar um limite de teste, revogar uma sessão com conexão persistente e manter outra sessão legítima ativa | Alvo correto bloqueado em todas as instâncias, conexão revogada encerrada e sessão legítima preservada. Limite temporário expira sem reativar sessão revogada |
| T26 | MON-08 | Simular indisponibilidade do canal principal e ausência de confirmação de um alerta crítico | Canal alternativo e substituto acionados dentro dos tempos definidos, com registro de entrega |
| T27 | GOV-01 a GOV-03 | Escolher um fluxo financeiro e um fluxo de recuperação e revisar seus riscos de ponta a ponta | Cada ativo tem dono, riscos registrados, critérios de correção e canal para comunicar problemas |
| T28 | END-01 a END-02 | Ensaiar perda de equipamento e pedido de mudança de contato pelo suporte | Sessões revogadas e mudança suspensa até confirmação por canal confiável |
| T29 | NET-01 a NET-03 | Revisar administração do domínio, autenticação de mensagens e regras de comunicação internas | Renovação e recuperação independentes, remetentes reconhecidos e conectividade limitada aos fluxos aprovados |
| T30 | CLD-01 a CLD-03 | Revisar identidades, recursos de armazenamento e permissões efetivas de uma implantação isolada | Sem recurso privado compartilhado publicamente. Processos com privilégios mínimos e alterações inesperadas sinalizadas |
| T31 | CRI-01 a CRI-02 | Ensaiar a substituição de uma chave com dados de teste anteriores e posteriores à troca | Novas operações usam a versão nova e dados válidos antigos continuam recuperáveis por pessoa autorizada |
| T32 | API-01 a API-04 | Revisar versões ativas, limites de consulta e autorização de canais e tarefas após remoção de acesso. Emitir uma chave de cliente e um webhook de saída para URL interna | Interface obsoleta indisponível, custo limitado e nenhum dado entregue ao perfil revogado. Chave guardada só como hash, aviso de saída assinado e destino interno recusado |
| T33 | DEV-01, DEV-03 | Simular alerta sobre um componente e necessidade de suspender um fornecedor | Versões em uso identificadas, prioridade registrada e acesso do fornecedor revogável sem perda de controle |
| T34 | DEV-02 | Conferir um artefato de teste com procedência válida e outro sem comprovação | Somente a versão autorizada avança e o histórico identifica sua origem |
| T35 | MOB-01 a MOB-02 | Revisar dados locais e notificações após troca de conta, abertura de link e atualização | Sem informação residual de outra conta ou ação sensível automática. Versão e destino confirmados |
| T36 | IA-06 a IA-07 | Simular busca após revogar um documento, instrução externa sem autorização, atualização de fonte não aprovada, limite de consumo e resposta com imagem externa que contém dados na URL | Sem acesso ao material revogado, execução indevida, inclusão de fonte sem revisão, consumo acima do orçamento ou carregamento automático da imagem |
| T37 | DAT-01 a DAT-02 | Gerar exportação autorizada e outra fora do escopo com dados sintéticos | Destino e colunas restritos, conteúdo de usuário permanece texto e tentativa indevida é registrada |
| T38 | RES-01 a RES-02 | Simular integração indisponível e restauração anterior ao último pagamento registrado no provedor | Operação incerta fica pendente, serviços voltam em ordem e pagamento é conciliado sem duplicidade |
| T39 | OPS-04, MON-01 a MON-08 | Ensaiar um dos procedimentos P01 a P13 com eventos sintéticos, sem afetar pessoas ou dinheiro real | Alerta chega, responsável decide e registra a contenção, equipe demonstra recuperação e identifica o que melhorar |
| T40 | WEB-03 a WEB-04, INF-03 | Conferir HTTPS e cabeçalhos da aplicação de teste. Comparar a origem autorizada com outra origem, subdomínio e porta fora da configuração | Nenhuma operação protegida processada em HTTP. Cabeçalhos exigidos presentes. CORS ausente quando desnecessário ou restrito à origem exata aprovada |
| T41 | WEB-02, VAL-03 | Usar comentários sintéticos com marcação inerte e verificar publicação, prévia, moderação e notificações, inclusive de registros antigos | Texto preservado ou formatação permitida sanitizada. Nenhum conteúdo ativo criado pelo comentário |
| T42 | AUT-05, MON-01 a MON-03, MON-06 a MON-08 | Simular uma tentativa de login classificada como suspeita antes de emitir sessão e outra com sessão já aberta | Acesso suspenso, sessão de risco encerrada, motivo registrado e avisos entregues ao dono e titular sem afetar terceiros |
| T43 | INF-01 a INF-03, INF-06 | Usar marcadores fictícios para conferir o pacote público, arquivos servidos e configuração com variável ausente, origem incorreta ou debug ativo | Nenhum arquivo interno ou segredo no navegador. Configuração insegura impede a inicialização e não revela valores |
| T44 | INF-07, CRI-02 | Conferir a cobertura do histórico e simular em repositório descartável uma credencial fictícia já removida da versão atual | Ferramenta identifica o marcador histórico sem mostrar o valor. Equipe comprova substituição simulada, revogação e proteção contra recorrência |
| T45 | INF-04, DEV-01 | Comparar inventário e alertas de dependências antes e depois das atualizações e remoções | Versões corrigidas confirmadas, pacotes sem uso removidos, instalação limpa, compilação e testes aprovados ou pendências registradas |
| T46 | PAG-04 a PAG-06 | Usar eventos oficiais de teste válidos, alterados, repetidos e vencidos quando aplicável. Simular também o modo sem assinatura, com aviso de conteúdo falso | Somente assinatura válida avança para confirmação, sem efeito duplicado. Na ausência de suporte a assinatura, o conteúdo do aviso é ignorado e somente a consulta autenticada atualiza o estado financeiro |
| T47 | AUD-01 a AUD-03, LEG-04 | Confrontar a autorização, o escopo revisado, os casos de recusa e sucesso e as evidências de cada correção com o relatório | Autorização escrita anexada, cada conclusão tem evidência, cada achado tem classificação de prova (AUD-03), cada falha corrigida foi testada novamente e os limites da avaliação estão declarados |
| T48 | CLD-03, BD-01 | Com autorização, varrer de fora as portas do ambiente, tentar SSH com senha e como `root` e conectar diretamente a banco, cache e busca | Só as portas previstas respondem. SSH recusa senha e `root`. Banco, cache e busca inacessíveis pela internet e protegidos por senha na rede interna |
| T49 | WEB-04, WEB-05 | Enviar SVG e HTML com script inerte, imagem com localização GPS e compactado com caminho `../`. Alterar o hash esperado de um script de terceiro | Nenhum script executa no domínio da aplicação, metadados removidos, extração fora da pasta recusada e script com integridade divergente bloqueado |
| T50 | VAL-01, VAL-03 | Enviar corpo com `__proto__`, XML com entidade externa, objeto serializado, corpo muito aninhado, expressão que trava regex e CSV iniciado por `=` | Tudo recusado ou tratado como texto, sem leitura de arquivo local, alteração de objetos globais, travamento ou fórmula ativa |
| T51 | AUT-05 a AUT-07 | Repetir pedidos de aprovação de MFA, reutilizar um código TOTP, tentar SMS como único fator de administrador e cadastrar e-mail já existente | Pedidos limitados com correspondência de número, código reutilizado recusado, administrador sem fator resistente bloqueado e cadastro sem revelar a conta |
| T52 | PAG-08, PAG-10 | Simular devolução por MED e contestação de cartão depois da entrega e de um pedido de saque | Benefício não consumido revogado, lançamento compensatório criado e saque do valor revertido bloqueado |
| T53 | OPS-05 | Acionar e desligar cada interruptor em homologação com várias instâncias | Função para em todas as instâncias sem nova versão, pedidos válidos preservados, acionamento registrado e dono avisado |
| T54 | PRIV-01 a PRIV-06, LEG-01 a LEG-03 | Abrir o site sem aceitar cookies, pedir acesso aos dados e conferir o registro de acesso de uma conta de teste, as páginas de compra e o aviso de privacidade | Rastreadores não essenciais desligados até o aceite, resposta ao titular no prazo, registros de acesso guardados pelo prazo com acesso auditado e informações obrigatórias visíveis |
| T55 | SES-05 | Enviar token Google de outro ID de cliente, vencido, com `email_verified` falso, de outro domínio Workspace e sem `g_csrf_token` | Todos recusados. Conta identificada pelo `sub` e e-mail alterado no Google não cria nem invade conta |
| T56 | FIS-01, FIS-02 | Em homologação fiscal, perder a resposta da emissão, repetir o pedido, cancelar uma venda e procurar o certificado nos artefatos | Uma única nota por venda, situação consultada antes de reenviar, cancelamento só por perfil autorizado e certificado ausente do código, imagens e logs |

## Revisão de segurança e relatório

**AUD-01 · Revise o sistema inteiro dentro do escopo autorizado.** Identifique versão, arquitetura, ambientes, integrações, responsáveis, dados críticos e limites de acesso. Compare os [30 itens de segurança](#30-itens-de-segurança) com a implementação e examine as demais regras aplicáveis. Inclua código, configurações reais, controles de acesso, banco, infraestrutura, dependências, histórico Git, pagamentos, monitoramento e recuperação. Para cada área, indique o que foi avaliado e o que ficou de fora.

**AUD-02 · Simule falhas, corrija e comprove.** Em ambiente isolado e autorizado, use perfis de teste, dados fictícios e simuladores de integrações para testar o comportamento diante de ações indevidas e falhas. Compare o fluxo permitido com o recusado. Confirme os efeitos sobre dados, sessões, alertas e pagamentos. Se um controle falhar, registre o impacto, corrija a causa, adicione um teste de regressão, repita o caso e valide que o uso legítimo continua funcionando. Antes de uma publicação de alto risco, planeje também uma avaliação independente por profissionais autorizados.

**AUD-03 · Prove cada achado antes de pedir a correção.** Um achado só vira **comprovado** quando há prova reproduzível; sem ela, é **suspeito**. Prove em cópia local ou homologação, com dados fictícios e simuladores dos provedores, nunca contra produção nem com credenciais encontradas na revisão (LEG-04). Escreva o teste afirmando o comportamento seguro, para que ele falhe enquanto a falha existir e passe depois da correção. Inclua uma checagem de controle que passe hoje, como o limite funcionando com o mesmo IP, para mostrar que o teste falha pelo motivo certo e não por preparação errada. Faça a contraprova: aplique uma correção mínima numa cópia temporária, confirme que o teste passa e que a suíte do projeto continua passando, e desfaça a cópia. Quando a falha é de configuração, versão ou arquivo exposto, a prova é a evidência objetiva: caminho, versão instalada, aviso de vulnerabilidade ou hash, nunca o valor de um segredo. Classifique cada achado como **comprovado por teste**, **comprovado por evidência**, **não reproduzido**, que deve ser rebaixado ou descartado no relatório, ou **não testável aqui**, que continua suspeito e registra o que falta para provar. Não altere o código do projeto sem autorização: entregue o teste e a correção mínima como arquivos separados.

### Modelo de relatório de segurança

Entregue um resumo para o responsável pelo produto e mantenha as evidências técnicas sob acesso restrito. Evite dados pessoais, credenciais, corpos de requisição e detalhes sensíveis desnecessários. Anexe o [registro da versão](#registro-da-versão).

| Parte | O que registrar |
| --- | --- |
| Conclusão | Decisão de publicar ou bloquear, riscos principais e justificativa |
| Escopo e limites | Data, versão ou commit, ambiente, componentes revisados, cobertura do histórico Git e áreas não verificadas |
| Método | Testes e revisões executados, ferramentas, versões e evidências com dados ocultados |
| Resultado | Totais por gravidade e situação, com separação entre problemas confirmados, corrigidos, pendentes e alertas descartados |
| Próximas ações | Riscos restantes, medidas temporárias, responsáveis, prazos e data da nova revisão |

Para cada problema confirmado, complete uma ficha como esta.

| Campo | Exemplo fictício de preenchimento |
| --- | --- |
| Identificador e referências | Achado 01 · PAG-04 · T15 e T46 |
| Problema e impacto | Em homologação, o sistema criou uma tarefa financeira para uma notificação sem assinatura. Isso pode gerar processamento indevido |
| Gravidade e motivo | Alta, pois um dado sem autenticação alcançou a fila financeira |
| Prova (AUD-03) | Comprovado por teste. O teste de regressão falha hoje, a checagem de controle passa e a contraprova com a correção mínima ficou verde |
| Evidência anterior | Resultado de teste com dados sintéticos e contagem de tarefas antes e depois |
| Correção aplicada | A validação obrigatória da assinatura passou a ocorrer antes da gravação na fila |
| Evidência após correção | Aviso inválido gera zero tarefas. Aviso válido confirmado produz uma única entrega mesmo se repetido |
| Situação | Correção confirmada em homologação. Verificação da configuração de produção pendente |

**Critério de encerramento** — Marque um achado como corrigido apenas depois de confirmar a correção com nova verificação. Se o teste ainda não foi repetido, indique “correção aplicada, verificação pendente”. Registre limitações de cobertura mesmo quando não houver achados.

## Registro da versão

Copie este quadro para cada revisão. Anexe evidências com acesso restrito e sem segredos. Marque cada regra como **verificada**, **pendente**, **falhou** ou **não aplicável**. Um teste planejado continua pendente até ser executado.

| Campo | Preencher na revisão |
| --- | --- |
| Versão, ambiente, data e revisor | |
| Fluxos alterados e regras aplicáveis | |
| Casos executados, resultados e links das evidências | |
| Itens não aplicáveis e respectivas justificativas | |
| Pendências, riscos, responsáveis e prazos | |
| Dono, substituto, canais de alerta e último teste de entrega | |
| Limites de abuso, prazos de sessão e procedimento de desbloqueio | |
| Evidência de restauração, plano de reversão e teste dos interruptores | |
| Obrigações legais e fiscais verificadas e responsável | |
| Decisão de publicação, motivo e responsável | |

## Mapa OWASP

Use as tabelas para localizar as regras relacionadas a cada família de risco. O mapeamento é de apoio à revisão e usa descrições resumidas em português. Uma regra pode contribuir para vários riscos. Validar um dos testes sugeridos não demonstra cobertura completa de uma categoria.

### Aplicações web

Referência do [OWASP Top 10 para aplicações web de 2025](https://owasp.org/Top10/2025/).

| Categoria | O que revisar | Regras de partida | Verificações |
| --- | --- | --- | --- |
| A01 | Acesso sem autorização | ACL-01 a ACL-04, BD-04 | T08, T09 |
| A02 | Configuração insegura | INF-01 a INF-03, CLD-02, CLD-03 | T18, T30, T40, T43, T48 |
| A03 | Cadeia de software vulnerável | IA-02, INF-04, WEB-04, DEV-01 a DEV-03 | T01, T33, T34, T45, T49 |
| A04 | Proteção criptográfica inadequada | AUT-04, INF-03, CRI-01, CRI-02 | T03, T31, T44 |
| A05 | Injeção | BD-02, WEB-02, VAL-01, VAL-03 | T10, T11, T41, T50 |
| A06 | Falhas de projeto | GOV-02, VAL-04, PAG-06 | T16, T27 |
| A07 | Falhas de autenticação | AUT-05 a AUT-07, REC-03, SES-02, SES-05 | T04 a T07, T51, T55 |
| A08 | Integridade de software ou dados | DEV-02, WEB-07, PAG-04 | T13, T15, T34, T46 |
| A09 | Registros e alertas insuficientes | OPS-01, MON-01 a MON-08 | T22 a T26, T42 |
| A10 | Tratamento inadequado de situações excepcionais | WEB-04, RES-01, PAG-07, OPS-05 | T12, T16, T38, T53 |

### APIs

Referência do [OWASP API Security Top 10 de 2023](https://owasp.org/API-Security/editions/2023/en/0x11-t10/).

| Categoria | O que revisar | Regras de partida | Verificações |
| --- | --- | --- | --- |
| API1 | Permissão sobre cada objeto | ACL-02, BD-04 | T08, T09 |
| API2 | Identidade e sessão | AUT-07, SES-01 a SES-05 | T04, T07, T55 |
| API3 | Campos que cada perfil pode ler e alterar | ACL-03, VAL-01 | T08, T11 |
| API4 | Limites de consumo e custo | WEB-01, API-02, RES-01 | T32, T38 |
| API5 | Permissão para executar uma função | ACL-01, ACL-04 | T08 |
| API6 | Automação abusiva de operações sensíveis | AUT-05, VAL-04, PAG-09 | T04, T17, T25 |
| API7 | Requisições do servidor para destinos indevidos | WEB-06, NET-03 | T13, T29 |
| API8 | Configurações de segurança da interface | INF-01, WEB-03, WEB-04 | T12, T18, T40, T43 |
| API9 | Inventário incompleto de rotas e versões | GOV-01, API-01 | T27, T32 |
| API10 | Confiança indevida em serviços integrados | WEB-07, PAG-04, API-04, DEV-03 | T13, T15, T32, T33, T46 |

### Aplicações com modelos de linguagem

Referência do [OWASP Top 10 para aplicações com IA generativa de 2025](https://genai.owasp.org/llm-top-10/). Esta tabela se aplica quando o produto usa um modelo. Para o uso da IA durante a programação, comece por IA-01 a IA-04.

| Categoria | O que revisar | Regras de partida |
| --- | --- | --- |
| LLM01 | Instruções indevidas recebidas em conteúdo externo | IA-05, IA-06 |
| LLM02 | Divulgação de informação privada | IA-06, IA-07, DAT-01, DAT-02 |
| LLM03 | Procedência de modelos, integrações e componentes | DEV-01 a DEV-03, IA-06 |
| LLM04 | Alterações indevidas nas fontes de dados e nos modelos | IA-06, DEV-02 |
| LLM05 | Tratamento inseguro do resultado do modelo | IA-07, VAL-03, WEB-02 |
| LLM06 | Permissões e autonomia excessivas | IA-05, IA-07 |
| LLM07 | Segredos e regras críticas nas instruções internas do modelo | IA-06, INF-02, ACL-01 |
| LLM08 | Isolamento e autorização nas buscas por similaridade | IA-06, ACL-02 |
| LLM09 | Decisões baseadas em conteúdo incorreto | IA-07, PAG-05 |
| LLM10 | Consumo sem limite | IA-07, WEB-01, OPS-02 |

## Glossário

| Termo | Significado prático |
| --- | --- |
| Ativo | Algo que precisa de proteção, como domínio, dinheiro, código, dados ou reputação |
| Ameaça, vulnerabilidade e risco | A ameaça pode provocar um dano. A vulnerabilidade é uma fragilidade. O risco considera a possibilidade e a consequência do dano |
| Evento, alerta e incidente | Evento é um fato registrado. Alerta pede atenção. Incidente exige resposta a uma situação que compromete ou ameaça a segurança |
| Autenticação e autorização | A primeira comprova a identidade. A segunda decide se ela pode agir sobre um recurso |
| MFA e passkey | MFA exige fatores de tipos diferentes. Uma passkey é uma credencial criptográfica ligada ao serviço, que pode usar verificação local do usuário |
| Sessão e token | A sessão mantém o contexto de acesso. Um token é uma credencial ou prova que pode ter finalidade e prazo específicos |
| JWT | Formato de token com declarações sobre identidade ou acesso. Uma assinatura válida não torna o conteúdo secreto |
| API e endpoint | A API define como sistemas interagem. Um endpoint é um ponto de acesso a uma operação |
| Payload | Conteúdo de uma mensagem ou requisição, sujeito a validação e autorização |
| Tenant e RLS | Tenant é a organização atendida pelo sistema. RLS é uma política do banco que limita quais linhas uma identidade pode ler ou gravar |
| ORM | Biblioteca que relaciona objetos do código com os dados do banco. O uso de consultas manuais ainda exige cuidado |
| XSS, CSRF e SSRF | Respectivamente, execução indevida no navegador, ação involuntária com credenciais do navegador e requisição do servidor a destino indevido |
| CORS e CSP | CORS regula o compartilhamento de respostas entre origens no navegador. CSP restringe conteúdo e fontes que uma página pode usar |
| Hash, criptografia e assinatura | Um hash produz um resumo. A criptografia protege o conteúdo. A assinatura permite verificar origem e integridade com a chave adequada |
| TLS e mTLS | TLS protege a comunicação. No TLS mútuo, cliente e servidor apresentam certificados para autenticação |
| Webhook | Aviso de um sistema para outro sobre um evento, como o recebimento de um Pix |
| Idempotência | Repetir a mesma operação lógica preserva o efeito pretendido sem duplicá-lo |
| Conciliação | Comparação entre registros independentes, como extrato do provedor e pedidos locais |
| WAF e firewall de rede | O WAF avalia requisições web. O firewall de rede controla comunicações entre sistemas e redes |
| DNS | Serviço que informa, entre outras coisas, onde encontrar o site e os servidores de correio de um domínio |
| SSH | Protocolo de acesso remoto seguro. Um login por SSH também precisa de autorização e auditoria |
| CI/CD | Automações que verificam, constroem e entregam versões de software |
| RPO e RTO | RPO indica quanto de dados se tolera perder em tempo. RTO indica quanto tempo se tolera ficar sem o serviço |
| Controlador e operador | Na LGPD, o controlador decide sobre o tratamento de dados pessoais e o operador o realiza em nome do controlador |
| Encarregado e RIPD | O encarregado é o canal entre controlador, titulares e ANPD. O RIPD documenta riscos de um tratamento e as medidas para reduzi-los |
| Registros de acesso | Data, hora e IP de uso de uma aplicação, que o Marco Civil manda guardar por seis meses em certos casos |
| MED | Mecanismo Especial de Devolução do Pix, que permite devolver valores em caso de fraude ou falha operacional |
| Certificado A1 | Certificado digital em arquivo, usado para assinar notas fiscais e outros documentos em nome da empresa |
| SRI | Verificação de integridade em que o navegador só executa um script externo se ele corresponder ao hash esperado |
| XXE e desserialização insegura | Ataques que exploram leitores de XML com entidades externas ou a recriação de objetos a partir de dados recebidos |

[Voltar ao início](#atlas-de-cibersegurança-para-aplicações-e-servidores)

## Referências

Estas fontes orientam a implementação e a revisão. Normas legais e regulamentos mudam: confira a versão vigente antes de cada revisão anual. Os exemplos de limites, prazos operacionais e política de alertas são escolhas para o projeto. Para avaliar cobertura formal, compare a aplicação com os requisitos individuais da norma aplicável. Este guia não certifica conformidade.

| Tema | Leituras técnicas e normativas |
| --- | --- |
| Revisão de segurança | [OWASP ASVS 5.0.0, com tradução para português brasileiro](https://asvs.owasp.org/downloads/) · [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final) |
| Desenvolvimento com IA | [OWASP Secure Coding with AI](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Coding_with_AI_Cheat_Sheet.html) · [Segurança de agentes de IA](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) |
| Senhas e fatores | [NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html) · [Armazenamento de senhas](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) · [Recuperação](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html) · [MFA](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html) |
| Sessões e identidade | [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) · [Validação do token do Google](https://developers.google.com/identity/gsi/web/guides/verify-google-id-token) · [OpenID Connect](https://openid.net/specs/openid-connect-core-1_0.html) · [OAuth 2.0, RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) · [JWT, RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) |
| Permissões e banco | [Autorização](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) · [Isolamento entre organizações](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html) · [Segurança do banco](https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html) · [RLS no PostgreSQL](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) |
| Injeção e conteúdo enviado pelo cliente | [Prevenção de injeção](https://cheatsheetseries.owasp.org/cheatsheets/Injection_Prevention_Cheat_Sheet.html) · [Validação de entradas](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) · [Atribuição indevida de campos](https://cheatsheetseries.owasp.org/cheatsheets/Mass_Assignment_Cheat_Sheet.html) · [Lógica de negócio](https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html) |
| Web e API | [REST](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html) · [CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) · [CSP](https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html) · [Uploads](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) · [SSRF](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) |
| Proteção no navegador | [CORS na MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS) · [Prevenção de XSS](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html) · [Cabeçalhos HTTP](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html) |
| Pagamentos e notificações | [OWASP sobre integrações financeiras](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) · [Webhooks](https://cheatsheetseries.owasp.org/cheatsheets/Webhook_Security_Cheat_Sheet.html) · [API Pix do Banco Central](https://github.com/bacen/pix-api) · [Exemplo de mTLS da Efí](https://dev.efipay.com.br/docs/api-pix/webhooks/) · [Idempotência na Stripe](https://docs.stripe.com/api/idempotent_requests) · [Outbox transacional](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) |
| Cartões | [PCI DSS](https://www.pcisecuritystandards.org/document_library/) · [Processamento terceirizado](https://www.pcisecuritystandards.org/faqs/does-pci-dss-apply-to-merchants-who-outsource-all-payment-processing-operations-and-never-store-process-or-transmit-cardholder-data/) · [Proibição de retenção do CVV](https://www.pcisecuritystandards.org/faqs/are-merchants-allowed-to-request-card-verification-codes-values-from-cardholders/) |
| Infraestrutura e automação | [Gestão de segredos](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) · [TLS](https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html) · [CI/CD](https://cheatsheetseries.owasp.org/cheatsheets/CI_CD_Security_Cheat_Sheet.html) |
| Privacidade no Brasil | [LGPD, texto compilado](https://planalto.gov.br/ccivil_03/_ato2015-2018/lei/l13709compilado.htm) · [Resolução CD/ANPD 15/2024](https://bibliotecadigital.mj.gov.br/bitstream/1/12879/2/RES_ANPD_2024_15.html) · [ANPD: resoluções e guias, inclusive encarregado, pequeno porte, transferência internacional e cookies](https://www.gov.br/anpd/pt-br) |
| Outras leis brasileiras | [Marco Civil da Internet](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2014/lei/l12965.htm) · [Decreto 8.771/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8771.htm) · [Código de Defesa do Consumidor](https://www.planalto.gov.br/ccivil_03/leis/l8078compilado.htm) · [Decreto 7.962/2013, comércio eletrônico](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/decreto/d7962.htm) · [ECA Digital, Lei 15.211/2025](https://legis.senado.leg.br/norma/41465823) · [Código Penal, art. 154-A](https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm) |
| Fiscal e Pix | [Portal da NF-e](https://www.nfe.fazenda.gov.br/) · [NFS-e Nacional](https://www.gov.br/nfse) · [Pix e MED no Banco Central](https://www.bcb.gov.br/estabilidadefinanceira/pix) |
| Alertas e bloqueios | [OWASP Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · [Proteção contra abuso de credenciais](https://cheatsheetseries.owasp.org/cheatsheets/Credential_Stuffing_Prevention_Cheat_Sheet.html) · [WebSockets](https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html) · [CIS Control 13](https://cas.docs.cisecurity.org/en/latest/source/Controls13/) |
| Continuidade e resposta | [NIST CSF 2.0](https://www.nist.gov/cyberframework) · [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) |
| Riscos e governança | [NIST CSF para organizações pequenas](https://www.nist.gov/itl/smallbusinesscyber/nist-cybersecurity-framework-0) · [CIS Controls](https://www.cisecurity.org/controls/cis-controls-list) · [Modelagem de ameaças](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) · [Comunicação de vulnerabilidades](https://cheatsheetseries.owasp.org/cheatsheets/Vulnerability_Disclosure_Cheat_Sheet.html) · [security.txt, RFC 9116](https://www.rfc-editor.org/rfc/rfc9116) |
| Pessoas, rede e correio | [Cartilha do CERT.br](https://cartilha.cert.br/) · [NIST Zero Trust](https://csrc.nist.gov/pubs/sp/800/207/final) · [Autenticação de remetentes](https://support.google.com/mail/answer/81126?hl=pt-BR) |
| Nuvem e servidores | [Infraestrutura como código](https://cheatsheetseries.owasp.org/cheatsheets/Infrastructure_as_Code_Security_Cheat_Sheet.html) · [Docker](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html) · [Kubernetes](https://cheatsheetseries.owasp.org/cheatsheets/Kubernetes_Security_Cheat_Sheet.html) |
| Dados e chaves | [Criptografia de dados armazenados](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) · [Gestão de chaves](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) · [Riscos em arquivos CSV](https://owasp.org/www-community/attacks/CSV_Injection) |
| Interfaces e dispositivos | [GraphQL](https://cheatsheetseries.owasp.org/cheatsheets/GraphQL_Cheat_Sheet.html) · [Segurança de aplicativos móveis, OWASP MASVS](https://mas.owasp.org/MASVS/) · [Prevenção de instruções indevidas em IA](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) |
| Integridade do software | [OWASP sobre cadeia de software](https://cheatsheetseries.owasp.org/cheatsheets/Software_Supply_Chain_Security_Cheat_Sheet.html) · [Especificação SLSA](https://slsa.dev/spec/v1.2/) |

[Voltar ao início](#atlas-de-cibersegurança-para-aplicações-e-servidores)

## Histórico de versões

**2.1 · 16/12/2026**

- **Nova regra.** AUD-03 (prova dos achados): teste que falha enquanto a falha existe, checagem de controle, contraprova com correção mínima em cópia temporária e classificação de cada achado. 116 regras.

**2.0 · 16/12/2026**

- **Correções.** WEB-02 misturava XSS com desserialização e scripts de terceiros: esses pontos foram para VAL-03 e WEB-04. AUT-04 agora trata o limite de 72 bytes do bcrypt, que contrariava AUT-03. PAG-04 deixou de exigir o desligamento do webhook em provedores Pix sem assinatura: o aviso pode servir só como gatilho de consulta autenticada, sem que seu conteúdo seja usado. O link do NIST CSF foi corrigido.
- **Novas regras.** SES-05 (login com Google), API-04 (chaves e webhooks emitidos pela aplicação), OPS-05 (interruptores de emergência), PRIV-05 (cookies e rastreadores), PRIV-06 (encarregado, contratos, transferência internacional e RIPD), LEG-01 a LEG-04 (Marco Civil, comércio eletrônico, ECA Digital e autorização de testes) e FIS-01 a FIS-02 (nota fiscal e certificado digital).
- **Regras reforçadas.** Pacotes inexistentes sugeridos pela IA e arquivos de regras de agentes (IA-01, IA-02), MFA contra troca de chip e fadiga de aprovação (AUT-07), enumeração no cadastro (AUT-06), `alg: none` (SES-03), redirecionamento aberto e CSRF no login (WEB-03), SRI, cabeçalho `Host` e listagem de diretórios (WEB-04), SVG, HTML, metadados e caminhos em compactados (WEB-05), DNS entre checagem e conexão (WEB-06), *prototype pollution*, XXE e limites de tamanho (VAL-01, VAL-03), MED e *chargeback* (PAG-08), bancos e caches expostos (BD-01), portas e SSH (CLD-03), gerador aleatório e comparação em tempo constante (CRI-01), scripts de instalação e versões recém-publicadas (INF-04), variáveis públicas de frameworks e apps (INF-02), backups fora do alcance de produção (OPS-03), exfiltração por imagens na resposta da IA (IA-07) e direitos do titular com prazo (PRIV-02).
- **Estrutura.** 115 regras, 30 itens de segurança, 51 ameaças e 56 verificações. Novos testes T48 a T56.

**1.1** · Versão anterior.

