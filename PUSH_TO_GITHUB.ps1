# ==========================================
# GitHub Push Script
# ==========================================
# 
# INSTRUCTIONS:
# 1. Create a new repository on GitHub: https://github.com/new
#    - Name: enhanced-stock-exchange
#    - Description: High-performance stock exchange matching engine - 19K+ orders/sec
#    - DO NOT initialize with README
# 
# 2. Replace YOUR_USERNAME below with your GitHub username
# 
# 3. Run this script:
#    .\PUSH_TO_GITHUB.ps1
# ==========================================

$GITHUB_USERNAME = "YOUR_USERNAME"  # <-- CHANGE THIS!

# Color output functions
function Write-Success { Write-Host $args -ForegroundColor Green }
function Write-Info { Write-Host $args -ForegroundColor Cyan }
function Write-Warning { Write-Host $args -ForegroundColor Yellow }
function Write-Error { Write-Host $args -ForegroundColor Red }

Write-Info "`n=========================================="
Write-Info "Enhanced Stock Exchange - GitHub Push"
Write-Info "==========================================`n"

# Check if username was changed
if ($GITHUB_USERNAME -eq "YOUR_USERNAME") {
    Write-Error "ERROR: Please edit this script and change YOUR_USERNAME to your GitHub username!`n"
    Write-Info "Open PUSH_TO_GITHUB.ps1 and change line 15:`n"
    Write-Warning '    $GITHUB_USERNAME = "your-actual-username"`n'
    exit 1
}

# Verify we're in the right directory
if (-not (Test-Path "README.md")) {
    Write-Error "ERROR: Please run this script from the project root directory!`n"
    exit 1
}

# Check git status
Write-Info "📊 Checking git status..."
git status

# Add remote
Write-Info "`n🔗 Adding GitHub remote..."
$REPO_URL = "https://github.com/$GITHUB_USERNAME/enhanced-stock-exchange.git"
git remote add origin $REPO_URL 2>$null

if ($LASTEXITCODE -ne 0) {
    Write-Warning "Remote 'origin' already exists. Updating URL..."
    git remote set-url origin $REPO_URL
}

# Verify remote
Write-Info "`n✅ Verifying remote..."
git remote -v

# Show commit history
Write-Info "`n📝 Commit history to be pushed:"
git log --oneline

# Count files
$fileCount = (git ls-files | Measure-Object).Count
Write-Info "`n📦 Total files: $fileCount"

# Ask for confirmation
Write-Warning "`n⚠️  Ready to push to: $REPO_URL"
$response = Read-Host "Continue? (y/n)"

if ($response -ne "y" -and $response -ne "Y") {
    Write-Info "`n❌ Push cancelled."
    exit 0
}

# Push to GitHub
Write-Info "`n🚀 Pushing to GitHub..."
git push -u origin master

if ($LASTEXITCODE -eq 0) {
    Write-Success "`n✅ Successfully pushed to GitHub!"
    Write-Success "`n🎉 Your repository is now live at:"
    Write-Success "   https://github.com/$GITHUB_USERNAME/enhanced-stock-exchange`n"
    
    Write-Info "Next steps:"
    Write-Info "1. Visit your repository and verify files"
    Write-Info "2. Add repository topics (stock-exchange, trading-system, fastapi)"
    Write-Info "3. Star your repository ⭐"
    Write-Info "4. Share with the community!`n"
    
    Write-Info "📚 For more information, see GITHUB_DEPLOY.md`n"
} else {
    Write-Error "`n❌ Push failed!"
    Write-Info "`nTroubleshooting:"
    Write-Info "1. Make sure the repository exists on GitHub"
    Write-Info "2. Check your GitHub authentication (gh auth login)"
    Write-Info "3. Verify repository name matches: enhanced-stock-exchange"
    Write-Info "4. See GITHUB_DEPLOY.md for detailed troubleshooting`n"
}
