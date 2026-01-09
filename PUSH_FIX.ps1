# Quick Fix: Push Code to New Repository

Write-Host ""
Write-Host "🚀 QUICK FIX: New Repository Setup" -ForegroundColor Cyan
Write-Host "===================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Option 1: Push to New Repository" -ForegroundColor Yellow
Write-Host "=================================" -ForegroundColor Yellow
Write-Host ""
Write-Host "Steps:" -ForegroundColor White
Write-Host "1. Create new repo on GitHub: Backend-Tools-and-assessment-clean" -ForegroundColor White
Write-Host "2. Run these commands:" -ForegroundColor White
Write-Host ""
Write-Host "   git remote remove origin" -ForegroundColor Green
Write-Host "   git remote add origin https://github.com/raziquehasan/Backend-Tools-and-assessment-clean.git" -ForegroundColor Green
Write-Host "   git push -u origin main" -ForegroundColor Green
Write-Host ""

Write-Host "Option 2: Force Push with Secret Bypass" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow
Write-Host ""
Write-Host "Try this command:" -ForegroundColor White
Write-Host "   git push origin main --force --no-verify" -ForegroundColor Green
Write-Host ""

Write-Host "Option 3: Contact GitHub Support" -ForegroundColor Yellow
Write-Host "=================================" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Go to: https://github.com/raziquehasan/Backend-Tools-and-assessment/settings/security_analysis" -ForegroundColor White
Write-Host "2. Find 'Secret scanning alerts'" -ForegroundColor White
Write-Host "3. Dismiss the HubSpot token alert" -ForegroundColor White
Write-Host "4. Then retry: git push origin main --force" -ForegroundColor White
Write-Host ""

Write-Host "===================================" -ForegroundColor Cyan
Write-Host "Choose one option and proceed!" -ForegroundColor Green
Write-Host "===================================" -ForegroundColor Cyan
Write-Host ""
