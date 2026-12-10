param([string] $RunId = 'run-01')

$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '../..')
$freeze = Get-Content evaluation/week4-freeze.json -Raw -Encoding utf8 | ConvertFrom-Json
$out = Join-Path 'evaluation/week4' $RunId
if (Test-Path -LiteralPath $out) { throw "Run directory already exists: $out" }
New-Item -ItemType Directory -Path $out | Out-Null
$utf8 = New-Object Text.UTF8Encoding($false)
[Console]::OutputEncoding = $utf8

function Write-Json($Path, $Value) {
    [IO.File]::WriteAllText((Join-Path (Get-Location).Path $Path), ($Value | ConvertTo-Json -Depth 12) + "`n", $utf8)
}

function Check-Hash($Path, $Expected) {
    $actual = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $Expected) { throw "Unexpected SHA-256 for $Path ($actual)" }
    $actual
}

function Get-FrozenInputs {
    $inputs = [ordered]@{}
    $inputs[$freeze.questions.path] = Check-Hash $freeze.questions.path $freeze.questions.sha256
    $archive = Join-Path $freeze.snapshot.directory 'source.zip'
    $inputs[$archive] = Check-Hash $archive $freeze.snapshot.archive_sha256
    $manifest = Join-Path $freeze.snapshot.directory 'manifest.json'
    $inputs[$manifest] = Check-Hash $manifest $freeze.snapshot.manifest_sha256
    foreach ($file in $freeze.index.sha256.PSObject.Properties) {
        $path = Join-Path $freeze.index.directory $file.Name
        $inputs[$path] = Check-Hash $path $file.Value
    }
    foreach ($file in $freeze.worktree_sha256.PSObject.Properties) {
        # Accept an LF checkout with the same canonical Git blob.
        $blob = git hash-object --path=$($file.Name) -- $file.Name
        if ($LASTEXITCODE -ne 0 -or $blob -ne $freeze.git_blobs.($file.Name)) {
            throw "Source does not match frozen Git blob: $($file.Name)"
        }
        $inputs[$file.Name] = (Get-FileHash -LiteralPath $file.Name -Algorithm SHA256).Hash.ToLowerInvariant()
    }
    $inputs
}

function Get-OllamaLock {
    $version = (Invoke-RestMethod "$($freeze.ollama.endpoint)/api/version" -TimeoutSec 10).version
    $models = (Invoke-RestMethod "$($freeze.ollama.endpoint)/api/tags" -TimeoutSec 10).models
    $model = $models | Where-Object name -EQ $freeze.ollama.model
    if ($version -ne $freeze.ollama.server_version -or $model.digest -ne $freeze.ollama.digest) {
        throw 'Ollama server version or model digest does not match lock'
    }
    [ordered]@{endpoint = $freeze.ollama.endpoint; server_version = $version; model = $model}
}

$env:OLLAMA_URL = $freeze.ollama.endpoint
$env:OLLAMA_MODEL = $freeze.ollama.model
$env:OLLAMA_TIMEOUT = [string]$freeze.ollama.timeout_s
foreach ($variable in $freeze.runs.environment.PSObject.Properties) {
    Set-Item "Env:$($variable.Name)" $variable.Value
}
$python = '.\.venv\Scripts\python.exe'
$head = git rev-parse HEAD
git diff --quiet $freeze.source_revision -- src evaluation/evaluate.py evaluation/test.jsonl
if ($LASTEXITCODE -ne 0) { throw 'Benchmark source differs from frozen Git revision' }
$packages = @'
import importlib.metadata as md
import json
import platform

names = ('sentence-transformers', 'faiss-cpu', 'torch', 'transformers', 'numpy', 'huggingface-hub')
print(json.dumps(dict(python=platform.python_version(), os=platform.platform(),
                      packages={name: md.version(name) for name in names})))
'@ | & $python -
if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect benchmark Python environment' }
$processor = Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors
$record = [ordered]@{
    source_revision = $freeze.source_revision
    checkout_head = $head
    started_utc = (Get-Date).ToUniversalTime().ToString('o')
    freeze_sha256 = (Get-FileHash evaluation/week4-freeze.json -Algorithm SHA256).Hash.ToLowerInvariant()
    runtime = $packages | ConvertFrom-Json
    processor = $processor
    environment = $freeze.runs.environment
    ollama_before = Get-OllamaLock
    hashes_before = Get-FrozenInputs
    runs = @()
}
$metadata = Join-Path $out 'execution.json'
Write-Json $metadata $record
try {
    foreach ($mode in $freeze.runs.order) {
        $destination = Join-Path $out $mode
        $arguments = @('evaluation/evaluate.py', $freeze.index.directory, '--questions', $freeze.questions.path,
                       '--offline', '--retriever', $mode, '--output', $destination)
        $run = [ordered]@{
            retriever = $mode
            command = "$python $($arguments -join ' ')"
            started_utc = (Get-Date).ToUniversalTime().ToString('o')
            ollama_before = Get-OllamaLock
            questions_sha256_before = Check-Hash $freeze.questions.path $freeze.questions.sha256
        }
        $record.runs += $run
        Write-Json $metadata $record
        $ErrorActionPreference = 'Continue'
        try {
            & $python @arguments 2>&1 | Tee-Object -FilePath (Join-Path $out "$mode.log")
            $run.exit_code = $LASTEXITCODE
        } finally {
            $ErrorActionPreference = 'Stop'
            $run.finished_utc = (Get-Date).ToUniversalTime().ToString('o')
            $results = Join-Path $destination 'results.jsonl'
            $run.completed_questions = if (Test-Path -LiteralPath $results) { @(Get-Content -LiteralPath $results -Encoding utf8).Count } else { 0 }
            $run.questions_sha256_after = Check-Hash $freeze.questions.path $freeze.questions.sha256
            $run.ollama_after = Get-OllamaLock
            Write-Json $metadata $record
        }
        if ($run.exit_code -ne 0 -or $run.completed_questions -ne 40) {
            throw "$mode did not complete: $($run.completed_questions)/40 with exit code $($run.exit_code)"
        }
    }
} finally {
    $record.finished_utc = (Get-Date).ToUniversalTime().ToString('o')
    $record.hashes_after = Get-FrozenInputs
    Write-Json $metadata $record
}
