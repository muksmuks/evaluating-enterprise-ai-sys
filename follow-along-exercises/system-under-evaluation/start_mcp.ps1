# Start the Kestrelmark workbench MCP server (Windows). Same options as start_mcp.sh:
#   .\start_mcp.ps1            streamable HTTP on http://127.0.0.1:8765/mcp
#   .\start_mcp.ps1 --stdio    MCP over stdin/stdout
$Root = Split-Path -Parent $PSScriptRoot
$Py = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { Write-Error "No .venv found: run $Root\setup.ps1 first."; exit 1 }
if (-not ($args -contains "--stdio" -or $args -contains "--manifest")) {
    $Port = 8765
    for ($i = 0; $i -lt $args.Count; $i++) { if ($args[$i] -eq "--port") { $Port = $args[$i + 1] } }
    [Console]::Error.WriteLine("Connect a host to http://127.0.0.1:$Port/mcp")
    [Console]::Error.WriteLine("  Claude Code:  claude mcp add --transport http kestrelmark http://127.0.0.1:$Port/mcp")
    [Console]::Error.WriteLine("  stdio hosts:  command `"$PSScriptRoot\start_mcp.ps1`", args [`"--stdio`"] (see start_mcp.sh for more)")
}
& $Py -m kestrel_mcp @args
exit $LASTEXITCODE
