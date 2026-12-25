# Installerar Packtowns vakt: kollar butikerna var femte minut medan datorn är på. Kräver inte administratör.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$hem = Join-Path $env:LOCALAPPDATA 'Packtown'
$repo = Join-Path $hem 'repo'
$kod = if ($env:PACKTOWN_KOD) { $env:PACKTOWN_KOD } else { 'main' }
$gren = if ($env:PACKTOWN_GREN) { $env:PACKTOWN_GREN } else { 'data' }

function Klara($vad) { if ($LASTEXITCODE -ne 0) { throw "$vad gick inte (kod $LASTEXITCODE)" } }
function Finn-Python {
    foreach ($p in @("$hem\py\python.exe", 'py -3', 'python')) {
        $d = @(if ($p -like '*\*') { $p } else { $p.Split(' ') })  # @() ytterst, annars blir en ensam sökväg text och $d[0] bara 'C'
        if (-not (Get-Command $d[0] -ErrorAction SilentlyContinue)) { continue }
        # Windows har en låtsas-python som bara öppnar butiken, därför provas den på riktigt.
        try { $v = & $d[0] @($d | Select-Object -Skip 1) -c 'import sys, venv, ensurepip; print(sys.executable if sys.version_info[:2] > (3, 10) else str())' 2>$null } catch { $v = '' }
        if ($LASTEXITCODE -eq 0 -and $v) { return "$v".Trim() }
    }
}
function Hamta-Fil($url, $fil, $sha) {
    for ($i = 1; $i -le 3; $i++) {
        try { Invoke-WebRequest -UseBasicParsing $url -OutFile $fil; break } catch { if ($i -eq 3) { throw "Kunde inte hämta $url ($_)" }; Start-Sleep 5 }
    }
    if ((Get-FileHash $fil -Algorithm SHA256).Hash -ne $sha) { Remove-Item $fil; throw "Filen från $url är inte den väntade" }
}

try {
    Write-Host 'Installerar Packtowns vakt' -ForegroundColor Yellow
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    New-Item -ItemType Directory -Force $hem | Out-Null
    # Inställningar från andra program kan få vår Python att leta på fel ställe.
    $env:PYTHONHOME = $null; $env:PYTHONPATH = $null
    # Saknas Git eller Python hämtas egna kopior till Packtowns mapp. Inget annat på datorn ändras.
    $egna = [bool]$env:PACKTOWN_EGNA  # för prov: låtsas att de saknas
    if (Test-Path "$hem\git\cmd\git.exe") { $env:Path = "$hem\git\cmd;$env:Path"; Write-Host '1/5 Git finns' }
    elseif ($egna -or -not (Get-Command git -ErrorAction SilentlyContinue)) {
        Write-Host '1/5 Hämtar Git, det tar någon minut ...'
        $sl = Invoke-RestMethod -UseBasicParsing 'https://api.github.com/repos/git-for-windows/git/releases/latest'
        $f = $sl.assets | Where-Object { $_.name -like 'PortableGit-*-64-bit.7z.exe' } | Select-Object -First 1
        if (-not $f -or "$($f.digest)" -notlike 'sha256:*') { throw 'Git gick inte att hitta' }
        $fil = Join-Path $env:TEMP 'packtown-git.exe'
        Hamta-Fil $f.browser_download_url $fil $f.digest.Substring(7)
        Start-Process $fil -ArgumentList '-y', "-o`"$hem\git`"" -Wait
        if (-not (Test-Path "$hem\git\cmd\git.exe")) { throw 'Git gick inte att packa upp' }
        Remove-Item $fil -ErrorAction SilentlyContinue
        $env:Path = "$hem\git\cmd;$env:Path"
        # Inloggningen sköts av Gits eget fönster och sparas i Windows.
        & "$hem\git\cmd\git.exe" config --system --replace-all credential.helper manager; Klara 'Git'
    } else { Write-Host '1/5 Git finns' }

    $python = if ($egna) { $null } else { Finn-Python }
    if (-not $python) {
        Write-Host '2/5 Hämtar Python ...'
        $fil = Join-Path $env:TEMP 'packtown-python.zip'
        Hamta-Fil 'https://www.python.org/ftp/python/3.13.17/python-3.13.17-amd64.zip' $fil 'B26CA4B4EE51E157836049934D2B8EABD55939BE296F3130254251B6DF96EC2F'
        Expand-Archive $fil "$hem\py" -Force; Remove-Item $fil -ErrorAction SilentlyContinue
        $python = Finn-Python
        if (-not $python) {
            $ErrorActionPreference = 'Continue'
            $ut = & "$hem\py\python.exe" -c 'import sys, venv, ensurepip; print(sys.version)' 2>&1 | ForEach-Object { "$_" }
            Write-Host "Kod $LASTEXITCODE. $($ut -join ' | ')"
            Write-Host "Windows $([Environment]::OSVersion.Version), $env:PROCESSOR_ARCHITECTURE, $((Get-ChildItem "$hem\py" -ErrorAction SilentlyContinue).Count) filer, signatur $((Get-AuthenticodeSignature "$hem\py\python.exe").Status)"
            throw 'Python gick inte att starta'
        }
    } else { Write-Host '2/5 Python finns' }

    Write-Host '3/5 Hämtar vakten ...'
    # En vakt som redan går stoppas, bara den som ligger i vår egen mapp.
    Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -like "*$repo\dator\vakt_dator.py*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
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
    $s.TargetPath = "$hem\python\Scripts\pythonw.exe"; $s.Arguments = "-E `"$repo\dator\vakt_dator.py`""; $s.WorkingDirectory = $hem; $s.Save()
    Remove-Item "$hem\vakten.txt" -ErrorAction SilentlyContinue
    Start-Process $s.TargetPath -ArgumentList $s.Arguments -WorkingDirectory $hem
    Write-Host 'Första rundan tar några minuter ...'
    $rad = $null
    for ($i = 0; $i -lt 90 -and -not $rad; $i++) { Start-Sleep 5; $rad = Get-Content "$hem\vakten.txt" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-String 'Klart|hoppades' | Select-Object -Last 1 }
    if ("$rad" -like '*Klart*') { Write-Host "KLART! Vakten är igång. $rad" -ForegroundColor Green } else { throw "Första rundan blev inte klar. $rad" }
    Write-Host "Loggen: $hem\vakten.txt    Ta bort vakten: $repo\dator\ta-bort.cmd"
} catch { Write-Host "STOPP: $_" -ForegroundColor Red; exit 1 }
