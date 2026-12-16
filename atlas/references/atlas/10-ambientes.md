<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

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

[Voltar ao início](00-inicio.md#atlas-de-cibersegurança-para-aplicações-e-servidores)

