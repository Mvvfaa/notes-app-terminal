# Notes App - DevOps for Cloud Computing (CSC418) Terminal

3-tier notes app: nginx frontend, Flask API backend, PostgreSQL database.

| Folder | What it holds |
|---|---|
| frontend/ | HTML, CSS, JavaScript, nginx |
| backend/ | Flask API and pytest tests |
| database/ | PostgreSQL image and table script |
| k8s/ | Kubernetes manifests |
| tests/ | Selenium end-to-end tests |
| .github/workflows/ | CI/CD pipeline |

Run locally: `docker compose up -d --build`, then open http://localhost:8080
(login: admin / admin123)
