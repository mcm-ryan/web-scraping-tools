# PowerShell script for running xlsx-to-csv tests
# Usage: .\test.ps1 [suite] [options]

param(
    [Parameter(Position=0)]
    [ValidateSet("basic", "core", "cli", "performance", "all", "quick", "")]
    [string]$Suite = "all",
    
    [Parameter()]
    [ValidateSet(0, 1, 2)]
    [int]$Verbosity = 1,
    
    [Parameter()]
    [switch]$FailFast,
    
    [Parameter()]
    [switch]$List,
    
    [Parameter()]
    [switch]$Pytest,
    
    [Parameter()]
    [switch]$Coverage,
    
    [Parameter()]
    [switch]$Help
)

# Help message
if ($Help) {
    Write-Host "xlsx-to-csv Test Runner" -ForegroundColor Green
    Write-Host "========================"
    Write-Host ""
    Write-Host "Usage: .\test.ps1 [suite] [options]"
    Write-Host ""
    Write-Host "Test Suites:"
    Write-Host "  basic       Basic functionality and imports"
    Write-Host "  core        Core functionality (data processing, file operations)"
    Write-Host "  cli         Command-line interface and integration tests"
    Write-Host "  performance Performance and stress tests"
    Write-Host "  quick       Quick subset for development"
    Write-Host "  all         All tests except performance (default)"
    Write-Host ""
    Write-Host "Options:"
    Write-Host "  -Verbosity   Test output verbosity (0-2, default: 1)"
    Write-Host "  -FailFast    Stop on first failure"
    Write-Host "  -List        List available test suites"
    Write-Host "  -Pytest      Use pytest instead of unittest"
    Write-Host "  -Coverage    Run with coverage report"
    Write-Host "  -Help        Show this help message"
    Write-Host ""
    Write-Host "Examples:"
    Write-Host "  .\test.ps1 quick"
    Write-Host "  .\test.ps1 core -Verbosity 2"
    Write-Host "  .\test.ps1 all -FailFast"
    Write-Host "  .\test.ps1 -Pytest -Coverage"
    exit 0
}

# Change to the xlsx-to-csv directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

Write-Host "xlsx-to-csv Test Runner" -ForegroundColor Green
Write-Host "==============================" -ForegroundColor Green

# Check if we're in the right directory
if (-not (Test-Path "xlsx_to_csv")) {
    Write-Host "Error: xlsx_to_csv package not found. Make sure you're in the correct directory." -ForegroundColor Red
    exit 1
}

# Check Python installation
try {
    $PythonVersion = python --version 2>&1
    Write-Host "Python: $PythonVersion" -ForegroundColor Cyan
} catch {
    Write-Host "Error: Python not found. Please install Python and add it to PATH." -ForegroundColor Red
    exit 1
}

# Check required packages
Write-Host "Checking dependencies..." -ForegroundColor Cyan
$RequiredPackages = @("pandas", "openpyxl", "numpy")
$MissingPackages = @()

foreach ($Package in $RequiredPackages) {
    try {
        python -c "import $Package" 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "+ $Package" -ForegroundColor Green
        } else {
            Write-Host "- $Package" -ForegroundColor Red
            $MissingPackages += $Package
        }
    } catch {
        Write-Host "- $Package" -ForegroundColor Red
        $MissingPackages += $Package
    }
}

if ($MissingPackages.Count -gt 0) {
    Write-Host ""
    Write-Host "Missing packages: $($MissingPackages -join ', ')" -ForegroundColor Red
    Write-Host "Install with: pip install $($MissingPackages -join ' ')" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Run with pytest if requested
if ($Pytest) {
    Write-Host "Running tests with pytest..." -ForegroundColor Cyan
    
    # Check if pytest is available
    try {
        python -c "import pytest" 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "pytest not found. Installing..." -ForegroundColor Yellow
            pip install pytest
            if ($LASTEXITCODE -ne 0) {
                Write-Host "Failed to install pytest" -ForegroundColor Red
                exit 1
            }
        }
    } catch {
        Write-Host "Error checking pytest" -ForegroundColor Red
        exit 1
    }
    
    # Build pytest command
    $PytestArgs = @()
    
    if ($Coverage) {
        # Check if coverage is available
        try {
            python -c "import coverage" 2>$null
            if ($LASTEXITCODE -ne 0) {
                Write-Host "coverage not found. Installing pytest-cov..." -ForegroundColor Yellow
                pip install pytest-cov
            }
        } catch {
            pip install pytest-cov
        }
        $PytestArgs += "--cov=xlsx_to_csv"
        $PytestArgs += "--cov-report=html"
        $PytestArgs += "--cov-report=term"
    }
    
    if ($FailFast) {
        $PytestArgs += "-x"
    }
    
    # Add verbosity
    for ($i = 0; $i -lt $Verbosity; $i++) {
        $PytestArgs += "-v"
    }
    
    # Add suite-specific markers
    if ($Suite -and $Suite -ne "" -and $Suite -ne "all") {
        $PytestArgs += "-m"
        $PytestArgs += $Suite
    }
    
    # Run pytest
    $Command = "python -m pytest tests/ $($PytestArgs -join ' ')"
    Write-Host "Command: $Command" -ForegroundColor DarkGray
    Invoke-Expression $Command
    
    if ($Coverage -and $LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "Coverage report generated in htmlcov/index.html" -ForegroundColor Green
    }
    
} else {
    # Run with custom test runner
    Write-Host "Running tests with custom runner..." -ForegroundColor Cyan
    
    $RunnerArgs = @()
    
    if ($Suite -and $Suite -ne "") {
        $RunnerArgs += $Suite
    }
    
    $RunnerArgs += "-v"
    $RunnerArgs += $Verbosity
    
    if ($FailFast) {
        $RunnerArgs += "--failfast"
    }
    
    if ($List) {
        $RunnerArgs += "--list"
    }
    
    # Run custom test runner
    $Command = "python tests/run_tests.py $($RunnerArgs -join ' ')"
    Write-Host "Command: $Command" -ForegroundColor DarkGray
    Invoke-Expression $Command
}

$ExitCode = $LASTEXITCODE
Write-Host ""
if ($ExitCode -eq 0) {
    Write-Host "All tests passed!" -ForegroundColor Green
} else {
    Write-Host "Some tests failed." -ForegroundColor Red
}

exit $ExitCode