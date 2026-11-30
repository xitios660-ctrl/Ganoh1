$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force stage/python, stage/mongo, stage/frontend, stage/windows, stage/scripts | Out-Null
$pythonVersion = python -c 'import platform; print(platform.python_version())'
$pythonZip = Join-Path $env:RUNNER_TEMP 'ganoh-python.zip'
Invoke-WebRequest "https://www.python.org/ftp/python/$pythonVersion/python-$pythonVersion-embed-amd64.zip" -OutFile $pythonZip
Expand-Archive $pythonZip stage/python -Force
Set-Content stage/python/python311._pth @('python311.zip', '.', 'Lib/site-packages', 'import site') -Encoding ascii

# Exclude development tools and the unused jq package.
$requirements = Join-Path $env:RUNNER_TEMP 'ganoh-windows-requirements.txt'
Get-Content backend/requirements.txt | Where-Object { $_ -notmatch '^(jq|pytest|black|isort|flake8|mypy)([=<>@ ]|$)' } | Set-Content $requirements
python -m pip install -r $requirements --target stage/python/Lib/site-packages
if ($LASTEXITCODE) { exit $LASTEXITCODE }

$mongoZip = Join-Path $env:RUNNER_TEMP 'ganoh-mongodb.zip'
$mongoDir = Join-Path $env:RUNNER_TEMP 'ganoh-mongodb'
Invoke-WebRequest 'https://fastdl.mongodb.org/windows/mongodb-windows-x86_64-7.0.28.zip' -OutFile $mongoZip
Expand-Archive $mongoZip $mongoDir -Force
Copy-Item "$mongoDir/*/bin/mongod.exe" stage/mongo
Get-ChildItem "$mongoDir/*" -File | Where-Object { $_.Name -match '^LICENSE|^THIRD-PARTY|^README' } | Copy-Item -Destination stage/mongo
Copy-Item backend stage/backend -Recurse
Copy-Item frontend/build stage/frontend/build -Recurse
Copy-Item windows/ganoh.pyw stage/windows
Copy-Item scripts/migrate_mongo.py stage/scripts
