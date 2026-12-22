$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

function Invoke-Checked([string]$Executable, [string[]]$Arguments) {
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Executable failed with exit code $LASTEXITCODE" }
}

Invoke-Checked 'python' @('translation/expand.py')
Invoke-Checked 'python' @('translation/compose.py')
Invoke-Checked 'python' @('translation/generate.py')
Invoke-Checked 'python' @('translation/audit.py')
Invoke-Checked 'npm.cmd' @('run', 'release')
Invoke-Checked 'trunk' @('build', '--release', '--dist', 'target/dist')
Invoke-Checked 'cargo' @('build', '-p', 'app', '--release', '--offline', '--locked')
Invoke-Checked 'cargo' @('test', '--workspace', '--offline', '--locked')

$releaseDirectory = Join-Path $PSScriptRoot 'release-zh-CN'
New-Item -ItemType Directory -Force -Path $releaseDirectory | Out-Null
Copy-Item -LiteralPath 'target/release/trilogy-save-editor.exe' -Destination (Join-Path $releaseDirectory 'trilogy-save-editor-zh.exe') -Force
Copy-Item -LiteralPath 'databases' -Destination $releaseDirectory -Recurse -Force
foreach ($document in @('README-中文.md', 'LICENSE.txt', 'LICENSE_FRENCH.txt', 'CHANGELOG-zh.md')) {
    Copy-Item -LiteralPath $document -Destination $releaseDirectory -Force
}
$packageFiles = @('trilogy-save-editor-zh.exe','databases','README-中文.md','LICENSE.txt','LICENSE_FRENCH.txt','CHANGELOG-zh.md') | ForEach-Object { Join-Path $releaseDirectory $_ }
Compress-Archive -LiteralPath $packageFiles -DestinationPath (Join-Path $PSScriptRoot 'Trilogy-Save-Editor-2.2.1-zh-CN.zip') -Force
Write-Host "汉化版已生成：$releaseDirectory"
