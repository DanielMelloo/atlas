<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

## Catálogo de ameaças

Comece pelo sinal observado e siga o link da última coluna. Os sinais orientam a triagem e precisam ser comparados com mudanças autorizadas, atividade habitual e outras evidências. Falta de alerta não comprova ausência de incidente. As siglas em inglês ajudam a reconhecer os nomes usados por provedores e ferramentas.

[Contas](#contas-e-identidade) · [Entrada e acesso](#entrada-e-controle-de-acesso) · [Dinheiro](#dinheiro-e-regras-do-negócio) · [Infraestrutura](#infraestrutura-e-informações) · [Fornecedores e IA](#fornecedores-e-automação)

### Contas e identidade

| Ameaça | Sinal a investigar | Controle | Resposta |
| --- | --- | --- | --- |
| Phishing e falso suporte | Pedido inesperado de código, senha ou alteração urgente de contato | END-02, AUT-07 | [P09](12-resposta-incidentes.md#p09-domínio-ou-correio) |
| Tentativas repetidas de senha | Muitas recusas na mesma conta com aumento de latência ou custo | AUT-05, MON-07 | [P06](12-resposta-incidentes.md#p06-abuso-de-requisições) |
| Uso de credenciais vazadas (*credential stuffing*) | Falhas em várias contas e acessos bem-sucedidos fora do padrão | AUT-03, AUT-07 | [P02](12-resposta-incidentes.md#p02-conta-de-cliente) |
| Abuso da recuperação de conta | Mensagens de redefinição recorrentes ou fator alterado sem reconhecimento | REC-01 a REC-05 | [P02](12-resposta-incidentes.md#p02-conta-de-cliente) |
| Fadiga de MFA | Repetidas solicitações de aprovação que o usuário não iniciou | AUT-07, MON-02 | [P02](12-resposta-incidentes.md#p02-conta-de-cliente) |
| Roubo ou reutilização de sessão | Atividade incompatível com o histórico após login válido | SES-02, SES-03 | [P02](12-resposta-incidentes.md#p02-conta-de-cliente) |
| Escalada de privilégio | Nova permissão administrativa sem solicitação aprovada | ACL-04, MON-01 | [P01](12-resposta-incidentes.md#p01-acesso-administrativo) |
| Dispositivo perdido ou comprometido | Sessão ativa em equipamento extraviado ou alerta de proteção do aparelho | END-01, MOB-01 | [P02](12-resposta-incidentes.md#p02-conta-de-cliente) ou [P01](12-resposta-incidentes.md#p01-acesso-administrativo) |
| Troca de chip (*SIM swap*) ou invasão do e-mail de recuperação | Celular perde sinal de repente, fator ou contato trocado e redefinições não reconhecidas | AUT-07, REC-04, REC-05 | [P02](12-resposta-incidentes.md#p02-conta-de-cliente) e [P09](12-resposta-incidentes.md#p09-domínio-ou-correio) |
| Login social forjado | Acesso com token emitido para outro aplicativo ou com e-mail não verificado | SES-04, SES-05 | [P02](12-resposta-incidentes.md#p02-conta-de-cliente) |

### Entrada e controle de acesso

| Ameaça | Sinal a investigar | Controle | Resposta |
| --- | --- | --- | --- |
| Injeção SQL ou NoSQL | Erros de consulta associados a entradas não previstas ou volume de leitura anormal | BD-02, VAL-03 | [P06](12-resposta-incidentes.md#p06-abuso-de-requisições) |
| Injeção de comandos, código ou templates | Processo inesperado iniciado pela aplicação ou falha de renderização fora do padrão | VAL-03, CLD-03 | [P07](12-resposta-incidentes.md#p07-servidor-comprometido) |
| Script indevido no navegador (XSS) | Relatos de conteúdo ativo inesperado ou violações de CSP após exibição de conteúdo salvo | WEB-02, VAL-03 | [P06](12-resposta-incidentes.md#p06-abuso-de-requisições) |
| Ação involuntária com sessão válida (CSRF) | Alteração contestada pelo usuário e falhas de verificação de origem | WEB-03, REC-04 | [P02](12-resposta-incidentes.md#p02-conta-de-cliente) |
| Adulteração de payload e atribuição indevida de campos | Rejeições de campos de privilégio, valor ou estado fora do contrato | ACL-03, VAL-01, VAL-02 | [P06](12-resposta-incidentes.md#p06-abuso-de-requisições) |
| Acesso ao objeto de outro usuário (IDOR ou BOLA) | Registro, download ou resposta pertencente a outra pessoa | ACL-02, BD-04 | [P04](12-resposta-incidentes.md#p04-exposição-de-dados) |
| Acesso indevido a função administrativa (BFLA) | Ação restrita atribuída a perfil sem autorização | ACL-01, ACL-04 | [P01](12-resposta-incidentes.md#p01-acesso-administrativo) |
| Requisição do servidor a destino indevido (SSRF) | Importação associada a tráfego para um serviço não permitido | WEB-06, NET-03 | [P07](12-resposta-incidentes.md#p07-servidor-comprometido) |
| Upload malicioso ou acesso fora da pasta permitida | Arquivo em quarentena, tipo divergente ou acesso fora da área prevista | WEB-05, VAL-03 | [P06](12-resposta-incidentes.md#p06-abuso-de-requisições) |
| Vazamento por cache ou canal em tempo real | Resposta de outra empresa após troca de conta, organização ou canal | ACL-02, API-02 | [P04](12-resposta-incidentes.md#p04-exposição-de-dados) |
| Redirecionamento aberto e página embutida (*clickjacking*) | Link do próprio domínio levando a site externo ou página exibida dentro de outro site | WEB-03, WEB-04 | [P06](12-resposta-incidentes.md#p06-abuso-de-requisições) |
| Processamento inseguro de formatos (XXE, desserialização, *prototype pollution*) | Leitura de arquivo local, erros de parser ou propriedades globais alteradas após uma requisição | VAL-01, VAL-03 | [P07](12-resposta-incidentes.md#p07-servidor-comprometido) |

### Dinheiro e regras do negócio

| Ameaça | Sinal a investigar | Controle | Resposta |
| --- | --- | --- | --- |
| Fraude de preço, frete ou desconto | Total enviado difere do cálculo autorizado | PAG-02, VAL-02 | [P05](12-resposta-incidentes.md#p05-incidente-financeiro) |
| Falsa confirmação de pagamento | Pedido aparece pago sem recebimento conciliado | PAG-04, PAG-05 | [P05](12-resposta-incidentes.md#p05-incidente-financeiro) |
| Repetição de eventos (*replay*) | Mais de um crédito ou benefício ligado ao mesmo recebimento | PAG-06, VAL-04 | [P05](12-resposta-incidentes.md#p05-incidente-financeiro) |
| Condição de corrida | Saldo ou estoque inconsistente após operações simultâneas | BD-03, PAG-09 | [P05](12-resposta-incidentes.md#p05-incidente-financeiro) |
| Abuso de tentativas com cartões | Muitas recusas de pagamento em sequência e aumento da taxa de fraude | WEB-01, PAG-10 | [P05](12-resposta-incidentes.md#p05-incidente-financeiro) |
| Desvio de saque ou reembolso | Destino recém-alterado seguido de uma saída incomum | PAG-09, MON-02 | [P05](12-resposta-incidentes.md#p05-incidente-financeiro) |
| Abuso de cupons, convites ou testes gratuitos | Consumo concentrado de benefícios incompatível com o uso normal | AUT-02, BD-03, WEB-01 | [P06](12-resposta-incidentes.md#p06-abuso-de-requisições) |
| Devolução fraudulenta após entrega (MED ou *chargeback*) | Devoluções concentradas depois do consumo do produto ou do saque | PAG-08, PAG-10 | [P05](12-resposta-incidentes.md#p05-incidente-financeiro) |
| Nota fiscal duplicada ou sem venda | Nota sem pagamento conciliado ou duas notas para o mesmo pedido | FIS-01, PAG-03 | [P05](12-resposta-incidentes.md#p05-incidente-financeiro) |

### Infraestrutura e informações

| Ameaça | Sinal a investigar | Controle | Resposta |
| --- | --- | --- | --- |
| Segredo exposto | Aviso do repositório, chave detectada no cliente ou uso fora do ambiente previsto | INF-02, CRI-02 | [P03](12-resposta-incidentes.md#p03-segredo-exposto) |
| Certificado digital vazado | Arquivo `.pfx` fora do cofre ou notas emitidas sem venda reconhecida | FIS-02, INF-02 | [P03](12-resposta-incidentes.md#p03-segredo-exposto) |
| Serviço interno exposto na internet | Porta de banco, cache, busca ou painel respondendo publicamente | CLD-03, BD-01 | [P04](12-resposta-incidentes.md#p04-exposição-de-dados) e [P07](12-resposta-incidentes.md#p07-servidor-comprometido) |
| Banco, arquivo ou backup público | Mudança de compartilhamento ou acesso sem identidade esperada | BD-01, CLD-02 | [P04](12-resposta-incidentes.md#p04-exposição-de-dados) |
| Extração indevida de dados | Exportação ou tráfego de saída acima do padrão e sem justificativa | DAT-02, MON-04 | [P04](12-resposta-incidentes.md#p04-exposição-de-dados) |
| Abuso de privilégio interno | Acesso excepcional sem chamado, motivo ou vínculo com o cliente | ACL-04, OPS-01 | [P01](12-resposta-incidentes.md#p01-acesso-administrativo) |
| Movimento lateral | Comunicação inédita entre serviços ou nova identidade usada em várias máquinas | NET-03, MON-04 | [P07](12-resposta-incidentes.md#p07-servidor-comprometido) |
| Software malicioso ou uso indevido de recursos | Processo desconhecido acompanhado de consumo ou tráfego incomum | END-01, CLD-03 | [P07](12-resposta-incidentes.md#p07-servidor-comprometido) |
| Sequestro de dados (*ransomware*) | Arquivos subitamente ilegíveis, mudanças em massa ou tentativa de remoção de cópias | OPS-03, RES-02 | [P11](12-resposta-incidentes.md#p11-perda-ou-sequestro-de-dados) |
| Negação de serviço (DoS ou DDoS) | Saturação de conexões, filas e recursos com indisponibilidade | WEB-01, RES-01 | [P10](12-resposta-incidentes.md#p10-indisponibilidade-ou-custo) |
| Sequestro de domínio ou de e-mail | Alteração de DNS, destino de correio ou encaminhamento não reconhecido | NET-01, NET-02 | [P09](12-resposta-incidentes.md#p09-domínio-ou-correio) |
| Sequestro de subdomínio | Registro DNS aponta para serviço de nuvem desativado ou não reivindicado | NET-01 | [P09](12-resposta-incidentes.md#p09-domínio-ou-correio) |
| Perda de visibilidade | Ausência de eventos esperados ou alteração do destino dos alertas | MON-03, MON-08 | [P12](12-resposta-incidentes.md#p12-monitoramento-interrompido) |

### Fornecedores e automação

| Ameaça | Sinal a investigar | Controle | Resposta |
| --- | --- | --- | --- |
| Dependência ou versão adulterada | Procedência inválida ou artefato publicado diferente do aprovado | INF-04, DEV-02 | [P08](12-resposta-incidentes.md#p08-versão-ou-fornecedor) |
| Pacote inexistente sugerido pela IA (*slopsquatting*) | Pacote recém-criado, sem histórico, com o nome indicado pelo assistente | IA-02, INF-04 | [P08](12-resposta-incidentes.md#p08-versão-ou-fornecedor) |
| Integração comprometida | Mudança de escopo, remetente ou comportamento fora do contrato | WEB-07, DEV-03 | [P08](12-resposta-incidentes.md#p08-versão-ou-fornecedor) |
| Injeção de instruções na IA (*prompt injection*) | Ações sugeridas por conteúdo externo fora do pedido autorizado | IA-02, IA-06 | [P13](12-resposta-incidentes.md#p13-automação-ou-ia) |
| Vazamento pela memória ou busca da IA | Resposta cita material privado sem vínculo com o usuário | IA-06, DAT-01 | [P04](12-resposta-incidentes.md#p04-exposição-de-dados) e [P13](12-resposta-incidentes.md#p13-automação-ou-ia) |
| Autonomia ou consumo excessivo | Chamadas em sequência fora do orçamento ou ações sem aprovação | IA-05, IA-07 | [P13](12-resposta-incidentes.md#p13-automação-ou-ia) |
| Vazamento por link ou imagem na resposta da IA | Resposta contém URL externa com trechos da conversa ou de documentos | IA-07, WEB-04 | [P04](12-resposta-incidentes.md#p04-exposição-de-dados) e [P13](12-resposta-incidentes.md#p13-automação-ou-ia) |

[Voltar ao início](00-inicio.md#atlas-de-cibersegurança-para-aplicações-e-servidores)

