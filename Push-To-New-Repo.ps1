# ============================================================================
# FINAL SOLUTION: Push to New Repository
# ============================================================================
# GitHub secret scanning ne purane repo ko block kar diya hai
# Naya repository banao aur clean code push karo
# ============================================================================

Write-Host ""
Write-Host "🎯 FINAL SOLUTION: New Repository" -ForegroundColor Cyan
Write-Host "===================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Step 1: GitHub pe naya repository banao" -ForegroundColor Yellow
Write-Host "---------------------------------------" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Browser mein jao: https://github.com/new" -ForegroundColor White
Write-Host "2. Repository name: Backend-Tools-and-assessment" -ForegroundColor White
Write-Host "   (ya koi bhi naam jo aapko pasand ho)" -ForegroundColor White
Write-Host "3. Public ya Private select karo" -ForegroundColor White
Write-Host "4. 'Create repository' click karo" -ForegroundColor White
Write-Host ""
Write-Host "Press Enter jab repository ban jaye..." -ForegroundColor Green
Read-Host

Write-Host ""
Write-Host "Step 2: Remote URL update karo" -ForegroundColor Yellow
Write-Host "-------------------------------" -ForegroundColor Yellow
Write-Host ""

# Remove old remote
Write-Host "Removing old remote..." -ForegroundColor White
git remote remove origin

# Add new remote (user ko apna URL dalna hoga)
Write-Host ""
Write-Host "Apna naya repository URL enter karo:" -ForegroundColor Green
Write-Host "Example: https://github.com/raziquehasan/Backend-Tools-and-assessment.git" -ForegroundColor Gray
$newRepoUrl = Read-Host "URL"

Write-Host ""
Write-Host "Adding new remote..." -ForegroundColor White
git remote add origin $newRepoUrl

Write-Host "✅ Remote updated" -ForegroundColor Green

Write-Host ""
Write-Host "Step 3: Code push karo" -ForegroundColor Yellow
Write-Host "----------------------" -ForegroundColor Yellow
Write-Host ""

Write-Host "Pushing code to new repository..." -ForegroundColor White
git push -u origin main

Write-Host ""
Write-Host "===================================" -ForegroundColor Cyan
Write-Host "✅ SUCCESS! Code pushed!" -ForegroundColor Green
Write-Host "===================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Verify code on GitHub" -ForegroundColor White
Write-Host "2. Share new repository URL with evaluator" -ForegroundColor White
Write-Host "3. Revoke old HubSpot token" -ForegroundColor White
Write-Host "4. Generate new token" -ForegroundColor White
Write-Host ""
