<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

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

[Voltar à triagem](#triagem) · [Voltar ao catálogo](11-ameacas.md#catálogo-de-ameaças) · [Voltar ao início](00-inicio.md#atlas-de-cibersegurança-para-aplicações-e-servidores)

