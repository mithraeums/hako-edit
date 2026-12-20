# SPDX-License-Identifier: GPL-3.0-or-later — Copyright (C) 2026 Zachary Blauser
# install.ps1: hake, the editor, on Windows, from the latest GitHub release.
#
#   irm https://mithraeums.github.io/hake.ps1 | iex
#
# Puts hake.exe in %USERPROFILE%\.hako\bin, beside hako, and adds that folder
# to your user PATH so `hake` works in a new terminal. The build is checked against
# its .sha256 before it is installed.
#   $env:HAKE_REPO    another repo (default mithraeums/hako-edit)
#   $env:HAKE_BASE    a URL holding the zip and .sha256, instead of the latest
#                      release (to try a build before it is released)
#   $env:HAKE_NOPATH  1 leaves PATH alone
#   $env:HAKE_DIR     another folder for hake.exe
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'   # the progress bar makes downloads crawl in PowerShell 5
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$repo = if ($env:HAKE_REPO) { $env:HAKE_REPO } else { 'mithraeums/hako-edit' }
$root = if ($env:HOME) { $env:HOME } else { $env:USERPROFILE }
$bin = if ($env:HAKE_DIR) { $env:HAKE_DIR } else { Join-Path $root '.hako\bin' }
$tmp = Join-Path ([IO.Path]::GetTempPath()) ('hake-' + [guid]::NewGuid())
New-Item -ItemType Directory -Force $bin, $tmp | Out-Null

try {
	$base = $env:HAKE_BASE
	if (-not $base) {
		Write-Host "fetching the latest release of $repo..."
		$tag = (Invoke-RestMethod "https://api.github.com/repos/$repo/releases/latest").tag_name
		if (-not $tag) { throw 'could not resolve the latest release (rate-limited?)' }
		Write-Host "latest: $tag"
		$base = "https://github.com/$repo/releases/download/$tag"
	}
	$name = 'hake-windows-x86_64'
	$zip = Join-Path $tmp "$name.zip"
	$sha = Join-Path $tmp "$name.sha256"
	Invoke-WebRequest "$base/$name.zip" -OutFile $zip -UseBasicParsing
	Invoke-WebRequest "$base/$name.sha256" -OutFile $sha -UseBasicParsing
	Expand-Archive $zip -DestinationPath $tmp -Force
	$exe = Join-Path $tmp "$name\hake.exe"
	$want = ((Get-Content $sha -Raw).Trim() -split '\s+')[0].ToLower()
	$got = (Get-FileHash $exe -Algorithm SHA256).Hash.ToLower()
	if ($got -ne $want) { throw "sha256 verify FAILED for $name" }
	Write-Host 'sha256 ok.'

	# a running .exe can be renamed but not overwritten: the old one steps aside
	# (hake's code pane may be running hako, or hake --update is running this)
	$dest = Join-Path $bin 'hake.exe'
	$old = "$dest.old"
	Remove-Item -Force $old -ErrorAction SilentlyContinue
	if (Test-Path $dest) { Move-Item -Force $dest $old }
	try { Copy-Item $exe $dest -Force }
	catch {
		if (Test-Path $old) { Move-Item -Force $old $dest }
		throw "could not write $dest"
	}
	Remove-Item -Force $old -ErrorAction SilentlyContinue   # fails while the old one runs; the next install clears it

	if ($env:HAKE_NOPATH -ne '1') {
		$path = [Environment]::GetEnvironmentVariable('Path', 'User')
		if (-not (($path -split ';') -contains $bin)) {
			$new = if ($path) { $path.TrimEnd(';') + ";$bin" } else { $bin }
			[Environment]::SetEnvironmentVariable('Path', $new, 'User')
			Write-Host "added $bin to your user PATH (new terminals see it)"
		}
		if (-not (($env:Path -split ';') -contains $bin)) { $env:Path = "$env:Path;$bin" }
	}

	& $dest --version
	Write-Host 'installed. the code pane needs hako: irm https://mithraeums.github.io/hako.ps1 | iex'
}
finally {
	Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}
