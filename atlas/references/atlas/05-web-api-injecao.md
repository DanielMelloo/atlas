<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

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

