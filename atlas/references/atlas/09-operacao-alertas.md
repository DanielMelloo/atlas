<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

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

