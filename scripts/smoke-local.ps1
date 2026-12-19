$ErrorActionPreference = 'Stop'
$base = 'http://127.0.0.1:8000'
if (-not $env:ADMIN_TOKEN) { throw 'Set ADMIN_TOKEN in this PowerShell process before running the local smoke checks.' }
function Assert($condition, $message) { if (-not $condition) { throw $message } }
$health = Invoke-RestMethod "$base/api/health"
Assert $health.ok 'Health endpoint failed.'
foreach ($lang in @('en','hi','nl','es')) { $c = Invoke-RestMethod "$base/api/catalog?lang=$lang"; Assert ($c.language -eq $lang) "Catalogue locale failed: $lang" }
$story = @{text='I am 30 years old and have a bank account. I am not an income-tax payer.'; language='en'; facts=@{indian_citizen=$true;age=30;bank=$true;income_tax=$false}} | ConvertTo-Json -Depth 8
$agent = Invoke-RestMethod -Method Post -Uri "$base/api/agent/loop" -ContentType 'application/json' -Body $story
$offlineStory = @{text='Tengo 38 años, soy ciudadano indio y agricultor. Ingreso familiar: 250000 rupias. Tengo una cuenta bancaria.'; language='es'} | ConvertTo-Json -Depth 8
$offline = Invoke-RestMethod -Method Post -Uri "$base/api/agent/loop" -ContentType 'application/json' -Body $offlineStory
Assert ($offline.facts.age -eq 38 -and $offline.facts.indian_citizen -eq $true -and $offline.facts.income -eq 250000) 'Backend offline Spanish story parsing failed.'
Assert ($offline.extraction -like 'Offline pattern extraction*') 'No-key agent did not use the offline parser.'
Assert ($agent.trace.Count -gt 0) 'Agent trace is empty.'
Assert ($agent.verifier.verdict -ne 'blocked') 'Expected supplied facts to have a trace-supported response.'
$unknown = @{facts=@{age=30;bank=$true;income_tax=$false};scheme='apy';claim='You are eligible.'} | ConvertTo-Json -Depth 8
$v = Invoke-RestMethod -Method Post -Uri "$base/api/verify" -ContentType 'application/json' -Body $unknown
Assert ($v.verdict -eq 'blocked') 'Missing citizenship should not support eligibility.'
$blocked = @{facts=@{age=72};scheme='vayvandana';claim='You are guaranteed to receive this benefit.'} | ConvertTo-Json -Depth 8
$g = Invoke-RestMethod -Method Post -Uri "$base/api/verify" -ContentType 'application/json' -Body $blocked
Assert ($g.verdict -eq 'blocked') 'Guarantee claim was not blocked.'
$ev = @{facts=@{indian_citizen=$true;age=30;bank=$true;income_tax=$false};scheme='apy';consent=$false} | ConvertTo-Json -Depth 8
try { Invoke-RestMethod -Method Post -Uri "$base/api/evidence" -ContentType 'application/json' -Body $ev | Out-Null; throw 'Evidence unexpectedly saved without consent.' } catch { if ($_.Exception.Response.StatusCode.value__ -ne 400) { throw } }
$ev = @{facts=@{indian_citizen=$true;age=30;bank=$true;income_tax=$false};scheme='apy';consent=$true} | ConvertTo-Json -Depth 8
$saved = Invoke-RestMethod -Method Post -Uri "$base/api/evidence" -ContentType 'application/json' -Body $ev
$loaded = Invoke-RestMethod "$base/api/evidence/$($saved.id)"
Assert ($loaded.rule_version) 'Saved evidence lacks a rule version.'
Invoke-RestMethod -Method Delete -Uri "$base/api/evidence/$($saved.id)" | Out-Null
$report = @{facts=@{indian_citizen=$true;age=30;bank=$true;income_tax=$false};scheme='apy';note='Local smoke test synthetic report'} | ConvertTo-Json -Depth 8
$created = Invoke-RestMethod -Method Post -Uri "$base/api/reports" -ContentType 'application/json' -Body $report
Assert ($created.status -eq 'unverified') 'Report was not held for review.'
$confirm = @{expect='eligible'} | ConvertTo-Json
$reviewed = Invoke-RestMethod -Method Post -Uri "$base/api/reports/$($created.id)/confirm" -Headers @{'x-admin-token'=$env:ADMIN_TOKEN} -ContentType 'application/json' -Body $confirm
Assert $reviewed.included_in_regression_suite 'Confirmed report did not enter the regression suite.'
Write-Host 'Local smoke checks passed. Synthetic reviewer feedback was written to the configured local DB.' -ForegroundColor Green
