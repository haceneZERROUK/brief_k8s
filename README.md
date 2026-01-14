# TEACHING_K8S_dummy_db

***

# ☸️ Brief Kubernetes: Architecture Microservices sur AKS/K8s Local

Ce projet déploie une application microservices composée d'une **API Python (FastAPI)** et d'une base de données **MySQL** sur un cluster Kubernetes. L'architecture respecte les bonnes pratiques DevOps : persistance des données, gestion des secrets, health checks et Ingress Controller.

***

## 🏗 Architecture

Le projet est structuré comme suit :

*   **API (FastAPI)** : Expose des endpoints REST pour gérer une liste de clients. Connectée à MySQL via SQLAlchemy.
*   **Base de Données (MySQL 8.4)** : Stockage persistant avec script d'initialisation automatique.
*   **Kubernetes** :
    *   **Ingress** : Point d'entrée unique (route `api.local`).
    *   **Services** : Communication interne via ClusterIP (`mysql-service`, `api-service`).
    *   **Secrets/ConfigMaps** : Séparation des configurations sensibles et non-sensibles.
    *   **PVC (PersistentVolumeClaim)** : Persistance des données MySQL.

### 📂 Structure du projet

```bash
BRIEF_K8S/
├── api/                  # Code source de l'API Python
│   ├── app/              # Code FastAPI
│   ├── Dockerfile        # Image Docker API
│   └── requirements.txt
├── bdd/                  # Configuration Base de données
│   ├── init/             # Script SQL d'initialisation (init.sql)
│   └── Dockerfile        # Image Docker MySQL customisée
├── k8s-manifests/        # Manifests Kubernetes
│   ├── 00-namespace.yaml
│   ├── 01-mysql-secret.yaml
│   ├── 02-api-configmap.yaml
│   ├── 03-mysql-pvc.yaml
│   ├── 04-mysql-deployment.yaml
│   ├── 05-mysql-service.yaml
│   ├── 06-api-deployment.yaml
│   ├── 07-api-service.yaml
│   └── 08-ingress.yaml
└── README.md
```

***

## 🚀 Prérequis

*   **Docker Desktop** (avec Kubernetes activé) ou Minikube.
*   **Kubectl** configuré pour votre cluster.
*   **Ingress NGINX Controller** installé sur le cluster.

### Installation de l'Ingress Controller (si nécessaire)
```bash
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.14.1/deploy/static/provider/cloud/deploy.yaml
```

***

## 🛠️ Installation et Déploiement

### 1. Construction des Images Docker

Puisque nous sommes en local avec Docker Desktop, nous construisons les images directement sans les pousser vers un registry distant.

```bash
# Se placer à la racine du projet
cd BRIEF_K8S

# Construire l'image MySQL (incluant le script init.sql)
docker build -t mysql-brief:latest ./bdd

# Construire l'image API
docker build -t api-brief:latest ./api
```

### 2. Déploiement sur Kubernetes

Appliquez les manifests dans l'ordre ou tous ensemble :

```bash
# Création du namespace et des ressources
kubectl apply -f k8s-manifests/
```

### 3. Vérification du Déploiement

Attendez que tous les pods soient en statut `Running` :

```bash
kubectl get pods -n briefk8s -w
```

Vérifiez que les services et l'Ingress sont actifs :

```bash
kubectl get all -n briefk8s
```

***

## 🌐 Configuration DNS Locale

Pour accéder à l'API via `http://api.local`, ajoutez l'entrée suivante à votre fichier hosts :

**Linux / macOS** (`/etc/hosts`) :
```bash
sudo echo "127.0.0.1 api.local" >> /etc/hosts
```

**Windows** (`C:\Windows\System32\drivers\etc\hosts`) :
Ajoutez la ligne : `127.0.0.1 api.local`

***

## 🧪 Tests et Utilisation

### Vérifier l'état de santé (Health Check)
```bash
curl http://api.local/health
# Réponse attendue : {"status": "ok"}
```

### Lister les clients (Données initialisées)
```bash
curl http://api.local/clients
```
*Si le DNS n'est pas configuré, utilisez :*
```bash
curl http://localhost/clients -H "Host: api.local"
```

### Accès Swagger UI (Documentation API)
Ouvrez votre navigateur sur : **[http://api.local/docs](http://api.local/docs)**

***

## ⚙️ Commandes Utiles de Debug

**Voir les logs de l'API :**
```bash
kubectl logs -n briefk8s -l app=api -f
```

**Vérifier la base de données :**
```bash
kubectl exec -it -n briefk8s deployment/mysql -- mysql -uroot -pmysql briefk8s -e "SELECT * FROM clients;"
```

**Redémarrer l'API (après un rebuild) :**
```bash
kubectl rollout restart deployment/api -n briefk8s
```

**Réinitialiser la BDD (Attention : perte de données) :**
```bash
kubectl delete deployment mysql -n briefk8s
kubectl delete pvc mysql-pvc -n briefk8s
# Puis réappliquer les manifests MySQL
kubectl apply -f k8s-manifests/03-mysql-pvc.yaml
kubectl apply -f k8s-manifests/04-mysql-deployment.yaml
```

***

## 📝 Configuration des Variables d'Environnement

L'API est configurée via le **ConfigMap** (`02-api-configmap.yaml`) et le **Secret** (`01-mysql-secret.yaml`).

| Variable | Source | Description |
| :--- | :--- | :--- |
| `DB_HOST` | ConfigMap | Nom du service MySQL (`mysql-service`) |
| `DB_PORT` | ConfigMap | Port MySQL (`3306`) |
| `DB_NAME` | ConfigMap | Nom de la base (`briefk8s`) |
| `DB_USER` | ConfigMap | Utilisateur (`root` par défaut ici) |
| `DB_PASSWORD` | Secret | Mot de passe root |
