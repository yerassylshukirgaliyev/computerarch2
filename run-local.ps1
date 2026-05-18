$ErrorActionPreference = "Stop"
$WarningPreference = "SilentlyContinue"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Join-Path $Root "backend"
$VenvDir = Join-Path $BackendDir ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"

if (-not (Test-Path $VenvPython)) {
    Write-Host "Creating Python virtual environment..."
    python -m venv $VenvDir
}

Write-Host "Installing backend dependencies..."
& $VenvPython -m pip install -r (Join-Path $BackendDir "requirements.txt")

Write-Host ""
Write-Host "Starting backend without Docker..."

$BackendJob = Start-Job -Name "ssd-ftl-backend" -ScriptBlock {
    param($PythonPath, $WorkDir)
    Set-Location $WorkDir
    & $PythonPath -m uvicorn main:app --host 127.0.0.1 --port 8000
} -ArgumentList $VenvPython, $BackendDir

Start-Sleep -Seconds 2

Write-Host ""
Write-Host "Backend is running:"
Write-Host "  API:      http://localhost:8000"
Write-Host "  API docs: http://localhost:8000/docs"
Write-Host ""
Write-Host "Keep this terminal open. Press Ctrl+C to stop."
Write-Host ""

try {
    while ($true) {
        $BackendJobState = (Get-Job -Id $BackendJob.Id).State

        if ($BackendJobState -ne "Running") {
            Receive-Job -Id $BackendJob.Id
            throw "Backend stopped."
        }

        Start-Sleep -Seconds 2
    }
}
finally {
    Write-Host "Stopping backend..."
    Stop-Job -Id $BackendJob.Id -ErrorAction SilentlyContinue
    Remove-Job -Id $BackendJob.Id -Force -ErrorAction SilentlyContinue
}
