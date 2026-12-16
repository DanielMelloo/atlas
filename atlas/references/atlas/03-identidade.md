<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->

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

