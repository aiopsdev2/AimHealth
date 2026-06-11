# ──────────────────────────────────────────────────
# AimHealth+ Custom Docker Image Build Script
# Builds Frappe + ERPNext + FrappeHealth image
# ──────────────────────────────────────────────────

param(
    [string]$Tag = "aimhealth-plus:latest",
    [string]$FrappeBranch = "version-15",
    [switch]$NoCache
)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " AimHealth+ Docker Image Builder" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check prerequisites
Write-Host "[1/4] Checking prerequisites..." -ForegroundColor Yellow

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Error "Docker is not installed or not in PATH. Please install Docker Desktop."
    exit 1
}

# Step 2: Clone frappe_docker if not present
Write-Host "[2/4] Preparing frappe_docker build context..." -ForegroundColor Yellow

$buildDir = Join-Path $PSScriptRoot "frappe_docker"
if (-not (Test-Path $buildDir)) {
    Write-Host "  Cloning frappe_docker repository (v3.2.0)..." -ForegroundColor Gray
    git clone -b v3.2.0 --depth 1 https://github.com/frappe/frappe_docker.git $buildDir
} else {
    Write-Host "  frappe_docker already present, ensuring v3.2.0..." -ForegroundColor Gray
    Push-Location $buildDir
    git fetch --tags
    git checkout v3.2.0
    Pop-Location
}

# Step 3: Encode apps.json to base64
Write-Host "[3/4] Encoding apps.json..." -ForegroundColor Yellow

$appsJsonPath = Join-Path $PSScriptRoot "apps.json"
if (-not (Test-Path $appsJsonPath)) {
    Write-Error "apps.json not found at $appsJsonPath"
    exit 1
}

$appsJsonContent = Get-Content -Path $appsJsonPath -Raw
$appsJsonBase64 = [Convert]::ToBase64String(
    [System.Text.Encoding]::UTF8.GetBytes($appsJsonContent)
)

Write-Host "  apps.json encoded ($($appsJsonBase64.Length) chars)" -ForegroundColor Gray

# Step 4: Build the custom image
Write-Host "[4/4] Building Docker image: $Tag ..." -ForegroundColor Yellow
Write-Host "  This may take 10-15 minutes on first build." -ForegroundColor Gray
Write-Host ""

$buildArgs = @(
    "build",
    "--build-arg", "FRAPPE_BRANCH=$FrappeBranch",
    "--build-arg", "APPS_JSON_BASE64=$appsJsonBase64",
    "--file", (Join-Path $buildDir "images\custom\Containerfile"),
    "--tag", $Tag
)

if ($NoCache) {
    $buildArgs += "--no-cache"
}

$buildArgs += $buildDir

& docker @buildArgs

if ($LASTEXITCODE -ne 0) {
    Write-Error "Docker build failed with exit code $LASTEXITCODE"
    exit $LASTEXITCODE
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host " Build complete: $Tag" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Copy .env.example to .env and update passwords" -ForegroundColor White
Write-Host "  2. Run: docker compose up -d" -ForegroundColor White
Write-Host "  3. Create site: docker compose exec backend bench new-site AimhealthPlus.local --mariadb-root-password <password> --admin-password <password>" -ForegroundColor White
Write-Host "  4. Install apps: docker compose exec backend bench --site AimhealthPlus.local install-app erpnext" -ForegroundColor White
Write-Host "  5. Install healthcare: docker compose exec backend bench --site AimhealthPlus.local install-app healthcare" -ForegroundColor White
Write-Host "  6. Install aimhealth_plus: docker compose exec backend bench --site AimhealthPlus.local install-app aimhealth_plus" -ForegroundColor White
