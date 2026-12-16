<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

# Atlas de cibersegurança para aplicações e servidores

**Edição 2.1 · 16/12/2026 · Desenvolvimento com IA, infraestrutura, pagamentos e resposta a incidentes**

**Revisar até 16/12/2027.** Leis, resoluções da ANPD, leiautes fiscais e padrões técnicos mudam. Depois dessa data, confira as referências antes de confiar nos prazos e números deste atlas.

[116 regras](#como-usar) · [51 ameaças](11-ameacas.md#catálogo-de-ameaças) · [13 procedimentos de resposta](12-resposta-incidentes.md#resposta-a-incidentes) · [56 verificações](13-testes.md#testes-de-aceitação) · [10 critérios de publicação](01-publicacao.md#bloqueios-de-publicação) · [O que mudou na 2.1](15-referencias.md#histórico-de-versões)

Este atlas acompanha uma aplicação conectada à internet, do computador de quem programa até a recuperação depois de um incidente. Use-o para orientar o assistente de código, revisar mudanças, configurar a produção e responder a alertas. Inclui orientações para o Brasil. Adapte os controles ao risco, à arquitetura e aos contratos do produto. Nenhuma lista garante segurança total.

| O que você precisa fazer agora? | Comece aqui |
| --- | --- |
| Recebi um alerta ou vi algo estranho | [Triagem e resposta](12-resposta-incidentes.md#resposta-a-incidentes) · [Quando bloquear](09-operacao-alertas.md#quando-avisar-limitar-ou-interromper) |
| Quero entender um tipo de ataque e como me proteger | [Catálogo de ameaças](11-ameacas.md#catálogo-de-ameaças) · [Glossário](15-referencias.md#glossário) |
| Estou planejando a aplicação | [Mapa do sistema](#mapa-do-sistema) · [Inventário e riscos](#inventário-e-riscos) |
| Vou pedir uma mudança à IA | [Instrução pronta](02-ia-no-desenvolvimento.md#texto-para-incluir-no-pedido-ao-assistente) · [Regras para desenvolvimento](02-ia-no-desenvolvimento.md#desenvolvimento-com-ia) |
| Estou configurando a hospedagem ou o celular | [Proteção por ambiente](10-ambientes.md#proteção-por-ambiente) · [Alertas ao dono](09-operacao-alertas.md#alertas-ao-dono-e-bloqueios) |
| Preciso organizar o acompanhamento de produção | [Operação e incidentes](09-operacao-alertas.md#operação-e-incidentes) · [Frequência das revisões](09-operacao-alertas.md#frequência-sugerida) |
| Quero conferir as proteções essenciais | [30 itens de segurança](01-publicacao.md#30-itens-de-segurança) · [Revisão e relatório](14-revisao-relatorio.md#revisão-de-segurança-e-relatório) |
| Vendo para consumidores, emito nota ou trato dados pessoais | [LGPD](08-lgpd-legal-fiscal.md#privacidade-e-lgpd) · [Obrigações legais e fiscais](08-lgpd-legal-fiscal.md#obrigações-legais-e-fiscais-no-brasil) |
| Preciso liberar uma versão | [Bloqueios](01-publicacao.md#bloqueios-de-publicação) · [Testes](13-testes.md#testes-de-aceitação) · [Registro](14-revisao-relatorio.md#registro-da-versão) |
| Quero revisar os padrões de segurança | [Mapa OWASP](15-referencias.md#mapa-owasp) · [Referências](15-referencias.md#referências) |

**Regra central** — Antes de uma operação protegida, o servidor deve saber quem está agindo, sobre qual recurso, com qual permissão e em qual estado da operação. Se não conseguir confirmar qualquer um desses pontos, deve recusar a ação ou deixá-la pendente, sem conceder acesso, crédito ou produto.

## Como usar

1. Antes de programar, descreva o fluxo, os dados envolvidos, quem pode executar cada ação e o que pode dar errado. Escolha as regras aplicáveis.
2. Na revisão, associe os identificadores das regras a testes ou evidências de configuração. Use dados fictícios e o ambiente de testes do provedor.
3. Antes de publicar, confira os [bloqueios](01-publicacao.md#bloqueios-de-publicação), execute os [testes de aceitação](13-testes.md#testes-de-aceitação) e preencha o [registro da versão](14-revisao-relatorio.md#registro-da-versão).

Os códigos em negrito identificam regras, como **PAG-05**. As verificações vão de T01 a T56 e os procedimentos de resposta vão de P01 a P13. Use a busca do editor para saltar até qualquer código. Um mesmo incidente pode exigir vários procedimentos.

**Exemplo de uso** — Se um cliente relata que pagou duas vezes, siga [P05](12-resposta-incidentes.md#p05-incidente-financeiro) para conferir os registros antes de movimentar dinheiro. Depois revise [PAG-03 e PAG-06](06-pagamentos.md#pagamentos) e execute [T14 e T16](13-testes.md#testes-de-aceitação) com dados de teste para verificar a correção.

| Para revisar | Consulte |
| --- | --- |
| Desenvolvimento | [Uso de IA](02-ia-no-desenvolvimento.md#desenvolvimento-com-ia) · [Instrução para o assistente](02-ia-no-desenvolvimento.md#texto-para-incluir-no-pedido-ao-assistente) |
| Acesso | [Login](03-identidade.md#cadastro-e-login) · [Recuperação](03-identidade.md#recuperação-e-alteração-de-conta) · [Sessões](03-identidade.md#sessões-e-login-externo) · [Permissões](04-permissoes-banco.md#permissões-e-isolamento) |
| Dados e transações | [Banco](04-permissoes-banco.md#banco-de-dados) · [Web e API](05-web-api-injecao.md#web-api-e-arquivos) · [Injeção e adulteração do payload](05-web-api-injecao.md#injeção-de-código-e-adulteração-de-requisições) · [Pagamentos](06-pagamentos.md#pagamentos) |
| Acesso suspeito | [Alertas ao dono](09-operacao-alertas.md#alertas-ao-dono-e-bloqueios) · [Quando bloquear ou isolar](09-operacao-alertas.md#quando-avisar-limitar-ou-interromper) |
| Produção | [Infraestrutura](07-infraestrutura.md#infraestrutura-e-entrega) · [LGPD](08-lgpd-legal-fiscal.md#privacidade-e-lgpd) · [Legal e fiscal](08-lgpd-legal-fiscal.md#obrigações-legais-e-fiscais-no-brasil) · [Operação](09-operacao-alertas.md#operação-e-incidentes) · [Referências](15-referencias.md#referências) |
| Pessoas e serviços | [Dispositivos e suporte](10-ambientes.md#pessoas-e-dispositivos) · [Rede e domínio](10-ambientes.md#rede-domínio-e-correio) · [Nuvem](10-ambientes.md#nuvem-e-servidores) · [Fornecedores](10-ambientes.md#fornecedores-e-cadeia-de-software) |
| Tecnologias | [Criptografia](10-ambientes.md#criptografia-e-chaves) · [APIs e filas](10-ambientes.md#apis-e-filas) · [Aplicativos móveis](10-ambientes.md#aplicativos-móveis) · [IA no produto](10-ambientes.md#ia-no-produto) · [Dados](10-ambientes.md#circulação-dos-dados) · [Continuidade](10-ambientes.md#continuidade-do-serviço) |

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

