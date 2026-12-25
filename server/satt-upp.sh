#!/bin/bash
# Sätter upp Packtowns server och direktnotiser. Körs en gång i Google Cloud Shell. Går bra att köra om.
set -euo pipefail
stopp() { echo; echo "STOPP: $1"; exit 1; }
api() { curl -sS --fail-with-body -H "Authorization: Bearer $(gcloud auth print-access-token)" -H "x-goog-user-project: $P" -H 'Content-Type: application/json' "$@"; }
ZON=us-central1-a; PAKET=com.egmt.packtown; REPO=https://github.com/WissamRipple/Packdrop

P=${1:-$(gcloud projects list --filter='projectId~^packtown' --format='value(projectId)' --limit=1)}
[ -n "$P" ] || stopp "Hittar inget projekt som heter packtown. Skapa det först på console.firebase.google.com."
echo "Projekt: $P"
[ "$(gcloud billing projects describe "$P" --format='value(billingEnabled)')" = True ] ||
  stopp "Projektet saknar betalkonto. Lägg till det på https://console.cloud.google.com/billing/linkedaccount?project=$P och kör igen."

echo "1/5 Slår på tjänsterna"
gcloud services enable firebase.googleapis.com fcm.googleapis.com compute.googleapis.com storage.googleapis.com iam.googleapis.com --project "$P"

echo "2/5 Appen i Firebase"
F=https://firebase.googleapis.com/v1beta1/projects/$P
hitta() { api "$F/androidApps" | python3 -c "import json,sys;print(next((a['appId'] for a in json.load(sys.stdin).get('apps',[]) if a['packageName']=='$PAKET'),''))"; }
APP=$(hitta) || stopp "Projektet är inte ett Firebase-projekt. Skapa det på console.firebase.google.com."
if [ -z "$APP" ]; then
  api -d "{\"packageName\":\"$PAKET\",\"displayName\":\"Packtown\"}" "$F/androidApps" >/dev/null
  for _ in $(seq 20); do sleep 3; APP=$(hitta); [ -n "$APP" ] && break; done
fi
[ -n "$APP" ] || stopp "Appen gick inte att lägga till. Kör igen om en stund."

echo "3/5 Platsen där larmen läggs ut"
HINK=$P-larm
gcloud storage buckets describe "gs://$HINK" --project "$P" >/dev/null 2>&1 ||
  gcloud storage buckets create "gs://$HINK" --project "$P" --location=us-central1 --uniform-bucket-level-access
gcloud storage buckets add-iam-policy-binding "gs://$HINK" --member=allUsers --role=roles/storage.objectViewer >/dev/null

echo "4/5 Serverns egen identitet, som bara får lägga ut larm och skicka notiser"
SA=packtown-vakt@$P.iam.gserviceaccount.com
gcloud iam service-accounts describe "$SA" --project "$P" >/dev/null 2>&1 || { gcloud iam service-accounts create packtown-vakt --project "$P" --display-name=Vakten; sleep 10; }
gcloud storage buckets add-iam-policy-binding "gs://$HINK" --member="serviceAccount:$SA" --role=roles/storage.objectAdmin >/dev/null
gcloud projects add-iam-policy-binding "$P" --member="serviceAccount:$SA" --role=roles/firebasecloudmessaging.admin --condition=None >/dev/null

echo "5/5 Servern"
T=$(mktemp)
cat > "$T" <<X
#!/bin/bash
set -e
export DEBIAN_FRONTEND=noninteractive
command -v git >/dev/null && python3 -c 'import bs4' 2>/dev/null || { apt-get update -q; apt-get install -yq git python3-bs4; }
id vakt >/dev/null 2>&1 || useradd -r -m -d /var/lib/vakt vakt
[ -d /var/lib/vakt/repo ] || sudo -u vakt git clone -q --single-branch --branch main $REPO /var/lib/vakt/repo
cat > /etc/systemd/system/vakt.service <<Y
[Unit]
After=network-online.target
Wants=network-online.target
[Service]
User=vakt
Environment=PROJEKT=$P HINK=$HINK DATA=/var/lib/vakt/data
ExecStartPre=-/usr/bin/git -C /var/lib/vakt/repo pull -q --ff-only
ExecStart=/usr/bin/python3 -u /var/lib/vakt/repo/vakt/server.py
Restart=always
RestartSec=30
# Startar om var sjätte timme och hämtar då nya butiker och rättningar.
RuntimeMaxSec=6h
MemoryMax=700M
NoNewPrivileges=yes
ProtectSystem=strict
ReadWritePaths=/var/lib/vakt
[Install]
WantedBy=multi-user.target
Y
systemctl daemon-reload
systemctl enable vakt
systemctl restart vakt
X
if gcloud compute instances describe vakt --zone=$ZON --project "$P" >/dev/null 2>&1; then
  gcloud compute instances add-metadata vakt --zone=$ZON --project "$P" --metadata-from-file=startup-script="$T"
  gcloud compute instances reset vakt --zone=$ZON --project "$P"
else
  gcloud compute instances create vakt --zone=$ZON --project "$P" --machine-type=e2-micro --image-family=debian-13 --image-project=debian-cloud \
    --boot-disk-size=10GB --boot-disk-type=pd-standard --service-account="$SA" --scopes=cloud-platform --metadata-from-file=startup-script="$T"
fi
rm -f "$T"

echo; echo "KLART! Kopiera raden här under och skicka den till Claude. Inget i den är hemligt."; echo
api "$F/androidApps/$APP/config" | python3 -c "
import base64,json,sys
g=json.loads(base64.b64decode(json.load(sys.stdin)['configFileContents']));k=next(c for c in g['client'] if c['client_info']['android_client_info']['package_name']=='$PAKET')
print(json.dumps({'projekt':g['project_info']['project_id'],'avsandare':g['project_info']['project_number'],'app':k['client_info']['mobilesdk_app_id'],'nyckel':k['api_key'][0]['current_key'],'data':'https://storage.googleapis.com/$HINK/'}))"
