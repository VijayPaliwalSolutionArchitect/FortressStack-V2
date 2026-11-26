# 🛠️ SHIVAM ITCS Autonomous Fleet — Terminal Commands Handbook
> **Author:** Solution Architect Vijay Paliwal / SHIVAM ITCS  
> **Target Audience:** Architects, Developers & DevOps Engineers  
> **Scope:** Complete Terminal CLI reference covering Windows PowerShell, Git, Python/FastAPI, Node.js/React, and GitHub automation.

---

## 📑 Table of Contents
1. [PowerShell & Windows Terminal Operating Rules](#1-powershell--windows-terminal-operating-rules)
2. [Python, FastAPI & Virtual Environment Commands](#2-python-fastapi--virtual-environment-commands)
3. [Pytest Automated Testing & Release Evals](#3-pytest-automated-testing--release-evals)
4. [Node.js, Vite & React 18 Frontend Commands](#4-nodejs-vite--react-18-frontend-commands)
5. [Git Lifecycle & GitHub Automation](#5-git-lifecycle--github-automation)
6. [Process Inspection & Port Management](#6-process-inspection--port-management)
7. [Step-by-Step Project Build Sequence (The Proven Golden Path)](#7-step-by-step-project-build-sequence)

---

## 1. PowerShell & Windows Terminal Operating Rules

Windows PowerShell differs from Linux Bash in statement chaining and path handling. Understanding these nuances prevents command errors.

### 1.1 Command Chaining: Semicolon `;` vs Double-Ampersand `&&`
* In standard Windows PowerShell (v5.1/v7 without experimental features), the token `&&` is **not** valid.
* **Always use the semicolon `;`** to separate multiple commands.
```powershell
# ❌ INCORRECT (Fails with ParserError: The token '&&' is not a valid statement separator):
cd backend && python -m pytest tests/ && cd ..

# ✅ CORRECT:
Set-Location backend; python -m pytest tests/ -v; Set-Location ..
```

### 1.2 Path Navigation & Spaced Directory Names
When directory paths contain spaces (such as `KnowVault - V2`), always enclose the entire path in double quotes `""`.
```powershell
# Navigate into a spaced directory:
Set-Location "C:\Vijay-Projects\FortressStack - V2"

# Inspect contents:
Get-ChildItem -Path "C:\Vijay-Projects\FortressStack - V2"
```

---

## 2. Python, FastAPI & Virtual Environment Commands

### 2.1 Dependency Management & Virtual Environments
```powershell
# 1. Create a dedicated Python 3.11/3.14 virtual environment:
python -m venv .venv

# 2. Activate the virtual environment on Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# (If execution policies block script running, execute: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass)

# 3. Upgrade pip package installer:
python -m pip install --upgrade pip

# 4. Install production dependencies from requirements.txt:
pip install -r requirements.txt

# 5. Core dependencies typically used across our fleet:
pip install fastapi uvicorn pydantic pydantic-settings pytest httpx
```

### 2.2 Launching the FastAPI Backend Service
```powershell
# Launch FastAPI application using Uvicorn with auto-reload (Development Mode):
# Syntax: python -m uvicorn <module>:<app_variable> --port <port_number> --reload
python -m uvicorn app.main:app --port 8096 --reload

# Launch in production mode without reload (Fixed workers):
python -m uvicorn app.main:app --host 0.0.0.0 --port 8096 --workers 4
```

---

## 3. Pytest Automated Testing & Release Evals

Every project in our fleet requires a rigorous automated pytest suite and release evals gate.

### 3.1 Running Pytest
```powershell
# 1. Run the entire test suite with verbose output:
cd backend
python -m pytest tests/ -v

# 2. Run a specific test module:
python -m pytest tests/test_airgap_offline.py -v

# 3. Run an individual test function:
python -m pytest tests/test_airgap_offline.py -k "test_airgap_zero_egress_execution" -v

# 4. Print live stdout output during test execution (disables output capture):
python -m pytest tests/ -v -s

# 5. Stop on the very first failing test (-x / --exitfirst):
python -m pytest tests/ -x
```

### 3.2 Running the Automated Hard Evals Gate
```powershell
# Execute the release evaluation gate assertions (must be run from project root):
cd "C:\Vijay-Projects\FortressStack - V2"
python -m evals.run_evals
```

---

## 4. Node.js, Vite & React 18 Frontend Commands

### 4.1 Dependency Installation & Offline Sync
In secure or air-gapped sandbox environments, downloading packages from `registry.npmjs.org` can be blocked. Use high-speed multi-threaded Robocopy to sync dependencies from an existing peer project:
```powershell
# Fast multi-threaded sync of node_modules from a peer project:
robocopy "C:\Vijay-Projects\WapiDesk - V2\frontend\node_modules" "C:\Vijay-Projects\FortressStack - V2\frontend\node_modules" /E /MT:8 /NFL /NDL /NJH /NJS /NC /NS

# Standard npm installation when internet access is enabled:
Set-Location frontend
npm install
```

### 4.2 Building & Running the Frontend
```powershell
# 1. Start the Vite local development hot-reload server:
npm run dev

# 2. Compile and bundle the production single-page application into dist/:
npm run build

# 3. Preview the compiled production build locally:
npm run preview
```

---

## 5. Git Lifecycle & GitHub Automation

### 5.1 Local Repository Initialization & Commit
```powershell
# 1. Initialize local Git repository:
git init

# 2. Set repository-level author credentials:
git config user.name "Vijay Paliwal"
git config user.email "vijay.paliwal@shivamitcs.com"

# 3. Stage all source files (respecting .gitignore):
git add .

# 4. Check staged vs untracked file status:
git status --short

# 5. Create a semantic commit:
git commit -m "feat(fortressstack-v2): sovereign air-gapped private AI gateway with zero-egress guards"

# 6. Ensure default branch is named 'main':
git branch -M main
```

### 5.2 Remote Push with Personal Access Token (PAT)
```powershell
# 1. Configure the authenticated remote origin:
git remote add origin https://github_pat_YOUR_TOKEN_HERE_SAMPLE_ONLY@github.com/VijayPaliwalSolutionArchitect/FortressStack-V2.git

# 2. Push to GitHub with upstream tracking:
git push -u origin main
```

### 5.3 Automated GitHub REST API Script (Creating Remote Repositories)
When the `gh` CLI binary is not present in PATH, execute this Python snippet to create the repository via the GitHub REST API:
```powershell
python -c "
import urllib.request, json
token = 'github_pat_YOUR_TOKEN_HERE_SAMPLE_ONLY'
headers = {'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json', 'User-Agent': 'ShivamITCS-Agent'}
data = json.dumps({'name': 'FortressStack-V2', 'description': 'Sovereign Private AI Gateway', 'private': False}).encode('utf-8')
req = urllib.request.Request('https://api.github.com/user/repos', data=data, headers=headers)
with urllib.request.urlopen(req) as resp:
    print('Repository created successfully:', resp.status)
"
```

### 5.4 Monitoring GitHub Actions CI Pipeline Status
```powershell
python -c "
import urllib.request, json, time
token = 'github_pat_YOUR_TOKEN_HERE_SAMPLE_ONLY'
headers = {'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json', 'User-Agent': 'ShivamITCS-Agent'}
req = urllib.request.Request('https://api.github.com/repos/VijayPaliwalSolutionArchitect/FortressStack-V2/actions/runs', headers=headers)
with urllib.request.urlopen(req) as resp:
    runs = json.loads(resp.read().decode('utf-8')).get('workflow_runs', [])
    if runs:
        print('Run ID:', runs[0]['id'], '| Status:', runs[0]['status'], '| Conclusion:', runs[0]['conclusion'])
"
```

---

## 6. Process Inspection & Port Management

### 6.1 Finding What Process is Listening on a Port
```powershell
# In PowerShell:
Get-NetTCPConnection -LocalPort 8096 -ErrorAction SilentlyContinue | Select-Object LocalAddress, LocalPort, State, OwningProcess

# In Windows Command Prompt / PowerShell:
netstat -ano | findstr :8096
```

### 6.2 Forcefully Terminating a Process by PID
```powershell
# Terminate process by PID (e.g., PID 14220):
taskkill /F /PID 14220

# Terminate process by executable name:
Stop-Process -Name python -Force
```

---

## 7. Step-by-Step Project Build Sequence

Follow this exact 8-step sequence whenever bootstrapping a new fleet system:

```
[Step 1]  Directory Scaffolding
          ├── backend/app/{config, database, security, llm, routes}
          ├── backend/tests/
          ├── evals/
          ├── frontend/src/{pages, components, styles}
          └── docs/

[Step 2]  Backend Core Implementation & Inline Comments
          ├── Define Pydantic settings with exact port allocation
          ├── Build Relational Schema & Repositories (SQLite WAL)
          └── Implement modular API routes with rich docstrings

[Step 3]  Pytest Test Suite Construction (Target ≥ 40 Tests)
          ├── Test all business logic, security barriers, and edge cases
          └── Verify 100% pass locally: python -m pytest tests/ -v

[Step 4]  Hard Evals Gate Script (4 Release Assertions)
          └── Verify release gates: python -m evals.run_evals

[Step 5]  React 18 Glassmorphic Frontend Workstation
          ├── package.json + vite.config.js (configure reverse proxy)
          ├── Rich interactive pages tailored to the problem space
          └── Production build verification: npm run build

[Step 6]  Comprehensive Documentation Suite (docs/)
          ├── ARCHITECTURE.md, API.md, EDGE-CASES.md, FLOWCHARTS.md, TESTING.md

[Step 7]  GitHub Repository Creation & Push
          ├── GitHub REST API repo provisioning
          ├── Git init, commit, remote add, and git push main

[Step 8]  CI Verification & Master Roadmap Sync
          └── Poll GitHub Actions CI until 🟢 Completed Successfully
```
