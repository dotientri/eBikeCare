# Self-hosted infrastructure

This setup uses Terraform and K3s without Ansible. Terraform runs a local K3s bootstrap only when explicitly enabled.

```bash
cd infra/terraform
terraform init
terraform plan -var='bootstrap_k3s=false'
terraform apply -var='bootstrap_k3s=true'
sudo k3s kubectl get nodes
```

`terraform apply -var='bootstrap_k3s=true'` requires root privileges through the K3s installer and internet access. Review the installer before running it on a production machine.

Build and deploy the backend after creating the local image:

```bash
docker build -t ev-maintenance-backend:local ./backend
sudo k3s ctr images import <(docker save ev-maintenance-backend:local)
sudo k3s kubectl apply -f infra/k8s/
# API: http://localhost:30080
```

Upload a repair image with multipart form data:

```bash
curl -X POST http://localhost:30080/api/v1/repair-evidences/upload \
  -F "appointment_id=APPOINTMENT_UUID" \
  -F "part_name=battery" \
  -F "image=@./repair-photo.jpg"
```

The API stores images under `/app/uploads/repair-evidence` and returns a `photo_url` such as `/media/repair-evidence/<id>.jpg`. Deleting the evidence also deletes the corresponding local image.

Create the Kubernetes secret from your local environment before applying workloads:

```bash
sudo k3s kubectl create namespace ev-maintenance --dry-run=client -o yaml | sudo k3s kubectl apply -f -
POSTGRES_PASSWORD="$(openssl rand -hex 24)"
sudo k3s kubectl -n ev-maintenance create secret generic app-secrets \
  --from-literal=DATABASE_URL="postgresql+asyncpg://admin:${POSTGRES_PASSWORD}@postgres:5432/ev_maintenance_db" \
  --from-literal=JWT_SECRET="$(openssl rand -hex 32)" \
  --from-literal=OTP_SECRET="$(openssl rand -hex 32)" \
  --from-literal=SMTP_HOST='smtp.gmail.com' \
  --from-literal=SMTP_PORT='587' \
  --from-literal=SMTP_USERNAME='your-email@example.com' \
  --from-literal=SMTP_PASSWORD='your-app-password' \
  --from-literal=SMTP_FROM_EMAIL='your-email@example.com' \
  --dry-run=client -o yaml | sudo k3s kubectl apply -f -

sudo k3s kubectl -n ev-maintenance create secret generic postgres-secret \
  --from-literal=POSTGRES_USER='admin' \
  --from-literal=POSTGRES_PASSWORD="${POSTGRES_PASSWORD}" \
  --from-literal=POSTGRES_DB='ev_maintenance_db' \
  --dry-run=client -o yaml | sudo k3s kubectl apply -f -
```