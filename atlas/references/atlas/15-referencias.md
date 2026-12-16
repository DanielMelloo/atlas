<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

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

[Voltar ao início](00-inicio.md#atlas-de-cibersegurança-para-aplicações-e-servidores)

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

[Voltar ao início](00-inicio.md#atlas-de-cibersegurança-para-aplicações-e-servidores)

## Histórico de versões

**2.1 · 16/12/2026**

- **Nova regra.** AUD-03 (prova dos achados): teste que falha enquanto a falha existe, checagem de controle, contraprova com correção mínima em cópia temporária e classificação de cada achado. 116 regras.

**2.0 · 16/12/2026**

- **Correções.** WEB-02 misturava XSS com desserialização e scripts de terceiros: esses pontos foram para VAL-03 e WEB-04. AUT-04 agora trata o limite de 72 bytes do bcrypt, que contrariava AUT-03. PAG-04 deixou de exigir o desligamento do webhook em provedores Pix sem assinatura: o aviso pode servir só como gatilho de consulta autenticada, sem que seu conteúdo seja usado. O link do NIST CSF foi corrigido.
- **Novas regras.** SES-05 (login com Google), API-04 (chaves e webhooks emitidos pela aplicação), OPS-05 (interruptores de emergência), PRIV-05 (cookies e rastreadores), PRIV-06 (encarregado, contratos, transferência internacional e RIPD), LEG-01 a LEG-04 (Marco Civil, comércio eletrônico, ECA Digital e autorização de testes) e FIS-01 a FIS-02 (nota fiscal e certificado digital).
- **Regras reforçadas.** Pacotes inexistentes sugeridos pela IA e arquivos de regras de agentes (IA-01, IA-02), MFA contra troca de chip e fadiga de aprovação (AUT-07), enumeração no cadastro (AUT-06), `alg: none` (SES-03), redirecionamento aberto e CSRF no login (WEB-03), SRI, cabeçalho `Host` e listagem de diretórios (WEB-04), SVG, HTML, metadados e caminhos em compactados (WEB-05), DNS entre checagem e conexão (WEB-06), *prototype pollution*, XXE e limites de tamanho (VAL-01, VAL-03), MED e *chargeback* (PAG-08), bancos e caches expostos (BD-01), portas e SSH (CLD-03), gerador aleatório e comparação em tempo constante (CRI-01), scripts de instalação e versões recém-publicadas (INF-04), variáveis públicas de frameworks e apps (INF-02), backups fora do alcance de produção (OPS-03), exfiltração por imagens na resposta da IA (IA-07) e direitos do titular com prazo (PRIV-02).
- **Estrutura.** 115 regras, 30 itens de segurança, 51 ameaças e 56 verificações. Novos testes T48 a T56.

**1.1** · Versão anterior.

