param(
    [Parameter(Mandatory)][string]$Request,
    [Parameter(Mandatory)][string]$Log,
    [switch]$First
)

$ErrorActionPreference = 'Stop'
$reviewCli = Join-Path $env:LOCALAPPDATA 'Claude-Data/claude_pzs8sxrjxfjjc/claude-code/2.1.330/9424831ad51c/claude.exe'
if ((Get-FileHash -LiteralPath $reviewCli -Algorithm SHA256).Hash -ne 'FA797C1BC7D4A3511DA42622BAE53A2B7F1276AE328C668F2BFEF44635301CAA') { throw 'The verified Claude Code executable changed' }
$reviewWorkspace = Join-Path $env:LOCALAPPDATA 'Temp/claude-krk-half-2026-12-05-stage-workspace'
$reviewSessionFile = Join-Path $PSScriptRoot 'review-session.txt'
$reviewLog = Join-Path $PSScriptRoot $Log
$reviewStderr = $reviewLog + '.stderr'
$requestPath = Join-Path $PSScriptRoot $Request
if (Test-Path -LiteralPath $reviewLog) { throw "Review log exists: $reviewLog" }
if ($First) {
    $initialFiles = @(Get-ChildItem -LiteralPath $reviewWorkspace -Force | Sort-Object Name)
    if (($initialFiles.Name -join ',') -ne 'instructions.md,prompt.md,selector-interface.md') { throw 'Stage-one workspace contains unexpected files' }
    $manifest = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'manifest.json') -Raw | ConvertFrom-Json
    foreach ($inputFile in $initialFiles) {
        $hash = (Get-FileHash -LiteralPath $inputFile.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($hash -cne $manifest.initial_inputs_sha256_lf.($inputFile.Name)) { throw "Mismatched input: $($inputFile.Name)" }
        $inputFile.IsReadOnly = $true
    }
    if (Test-Path -LiteralPath $reviewSessionFile) { throw 'Review session already initialized' }
    $reviewSession = [guid]::NewGuid().ToString()
    Set-Content -LiteralPath $reviewSessionFile -Value $reviewSession -Encoding utf8
    $reviewSessionFlags = @('--session-id', $reviewSession)
} else {
    $reviewSession = (Get-Content -LiteralPath $reviewSessionFile -Raw).Trim()
    $reviewSessionFlags = @('--resume', $reviewSession)
}
$reviewPrompt = Get-Content -LiteralPath $requestPath -Raw -Encoding utf8
$env:CLAUDE_CODE_DISABLE_AUTO_MEMORY = '1'
Set-Location -LiteralPath $reviewWorkspace
& $reviewCli @reviewSessionFlags --model claude-opus-5-5 --effort high --restricted --safe-mode --strict-mcp-config --no-chrome --disable-slash-commands --permission-mode acceptEdits --tools 'Read,Write,Edit,Glob,Grep' --output-format stream-json --verbose -p $reviewPrompt 2> $reviewStderr |
    ForEach-Object {
        $eventData = $_ | ConvertFrom-Json -AsHashtable -Depth 100
        if ($eventData.type -eq 'assistant') {
            $eventData.message.content = @($eventData.message.content | Where-Object { $_.type -notin 'thinking','redacted_thinking' })
        }
        $eventData | ConvertTo-Json -Depth 100 -Compress | Add-Content -LiteralPath $reviewLog -Encoding utf8
        if ($eventData.type -eq 'system' -and $eventData.subtype -eq 'init') {
            if ($eventData.model -ne 'claude-opus-5-5' -or $eventData.claude_code_version -ne '2.1.330' -or $eventData.mcp_servers.Count -ne 0 -or (($eventData.tools | Sort-Object) -join ',') -ne 'Edit,Glob,Grep,Read,Write' -or $eventData.session_id -ne $reviewSession) { throw 'Unexpected model, CLI version, tools, MCP server or session' }
            Write-Output ('Model: ' + $eventData.model + '. Tools: ' + ($eventData.tools -join ', '))
        }
        foreach ($block in $eventData.message.content) {
            if ($block.type -eq 'tool_use') { Write-Output ($block.name + ' ' + $block.input.file_path + $block.input.path) }
        }
        if ($eventData.type -eq 'result') {
            $eventData | Select-Object -Property @{n='subtype';e={$_['subtype']}},@{n='is_error';e={$_['is_error']}},@{n='result';e={$_['result']}} | ConvertTo-Json -Compress | Write-Output
        }
    }
exit $LASTEXITCODE
