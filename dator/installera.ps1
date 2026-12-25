# Installerar Packtowns vakt: kollar butikerna var femte minut medan datorn är på. Kräver inte administratör.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$hem = Join-Path $env:LOCALAPPDATA 'Packtown'
$repo = Join-Path $hem 'repo'
$kod = if ($env:PACKTOWN_KOD) { $env:PACKTOWN_KOD } else { 'main' }
$gren = if ($env:PACKTOWN_GREN) { $env:PACKTOWN_GREN } else { 'data' }

function Klara($vad) { if ($LASTEXITCODE -ne 0) { throw "$vad gick inte (kod $LASTEXITCODE)" } }
function Hamta-Path { $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') + ';' + $env:Path }
function Finn-Python {
    foreach ($p in @('py -3', 'python')) {
        $d = $p.Split(' '); if (-not (Get-Command $d[0] -ErrorAction SilentlyContinue)) { continue }
        # Windows har en låtsas-python som bara öppnar butiken, därför provas den på riktigt.
        try { $v = & $d[0] @($d | Select-Object -Skip 1) -c 'import sys; print(sys.executable if sys.version_info >= (3, 11) else "")' 2>$null } catch { $v = '' }
        if ($LASTEXITCODE -eq 0 -and $v) { return "$v".Trim() }
    }
}

try {
    Write-Host 'Installerar Packtowns vakt' -ForegroundColor Yellow
    Hamta-Path
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        Write-Host '1/5 Hämtar Git ...'
        winget install --id Git.Git -e --source winget --scope user --silent --accept-package-agreements --accept-source-agreements | Out-Null
        Hamta-Path; $env:Path += ";$env:LOCALAPPDATA\Programs\Git\cmd"
        if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Git gick inte att installera' }
    } else { Write-Host '1/5 Git finns' }
    $python = Finn-Python
    if (-not $python) {
        Write-Host '2/5 Hämtar Python ...'
        winget install --id Python.Python.3.13 -e --source winget --scope user --silent --accept-package-agreements --accept-source-agreements | Out-Null
        Hamta-Path; $python = Finn-Python
        if (-not $python) { $python = "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" }
        if (-not (Test-Path $python)) { throw 'Python gick inte att installera' }
    } else { Write-Host '2/5 Python finns' }

    Write-Host '3/5 Hämtar vakten ...'
    # En vakt som redan går stoppas, bara den som ligger i vår egen mapp.
    Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -like "*$repo\dator\vakt_dator.py*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    New-Item -ItemType Directory -Force $hem | Out-Null
    $ErrorActionPreference = 'Continue'  # git skriver vanliga upplysningar som om de vore fel
    if (Test-Path "$repo\.git") { git -C $repo fetch -q origin $kod; Klara 'Hämtningen'; git -C $repo reset -q --hard FETCH_HEAD; Klara 'Uppdateringen' }
    else { git clone -q -c core.autocrlf=false --single-branch --branch $kod https://github.com/WissamRipple/Packdrop.git $repo; Klara 'Hämtningen' }
    if (-not (Test-Path "$hem\python\Scripts\python.exe")) { & $python -m venv "$hem\python"; Klara 'Pythonmiljön' }
    & "$hem\python\Scripts\python.exe" -m pip install -q --disable-pip-version-check beautifulsoup4==4.13.4; Klara 'beautifulsoup4'

    Write-Host '4/5 Kollar att vakten får spara till GitHub. Öppnas ett fönster: logga in på GitHub och tryck på godkänn.'
    git -C $repo fetch -q --depth 1 origin "+refs/heads/${gren}:refs/remotes/origin/${gren}"; Klara 'Läget'
    git -C $repo push -q --dry-run origin "origin/${gren}:refs/heads/packtown-prov"; Klara 'Inloggningen på GitHub'

    Write-Host '5/5 Startar vakten, nu och varje gång Windows startar'
    $s = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Startup')) 'Packtown-vakten.lnk'))
    $s.TargetPath = "$hem\python\Scripts\pythonw.exe"; $s.Arguments = "`"$repo\dator\vakt_dator.py`""; $s.WorkingDirectory = $hem; $s.Save()
    Remove-Item "$hem\vakten.txt" -ErrorAction SilentlyContinue
    Start-Process $s.TargetPath -ArgumentList $s.Arguments -WorkingDirectory $hem
    Write-Host 'Första rundan tar några minuter ...'
    $rad = $null
    for ($i = 0; $i -lt 90 -and -not $rad; $i++) { Start-Sleep 5; $rad = Get-Content "$hem\vakten.txt" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-String 'Klart|hoppades' | Select-Object -Last 1 }
    if ("$rad" -like '*Klart*') { Write-Host "KLART! Vakten är igång. $rad" -ForegroundColor Green } else { throw "Första rundan blev inte klar. $rad" }
    Write-Host "Loggen: $hem\vakten.txt    Ta bort vakten: $repo\dator\ta-bort.cmd"
} catch { Write-Host "STOPP: $_" -ForegroundColor Red; exit 1 }
