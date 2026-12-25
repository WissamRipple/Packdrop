#!/bin/bash
# Slår på direktnotiser utan server och utan kort. Körs en gång i Google Cloud Shell. Går bra att köra om.
# GitHub får låna identiteten "vakt", som bara kan skicka notiser. Ingen nyckel skapas eller sparas.
set -euo pipefail
stopp() { echo; echo "STOPP: $1"; exit 1; }
P=${1:?Ange projektets id}; PAKET=com.egmt.packtown; REPO_ID=1510621719  # WissamRipple/Packdrop, numret kan inte tas över av någon annan
api() { curl -sS --fail-with-body -H "Authorization: Bearer $(gcloud auth print-access-token)" -H "x-goog-user-project: $P" -H 'Content-Type: application/json' "$@"; }
NR=$(gcloud projects describe "$P" --format='value(projectNumber)')

echo "1/4 Slår på tjänsterna"
gcloud services enable firebase.googleapis.com fcm.googleapis.com iam.googleapis.com iamcredentials.googleapis.com sts.googleapis.com --project "$P"

echo "2/4 Appen i Firebase"
F=https://firebase.googleapis.com/v1beta1/projects/$P
hitta() { api "$F/androidApps" | python3 -c "import json,sys;print(next((a['appId'] for a in json.load(sys.stdin).get('apps',[]) if a['packageName']=='$PAKET'),''))"; }
APP=$(hitta)
if [ -z "$APP" ]; then
  api -d "{\"packageName\":\"$PAKET\",\"displayName\":\"Packtown\"}" "$F/androidApps" >/dev/null
  for _ in $(seq 20); do sleep 3; APP=$(hitta); [ -n "$APP" ] && break; done
fi
[ -n "$APP" ] || stopp "Appen gick inte att lägga till. Kör igen om en stund."

echo "3/4 Identiteten som bara får skicka notiser"
SA=packtown-vakt@$P.iam.gserviceaccount.com
gcloud iam service-accounts describe "$SA" --project "$P" >/dev/null 2>&1 || { gcloud iam service-accounts create packtown-vakt --project "$P" --display-name=Vakten; sleep 10; }
gcloud projects add-iam-policy-binding "$P" --member="serviceAccount:$SA" --role=roles/firebasecloudmessaging.admin --condition=None >/dev/null

echo "4/4 GitHub får låna den, men bara från huvudgrenen i Packtowns repo"
gcloud iam workload-identity-pools describe github --location=global --project "$P" >/dev/null 2>&1 ||
  gcloud iam workload-identity-pools create github --location=global --project "$P" --display-name=GitHub
gcloud iam workload-identity-pools providers describe github --workload-identity-pool=github --location=global --project "$P" >/dev/null 2>&1 ||
  gcloud iam workload-identity-pools providers create-oidc github --workload-identity-pool=github --location=global --project "$P" \
    --issuer-uri=https://token.actions.githubusercontent.com \
    --attribute-mapping="google.subject=assertion.sub,attribute.repo=assertion.repository_id" \
    --attribute-condition="assertion.repository_id == '$REPO_ID' && assertion.ref == 'refs/heads/main'"
gcloud iam service-accounts add-iam-policy-binding "$SA" --project "$P" --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/projects/$NR/locations/global/workloadIdentityPools/github/attribute.repo/$REPO_ID" >/dev/null

echo; echo "KLART"
api "$F/androidApps/$APP/config" | python3 -c "
import base64,json,sys
g=json.loads(base64.b64decode(json.load(sys.stdin)['configFileContents']));k=next(c for c in g['client'] if c['client_info']['android_client_info']['package_name']=='$PAKET')
print(json.dumps({'projekt':g['project_info']['project_id'],'avsandare':g['project_info']['project_number'],'app':k['client_info']['mobilesdk_app_id'],'nyckel':k['api_key'][0]['current_key']},indent=1))"
