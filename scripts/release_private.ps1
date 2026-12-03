param([string]$Repository = 'bmcraghuram/yelplens-research')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'GitHub CLI is required in this owner-run shell. Install gh and authenticate; never paste a token into chat.' }
gh auth status
if ($LASTEXITCODE -ne 0) { throw 'Authenticate the owner using gh auth login.' }
$repoText = gh repo view $Repository --json nameWithOwner,isPrivate,url
if ($LASTEXITCODE -ne 0) { throw 'Create the dedicated empty private repository, then rerun. Existing repositories will not be overwritten.' }
$repo = $repoText | ConvertFrom-Json
if (-not $repo.isPrivate -or $repo.nameWithOwner -ne $Repository -or $Repository -notmatch '/yelplens-research$') { throw 'Repository must be the intended dedicated PRIVATE Yelp research repository.' }
$safeRoot = $projectRoot.Replace([char]92,[char]47)
$branch = git -c "safe.directory=$safeRoot" branch --show-current
if ($LASTEXITCODE -ne 0 -or -not $branch) { throw 'Cannot inspect the local repository branch.' }
$origin = git -c "safe.directory=$safeRoot" remote get-url origin 2>$null
if ($origin -and $origin -notin @("https://github.com/$Repository.git", "git@github.com:$Repository.git")) { throw 'Existing origin differs; refusing to replace it.' }
# Only authored code, design documents, safe inventory and reconstruction material.
git -c "safe.directory=$safeRoot" add -- .gitignore README.md pyproject.toml requirements.lock references.bib configs src app scripts tests notebooks/audit_evidence.ipynb reference/original/README.md docs technical_handoff/CONTRIBUTION_RECORD.md technical_handoff/RELEASE_CHECKLIST.md
if ($LASTEXITCODE -ne 0) { throw 'Git staging failed. Use an owner shell with permission to write this checkout metadata.' }
& .\.venv\Scripts\python.exe scripts/privacy_scan.py
if ($LASTEXITCODE -ne 0) { throw 'Staged privacy scan failed; no commit/push performed.' }
git -c "safe.directory=$safeRoot" diff --cached --stat
git -c "safe.directory=$safeRoot" commit -m 'Build AI-assisted CPU research foundation with audited limits and executed software QA'
if ($LASTEXITCODE -ne 0) { throw 'Commit failed. Configure the correct owner Git identity locally if needed; no push performed.' }
if (-not $origin) {
    git -c "safe.directory=$safeRoot" remote add origin "https://github.com/$Repository.git"
    if ($LASTEXITCODE -ne 0) { throw 'Remote configuration failed.' }
}
& .\.venv\Scripts\python.exe scripts/privacy_scan.py
if ($LASTEXITCODE -ne 0) { throw 'Pre-push privacy scan failed.' }
git -c "safe.directory=$safeRoot" push -u origin $branch
if ($LASTEXITCODE -ne 0) { throw 'Push failed. No force-push or history rewrite will be attempted.' }
$localSha = git -c "safe.directory=$safeRoot" rev-parse HEAD
$remoteLine = git -c "safe.directory=$safeRoot" ls-remote origin "refs/heads/$branch"
if ($LASTEXITCODE -ne 0 -or -not $remoteLine) { throw 'Cannot verify remote branch.' }
$remoteSha = ($remoteLine -split '\s+')[0]
$finalRepo = (gh repo view $Repository --json isPrivate,url | ConvertFrom-Json)
if ($localSha -ne $remoteSha -or -not $finalRepo.isPrivate) { throw 'Remote SHA/privacy verification failed.' }
$receipt = [ordered]@{ status='private_code_foundation_released_research_partial'; repository_url=$finalRepo.url; visibility='private'; branch=$branch; release_commit=$localSha; remote_commit=$remoteSha; local_remote_hash_match=$true; checked_utc=[DateTime]::UtcNow.ToString('o'); research_complete=$false }
$receipt | ConvertTo-Json | Set-Content -LiteralPath technical_handoff/GIT_RELEASE_RECEIPT.json -Encoding UTF8
Write-Output "Verified private CODE FOUNDATION release: $($finalRepo.url) at $localSha. Empirical research acceptance remains incomplete."
