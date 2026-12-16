# Receita: Node.js + Express

Aplique junto com as regras do atlas. Confira a documentação da versão instalada antes de copiar trechos.

## Base segura (WEB-03, WEB-04, WEB-01, INF-01)

```js
import express from 'express';
import helmet from 'helmet';
import cors from 'cors';

const app = express();
app.set('trust proxy', 1); // só se houver exatamente um proxy conhecido na frente (MON-05)
app.use(helmet());          // CSP, nosniff, HSTS, frame-ancestors etc. Ajuste a CSP ao front.
app.use(cors({ origin: ['https://app.exemplo.com.br'], credentials: true })); // omita se mesma origem

// Webhook antes do parser JSON: precisa do corpo bruto (PAG-04)
app.post('/webhooks/stripe', express.raw({ type: 'application/json', limit: '1mb' }), webhookStripe);

app.use(express.json({ limit: '100kb' }));
```

- Valide toda configuração na inicialização (por exemplo com `zod` sobre `process.env`) e encerre se faltar algo (INF-01).
- Manipulador de erro final sem `stack` na resposta. Registre o erro com ID de correlação.

## Validação e campos (VAL-01, ACL-03)

```js
const CriarPedido = z.object({
  itens: z.array(z.object({ produtoId: z.string().uuid(), qtd: z.number().int().min(1).max(20) })).min(1).max(50),
  cupom: z.string().max(32).optional(),
}).strict(); // recusa preco, status, userId etc.
```

Nunca use `Object.assign(registro, req.body)` ou spread do corpo em gravações. Não mescle objetos recebidos em objetos do servidor sem recusar `__proto__`, `constructor` e `prototype`.

## Banco (BD-02)

```js
await pool.query('select * from pedidos where id = $1 and user_id = $2', [id, req.user.id]);
```

Sempre filtre pelo dono ou pela organização (ACL-02). No Prisma, use `$queryRaw` com template marcado, nunca `$queryRawUnsafe`.

## Senhas e sessão (AUT-04, SES-01, SES-02)

```js
import argon2 from 'argon2';
const hash = await argon2.hash(senha, { type: argon2.argon2id, memoryCost: 19456, timeCost: 2, parallelism: 1 });
```

- Sessão em cookie: `{ httpOnly: true, secure: true, sameSite: 'lax', maxAge }`, store compartilhado (Redis) e `req.session.regenerate()` após o login.
- CSRF para rotas com cookie: biblioteca mantida de token sincronizado ou double-submit (por exemplo `csrf-csrf`) mais conferência de `Origin`. O pacote `csurf` está descontinuado.

## Limites (AUT-05, MON-06)

`express-rate-limit` com store Redis (`rate-limit-redis`) para valer entre instâncias. Limites separados para login, cadastro, recuperação, envio de códigos e rotas caras.

## Login com Google (SES-05)

```js
import { OAuth2Client } from 'google-auth-library';
const cliente = new OAuth2Client(process.env.GOOGLE_CLIENT_ID);
const ticket = await cliente.verifyIdToken({ idToken: credential, audience: process.env.GOOGLE_CLIENT_ID });
const p = ticket.getPayload();
if (!p?.email_verified) throw new Error('e-mail não verificado');
// identifique a conta por p.sub; confira p.hd no servidor se restringir a uma empresa
```

No One Tap com POST, compare o cookie `g_csrf_token` com `req.body.g_csrf_token` antes de verificar o token.

## Arquivos e processos (WEB-05, VAL-03)

- `multer` com `limits: { fileSize, files }`, armazenamento fora da pasta pública e verificação do tipo real (por exemplo `file-type`).
- Use `execFile`/`spawn` com lista de argumentos. Nunca `exec` com texto do usuário.
- Caminhos: `path.resolve(base, nome)` e confira se o resultado começa com `base + path.sep`.

## Dependências (INF-04)

`npm ci` no CI, `npm audit --omit=dev`, lockfile versionado e `ignore-scripts=true` no `.npmrc`, liberando scripts só dos pacotes que precisam.
