#!/usr/bin/env powershell
# PowerShell test script for rate-limit-checker

param(
    [string]$TestType = "all",
    [switch]$Pytest,
    [switch]$Coverage,
    [switch]$FailFast,
    [int]$Verbosity = 1,
    [switch]$Help
)

if ($Help) {
    Write-Host "Rate Limit Checker Test Script" -ForegroundColor Green
    Write-Host "Usage: .\test.ps1 [TestType] [Options]" -ForegroundColor White
    Write-Host ""
    Write-Host "Test Types:" -ForegroundColor Yellow
    Write-Host "  all       - Run all tests (default)"
    Write-Host "  quick     - Run quick tests (basic + cli)"
    Write-Host "  basic     - Run basic functionality tests"
    Write-Host "  core      - Run core tests with mocked responses"
    Write-Host "  cli       - Run CLI tests"
    Write-Host ""
    Write-Host "Options:" -ForegroundColor Yellow
    Write-Host "  -Pytest      - Use pytest instead of unittest"
    Write-Host "  -Coverage    - Generate coverage report"
    Write-Host "  -FailFast    - Stop on first failure"
    Write-Host "  -Verbosity N - Set verbosity level (1-2)"
    Write-Host "  -Help        - Show this help"
    Write-Host ""
    Write-Host "Examples:" -ForegroundColor Cyan
    Write-Host "  .\test.ps1 quick"
    Write-Host "  .\test.ps1 core -Pytest -Coverage"
    Write-Host "  .\test.ps1 all -FailFast -Verbosity 2"
    exit 0
}

Write-Host "Rate Limit Checker Test Suite" -ForegroundColor Green
Write-Host "=============================" -ForegroundColor Green

# Change to the tool directory
$toolDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $toolDir

Write-Host "Current directory: $PWD" -ForegroundColor Yellow

# Determine test files based on type
$testFiles = @()
switch ($TestType.ToLower()) {
    "basic" {
        $testFiles = @("tests/test_basic.py")
        Write-Host "`nRunning basic functionality tests..." -ForegroundColor Cyan
    }
    "core" {
        $testFiles = @("tests/test_core.py")
        Write-Host "`nRunning core tests with mocked responses..." -ForegroundColor Cyan
    }
    "cli" {
        $testFiles = @("tests/test_cli.py")
        Write-Host "`nRunning CLI tests..." -ForegroundColor Cyan
    }
    "quick" {
        $testFiles = @("tests/test_basic.py", "tests/test_cli.py")
        Write-Host "`nRunning quick tests (basic + cli)..." -ForegroundColor Cyan
    }
    "all" {
        $testFiles = @("tests/")
        Write-Host "`nRunning all tests..." -ForegroundColor Cyan
    }
    default {
        Write-Host "`nInvalid test type: $TestType" -ForegroundColor Red
        Write-Host "Valid options: all, quick, basic, core, cli" -ForegroundColor Yellow
        Write-Host "Use -Help for more information" -ForegroundColor Yellow
        exit 1
    }
}

# Use the correct Python executable from virtual environment
$pythonExe = "C:/repos/RedSky-webscraping/.venv/Scripts/python.exe"

# Build command
if ($Pytest) {
    $cmd = "$pythonExe -m pytest"
    $cmd += " " + ($testFiles -join " ")
    
    if ($Verbosity -ge 2) {
        $cmd += " -v -s"
    } elseif ($Verbosity -ge 1) {
        $cmd += " -v"
    }
    
    $cmd += " --tb=short"
    
    if ($FailFast) {
        $cmd += " -x"
    }
    
    if ($Coverage) {
        $cmd += " --cov=rate_limit_checker --cov-report=term-missing --cov-report=html"
    }
} else {
    # Use unittest
    if ($TestType.ToLower() -eq "all") {
        $cmd = "$pythonExe -m unittest discover tests/"
    } else {
        $modules = @()
        foreach ($file in $testFiles) {
            if ($file.EndsWith(".py")) {
                $module = $file -replace "tests/", "tests." -replace "\.py$", ""
                $modules += $module
            }
        }
        $cmd = "$pythonExe -m unittest " + ($modules -join " ")
    }
    
    if ($Verbosity -ge 2) {
        $cmd += " -v"
    }
}

Write-Host "Command: $cmd" -ForegroundColor Gray
Write-Host ""

# Execute the command
Invoke-Expression $cmd

if ($LASTEXITCODE -eq 0) {
    Write-Host "`nTests completed successfully!" -ForegroundColor Green
    if ($Coverage -and $Pytest) {
        Write-Host "Coverage report generated in htmlcov/" -ForegroundColor Cyan
    }
} else {
    Write-Host "`nTests failed!" -ForegroundColor Red
    exit 1
}