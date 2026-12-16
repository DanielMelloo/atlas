# Receita: Python com Django ou Flask

Aplique junto com as regras do atlas. Confira a documentação da versão instalada antes de copiar trechos.

## Django: configuração de produção (INF-01, INF-03, SES-01, WEB-04)

```python
import os
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]          # falha se ausente
DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"    # desligado por padrão
ALLOWED_HOSTS = os.environ["DJANGO_ALLOWED_HOSTS"].split(",")
CSRF_TRUSTED_ORIGINS = ["https://app.exemplo.com.br"]

SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")  # só atrás de proxy que sempre define o cabeçalho
SECURE_HSTS_SECONDS = 63072000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SAMESITE = "Lax"
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",  # requer argon2-cffi
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",  # migra hashes antigos no login
]
```

- Rode `python manage.py check --deploy` no CI e trate cada aviso.
- CSP: Django 6.0+ tem suporte nativo. Em versões anteriores, use `django-csp`.
- Troque o caminho `/admin/`, exija MFA no admin (por exemplo `django-otp`) e restrinja por rede quando possível (AUT-07, ACL-04).

## Django: dados e permissões (ACL-02, BD-02, WEB-02)

- Filtre sempre pelo dono: `Pedido.objects.filter(user=request.user, pk=pk)` ou `get_object_or_404` com o mesmo filtro.
- No DRF, defina `DEFAULT_PERMISSION_CLASSES = ["rest_framework.permissions.IsAuthenticated"]`, filtre o `get_queryset()` pelo usuário, use `fields` explícitos nos serializers (nunca `__all__`) e `read_only_fields` para preço, status e dono. Configure `DEFAULT_THROTTLE_CLASSES` com cache Redis.
- SQL manual: `cursor.execute("select ... where id = %s", [pid])`. Nunca formate a string. Evite `.extra()` e `RawSQL` com texto do usuário.
- Templates escapam por padrão. Evite `|safe` e `mark_safe` em conteúdo de usuário. Use `bleach` ou `nh3` para HTML permitido.

## Flask (INF-01, SES-01, WEB-03, WEB-04)

```python
app.config.update(
    SECRET_KEY=os.environ["FLASK_SECRET_KEY"],
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=10 * 1024 * 1024,
)
CSRFProtect(app)                      # Flask-WTF
Talisman(app, content_security_policy={"default-src": "'self'"})  # flask-talisman mantido
limiter = Limiter(get_remote_address, app=app, storage_uri=os.environ["REDIS_URL"])
```

- Nunca `app.run(debug=True)` em produção. Use `gunicorn` ou equivalente.
- Atrás de proxy, `ProxyFix(app.wsgi_app, x_for=1, x_proto=1)` com a contagem real de proxies.
- SQLAlchemy: `text("... where id = :id")` com parâmetros. Nunca f-string.
- Redirecionamentos: aceite só caminhos que começam com `/` e não com `//` (WEB-03).

## Senhas, tokens e Google (AUT-04, CRI-01, SES-05)

```python
from argon2 import PasswordHasher
ph = PasswordHasher()            # parâmetros padrão da biblioteca atendem AUT-04
hash_ = ph.hash(senha)

import secrets
token = secrets.token_urlsafe(32)
secrets.compare_digest(a, b)     # comparação em tempo constante

from google.oauth2 import id_token
from google.auth.transport import requests as greq
info = id_token.verify_oauth2_token(credential, greq.Request(), GOOGLE_CLIENT_ID)
assert info["email_verified"]
# identifique pela info["sub"]; confira info.get("hd") se restringir a uma empresa
```

## Arquivos e formatos (WEB-05, VAL-03)

- Nunca `pickle.load` ou `yaml.load` sem `SafeLoader` com dados externos. Use `yaml.safe_load` e JSON.
- XML externo: `defusedxml`.
- Processos: `subprocess.run([...], shell=False)`.
- Compactados: confira cada membro com `os.path.realpath` dentro do destino antes de extrair.

## Dependências (INF-04)

Fixe versões com lock (`uv`, `poetry` ou `pip-tools`), rode `pip-audit` no CI e atualize Python e framework antes do fim do suporte.
