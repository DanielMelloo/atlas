# Receita: Firebase e apps Expo / React Native

Aplique junto com as regras do atlas, especialmente MOB-01, MOB-02 e BD-04. Confira a documentação da versão instalada antes de copiar trechos.

## Regras do Firestore (BD-04, ACL-02, ACL-03)

A configuração do Firebase no app (apiKey, projectId) é pública. Quem protege os dados são as regras.

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    function logado() { return request.auth != null; }
    function dono(uid) { return logado() && request.auth.uid == uid; }

    match /usuarios/{uid} {
      allow read: if dono(uid);
      allow create: if dono(uid)
        && request.resource.data.keys().hasOnly(['nome', 'criadoEm'])
        && request.resource.data.nome is string && request.resource.data.nome.size() <= 80;
      allow update: if dono(uid)
        && request.resource.data.diff(resource.data).affectedKeys().hasOnly(['nome']);
      allow delete: if false;
    }

    // Tudo que não foi liberado acima fica negado.
    match /{document=**} { allow read, write: if false; }
  }
}
```

- Nunca publique com `allow read, write: if true` nem com a regra de "modo de teste" por data.
- Campos como `role`, `plano`, `saldo` e `status` são gravados só por Cloud Functions com o Admin SDK, nunca pelo app.
- Teste as regras no emulador com `@firebase/rules-unit-testing`: dono, outro usuário e anônimo (T08).

## Regras do Storage (WEB-05)

```
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    match /usuarios/{uid}/{arquivo} {
      allow read: if request.auth != null && request.auth.uid == uid;
      allow write: if request.auth != null && request.auth.uid == uid
        && request.resource.size < 5 * 1024 * 1024
        && request.resource.contentType.matches('image/(png|jpeg|webp)');
    }
  }
}
```

O `contentType` é declarado pelo cliente. Se o arquivo for exibido a outros usuários, valide o conteúdo real numa Function antes de liberar.

## Cloud Functions (ACL-01, PAG-05)

- O Admin SDK ignora as regras. Em cada função, confira `request.auth` (callable) ou valide o token com `admin.auth().verifyIdToken()` (HTTP) e verifique a permissão sobre o recurso.
- Valide a entrada com esquema. Calcule preços e confirme pagamentos no servidor.
- Segredos com `defineSecret` / Secret Manager, nunca no código do app.
- Ative o App Check para reduzir abuso de clientes não oficiais. Ele não substitui autenticação nem regras.

## App Expo / React Native (MOB-01, MOB-02, INF-02)

- Variáveis `EXPO_PUBLIC_*` e qualquer valor no bundle são públicos e extraíveis. Chaves privadas ficam no backend.
- Tokens em `expo-secure-store` (Keychain/Keystore), nunca em `AsyncStorage`. Apague tudo ao sair ou trocar de conta.
- Deep links: aceite só rotas e parâmetros esperados. Confirme a sessão e peça confirmação antes de qualquer ação sensível aberta por link.
- Não registre tokens, dados pessoais ou respostas da API em `console.log` em builds de produção.
- Atualizações OTA (EAS Update): ative a assinatura de código e restrinja quem publica (MOB-02, DEV-02).
- Biometria local só destrava o app. Operações críticas continuam exigindo confirmação do servidor.

## Login com Google no app (SES-05)

Use `@react-native-google-signin/google-signin` ou `expo-auth-session` com PKCE. O app envia o ID token ao seu backend ou ao Firebase Auth, que valida assinatura, `aud` (IDs de cliente do seu projeto), `iss`, prazo, `email_verified` e usa o `sub`. Cadastre IDs de cliente separados por plataforma e ambiente.
