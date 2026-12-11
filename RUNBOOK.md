# Runbook: Fix a proxy that starts but does not route

**Goal:** recover the original request path and metadata without editing the service, verification script, or cache policies.

## 1. Start a disposable stack

Open this repo in your editor. In its terminal, run these commands from the directory containing `compose.yaml`:

```sh
export COMPOSE_PROJECT_NAME="proxy-lab-$(date +%s)"
docker compose config -q
docker compose up -d
docker compose ps
BASE="http://$(docker compose port proxy 8080)"
```

The last command assigns the address of the loopback-only proxy. The app itself has no published port. Keep the same terminal or retain the project name for cleanup. If a first request fails to connect, wait for the containers to finish starting and retry.

## 2. Capture the broken behavior

```sh
curl -i -H 'Host: lab.example' "$BASE/api/parcel?view=compact"
curl -i "$BASE/assets/notice.txt"
python3 scripts/verify.py
```

The starter should show a 404 on the API route and exit 1 from verification. The static notice should return 200. Notice the path in the API response body, which is the path the application actually received.

- Before API status, upstream path and header values: **TODO**
- Before static status and cache policy: **TODO**
- Before acceptance result: **TODO**

## 3. Diagnose and make a narrow fix

1. Compare the API route in `app/server.py` with the response and the `location` and `proxy_pass` pairing in `nginx/default.conf`.
2. Check whether the upstream URL includes a path. [NGINX proxy documentation](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass) explains how this affects the incoming path prefix.
3. Preserve the path, and have this edge proxy set the original host and scheme for the application. The application reads `X-Forwarded-Host` and `X-Forwarded-Proto`. Derive them from NGINX request metadata, not from incoming forwarded headers.
4. Validate and reload the edited proxy config. The app and static asset should not need edits.

```sh
docker compose exec -T proxy nginx -t
docker compose exec -T proxy nginx -s reload
```

- Root cause and configuration changes: **TODO**

## 4. Verify everything still works

```sh
curl -i -H 'Host: lab.example' "$BASE/api/parcel?view=compact"
curl -i "$BASE/assets/notice.txt"
python3 scripts/verify.py
```

Success is 9/9 checks, including a 200 on both API endpoints. The API should retain `no-store` and the static notice should retain `public, max-age=300`. These are HTTP response policies, not proof of a server-side cache hit.

- After API status, upstream path, query and metadata: **TODO**
- After cache policies and verification result: **TODO**

## 5. Undo or clean up safely

If syntax validation fails, don't reload. Restore your previous copy of `nginx/default.conf` before validating again. When finished, remove only the stack created in this run:

```sh
docker compose down
```
