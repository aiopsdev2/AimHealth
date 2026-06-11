#!/bin/bash
echo 'Waiting for aimhealth-plus:latest image...'
while ! docker image inspect aimhealth-plus:latest >/dev/null 2>&1; do
    sleep 5
done

echo 'Image ready. Starting Docker Compose...'
docker compose up -d

echo 'Waiting for database to be ready...'
while ! docker compose exec -T db mysqladmin ping -h localhost -uroot -paimhealth_db_root_2026 --silent; do
    sleep 5
done
sleep 10 # Wait for backend services to fully initialize

echo 'Setting up Frappe site...'
docker compose exec -T backend bench new-site AimhealthPlus.local --mariadb-root-password aimhealth_db_root_2026 --admin-password aimhealth_admin_2026 --force

echo 'Installing ERPNext...'
docker compose exec -T backend bench --site AimhealthPlus.local install-app erpnext

echo 'Installing Healthcare...'
docker compose exec -T backend bench --site AimhealthPlus.local install-app healthcare

echo 'Installing aimhealth_plus...'
docker compose exec -T backend bench --site AimhealthPlus.local install-app aimhealth_plus

echo 'System setup complete!'
