# Receita: Next.js + Supabase

Aplique junto com as regras do atlas. Confira a documentação da versão instalada antes de copiar trechos.

## Chaves e clientes (INF-02, BD-04)

- A chave `anon`/publicável pode ir para o navegador. A `service_role` ignora RLS e **só** existe em código de servidor, lida de variável sem prefixo `NEXT_PUBLIC_`.
- Coloque `import 'server-only'` no topo de todo módulo que usa a `service_role` ou outros segredos, para o build falhar se ele for importado no cliente.
- Use `@supabase/ssr` (`createServerClient` / `createBrowserClient`). No servidor, confirme o usuário com `supabase.auth.getUser()` ou `getClaims()`, que validam o token. Não decida acesso só com `getSession()`, que lê o cookie sem revalidar.

## RLS em toda tabela exposta (BD-04, ACL-02, ACL-03)

```sql
alter table public.pedidos enable row level security;

create policy pedidos_select_proprio on public.pedidos
  for select to authenticated
  using ((select auth.uid()) = user_id);

create policy pedidos_insert_proprio on public.pedidos
  for insert to authenticated
  with check ((select auth.uid()) = user_id);

create policy pedidos_update_proprio on public.pedidos
  for update to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);

-- O cliente não pode alterar preço, status nem dono: só colunas liberadas.
revoke update on public.pedidos from authenticated, anon;
grant update (endereco_entrega, observacao) on public.pedidos to authenticated;
```

- Sem política de `delete`, a exclusão fica negada. Crie uma só se o negócio exigir.
- Para organizações, crie uma tabela de vínculo e use uma função `security definer` com `set search_path = ''` que confirme se `auth.uid()` é membro ativo. Revogue `execute` dessa função de `anon`.
- Views: `create view ... with (security_invoker = true)` para respeitar o RLS de quem consulta.
- Funções RPC são rotas públicas. Valide argumentos e autorização dentro delas.
- Teste as políticas com usuários reais: dono, outro usuário, outra organização e anônimo (T08, T09).

## Storage (WEB-05)

Bucket privado e política por pasta do usuário:

```sql
create policy arquivos_proprios on storage.objects
  for all to authenticated
  using (bucket_id = 'documentos' and (storage.foldername(name))[1] = (select auth.uid())::text)
  with check (bucket_id = 'documentos' and (storage.foldername(name))[1] = (select auth.uid())::text);
```

Entregue por URL assinada de curta duração. Defina tipos e tamanho máximo do bucket.

## Rotas, Server Actions e validação (WEB-01, VAL-01, ACL-01)

- Server Actions e Route Handlers são endpoints públicos. Em cada um: valide a entrada com `zod` (`.strict()` para recusar campos extras), obtenha o usuário no servidor e confira a permissão sobre o recurso.
- O middleware ajuda a redirecionar, mas não é a única barreira: repita a checagem na ação e confie no RLS.
- Calcule preço e total no servidor (PAG-02). Nunca receba `preco`, `status`, `user_id` ou `role` do formulário.

## Cabeçalhos (WEB-04, INF-03)

```js
// next.config.js
const cabecalhos = [
  { key: 'Strict-Transport-Security', value: 'max-age=63072000; includeSubDomains' },
  { key: 'X-Content-Type-Options', value: 'nosniff' },
  { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
  { key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=()' },
  { key: 'Content-Security-Policy', value: "default-src 'self'; img-src 'self' data: https:; connect-src 'self' https://*.supabase.co wss://*.supabase.co; frame-ancestors 'none'; base-uri 'self'; object-src 'none'; form-action 'self'" },
];
module.exports = { poweredByHeader: false, async headers() { return [{ source: '/(.*)', headers: cabecalhos }]; } };
```

Ajuste `script-src`. Para CSP estrita, gere `nonce` no middleware conforme a documentação do Next.js.

## Pagamento por webhook (PAG-04)

```ts
// app/api/webhooks/stripe/route.ts
export async function POST(req: Request) {
  const corpo = await req.text(); // corpo bruto, antes de qualquer parse
  const assinatura = req.headers.get('stripe-signature') ?? '';
  let evento;
  try { evento = stripe.webhooks.constructEvent(corpo, assinatura, process.env.STRIPE_WEBHOOK_SECRET!); }
  catch { return new Response('assinatura inválida', { status: 400 }); }
  // grava o evento com id único (PAG-06), confirma com a API (PAG-05) e enfileira a entrega (PAG-07)
  return new Response('ok');
}
```

## Login com Google (SES-05)

Use o provedor Google do Supabase Auth com fluxo PKCE. Cadastre só URLs de retorno exatas no Supabase e no Google Cloud. Se restringir a um domínio Workspace, confira a declaração `hd` no servidor (por exemplo, num gancho de autenticação), não só no parâmetro do botão.

## Limites (AUT-05)

Rate limit com estado compartilhado (Redis/Upstash) em login, cadastro, recuperação, envio de códigos e rotas caras. Ative CAPTCHA do Supabase Auth em cadastro e recuperação quando houver abuso.
