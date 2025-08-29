Param(
	[string]$OverlayDir = "overlay",
	[string]$Output = "telemetry.apkovl.tar.gz"
)

# Normalize paths relative to script directory so it works from any CWD
$ScriptRoot = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }

if ([System.IO.Path]::IsPathRooted($OverlayDir)) {
	$OverlayPath = $OverlayDir
} else {
	$OverlayPath = Join-Path $ScriptRoot $OverlayDir
}

if ([System.IO.Path]::IsPathRooted($Output)) {
	$OutputPath = $Output
} else {
	$OutputPath = Join-Path $ScriptRoot $Output
}

if (!(Test-Path $OverlayPath)) {
	Write-Error "Overlay directory not found: $OverlayPath"
	exit 1
}

$parent = Split-Path -Parent $OutputPath
if ($parent -and !(Test-Path $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }

# Create tar.gz; requires tar on Windows (available in recent Windows 10+)
pushd $OverlayPath
try {
	# Alpine expects owner root:root and files relative to /
	tar -czf $OutputPath *
} finally {
	popd
}

Write-Host "Created apkovl at $OutputPath"
