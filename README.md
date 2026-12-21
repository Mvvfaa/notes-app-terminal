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

1. Start Docker Desktop and wait until it says it is running. Then open the VS Code terminal with Ctrl+` and run:

powershell
docker --version
docker compose version

2. Build and start all three services from the notes-app-terminal folder:

powershell
docker compose up -d --build
docker compose ps

The first build takes a few minutes. When it finishes, docker compose ps should list db, backend and frontend as running.

3. Check it in the browser

Check	URL or action	Expected
Frontend	http://localhost:8080	Login page
Backend and database	http://localhost:8080/api/health	{"database":"up",...}
Login	admin / admin123	Dashboard opens
Notes	Add a note, then delete it	It appears and disappears

4. Run Selenium (it needs Chrome installed):

powershell
py -m pip install selenium
$env:HEADED="1"
py tests\selenium_test.py http://localhost:8080

You should see 7 lines starting with PASS. The HEADED line lets you watch the browser. Skip it for a silent run.

5. Test that data persists

powershell
docker compose down
docker compose up -d

Log in again and your note should still be there. Never add -v to down, because that deletes the data.