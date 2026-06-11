#!/bin/bash
echo 'Installing ERPNext...'
docker compose exec -T backend bench --site AimhealthPlus.local install-app erpnext

echo 'Installing Healthcare...'
docker compose exec -T backend bench --site AimhealthPlus.local install-app healthcare

echo 'Installing aimhealth_plus...'
docker compose exec -T backend bench --site AimhealthPlus.local install-app aimhealth_plus

echo 'System fully initialized.'
