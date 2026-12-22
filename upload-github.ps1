param([switch]$Preview)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
function Run($program,[string[]]$arguments) {
    & $program @arguments
    if ($LASTEXITCODE -ne 0) { throw "$program 执行失败，已停止。" }
}
$gh = "$env:ProgramFiles\GitHub CLI\gh.exe"
if (!(Test-Path $gh)) { $gh=(Get-Command gh.exe).Source }
$owner='Sylvie-Hope'
$name='Trilogy-Save-Editor-ZH'
$repo="$owner/$name"
$url="https://github.com/$repo"
$base='6451f23d1fba62358328dce4e87733970f36ebf1'
$ref='refs/heads/zh-upload'
# Keep the filesystem path in Unicode, independent of the console code page.
$gitDir=Join-Path $PSScriptRoot '.git'
if (!(Test-Path -LiteralPath $gitDir -PathType Container)) { throw '请在包含 .git 目录的项目根目录中运行此脚本。' }
$env:GIT_INDEX_FILE=Join-Path $gitDir ("publish-"+[guid]::NewGuid()+".index")
try {
    # Preserve upstream history and its original test fixtures, never local saves.
    Run git @('read-tree',$base)
    Run git @('rm','--cached','-q','.github/workflows/CI.yml')
    $paths=@('.gitignore','README-中文.md','CHANGELOG-zh.md','build-zh.ps1','rust-toolchain.toml','index.html','tailwind.config.js','一键上传GitHub.cmd','upload-github.ps1','src','app','macros','databases','translation/*.tsv','translation/*.py','translation/smoke.cjs','translation/coverage.json')
    Run git (@('-c','core.safecrlf=false','add','--')+$paths)
    $files=Run git @('diff','--cached','--name-only',$base)
    if ($files -match '\.(pcsav|xbsav|sav|ps4sav|MassEffectSave|env|key|pem|exe|zip)$') {throw '发现不应上传的文件。'}
    $tree=Run git @('write-tree')
    Write-Host "目标 $url （私有）  相对上游变化 $($files.Count) 个文件"
    if ($Preview) {
        Run git @('-c','core.quotepath=false','diff','--cached','--name-status',$base)
        Write-Host '本地预览完成，未联网或推送。'
        exit 0
    }
    $user=Run $gh @('api','user','--jq','.login')
    if ($user -ne $owner) {throw "当前登录账号与 $owner 不符。"}
    $parent=Run git @('for-each-ref','--format=%(objectname)',$ref)
    if (!$parent) {
        Run $gh @('repo','create',$repo,'--private','--description','质量效应三部曲存档编辑器 2.2.1 简体中文汉化版')
        $parent=$base
        Run git @('update-ref',$ref,$parent)
    }
    $visibility=Run $gh @('repo','view',$repo,'--json','visibility','--jq','.visibility')
    if ($visibility -ne 'PRIVATE') { throw '目标仓库不是私有仓库，停止上传。' }
    $previous=Run git @('rev-parse',"$parent^{tree}")
    if ($tree -ne $previous) {
        $commit=Run git @('-c',"user.name=$owner",'-c',"user.email=$owner@users.noreply.github.com",'commit-tree',$tree,'-p',$parent,'-m','更新质量效应三部曲存档编辑器简体中文汉化')
        Run git @('update-ref',$ref,$commit,$parent)
    }
    $env:Path=(Split-Path $gh)+";"+$env:Path
    $helper='credential.helper=!gh.exe auth git-credential'
    Run git @('-c','credential.helper=','-c',$helper,'-c','http.version=HTTP/1.1','-c','http.postBuffer=33554432','push',"$url.git","$($ref):refs/heads/main")
    $localCommit=Run git @('rev-parse',$ref)
    $remoteCommit=Run $gh @('api',"repos/$repo/git/ref/heads/main",'--jq','.object.sha')
    if ($localCommit -ne $remoteCommit) { throw '远端提交尚未与本地一致，请稍后重试。' }
    Write-Host "上传成功 $url" -ForegroundColor Green
} finally {
    Remove-Item -LiteralPath $env:GIT_INDEX_FILE -Force -ErrorAction SilentlyContinue
}

