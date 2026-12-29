param([switch]$BuildOnly)
$ErrorActionPreference = 'Stop'
$env:JAVA_HOME = 'C:\Program Files\Java\jdk-17'
if (-not (Test-Path "$env:JAVA_HOME\bin\java.exe")) {
    throw 'Java 17 not found.'
}
$mavenCommand = Get-Command mvn.cmd -ErrorAction SilentlyContinue
$maven = if ($mavenCommand) { $mavenCommand.Source } else {
    Get-ChildItem -LiteralPath "$env:USERPROFILE\.m2\wrapper\dists" -Filter mvn.cmd -Recurse -ErrorAction SilentlyContinue |
        Select-Object -First 1 -ExpandProperty FullName
}
if (-not $maven) { throw 'Maven not found. Nothing was installed.' }
Push-Location (Join-Path $PSScriptRoot 'spring-api')
try {
    & $maven -B -ntp "-Dmaven.repo.local=$PSScriptRoot\.cache\maven" '-DskipTests' package
    if ($LASTEXITCODE -ne 0) { throw 'Spring API build failed.' }
    if (-not $BuildOnly) {
        & "$env:JAVA_HOME\bin\java.exe" '-Dfile.encoding=UTF-8' -jar 'target\soft-skills-api-0.0.1-SNAPSHOT.jar'
        if ($LASTEXITCODE -ne 0) { throw 'Spring API stopped with an error.' }
    }
} finally {
    Pop-Location
}
