# Instala o RAIO no Windows 10 ou 11 (64 bits). Dê dois cliques em instalar.bat, ou: instalar.bat [-Blender "C:\...\blender.exe"] [-Desinstalar]
# Não precisa de administrador nem de placa de vídeo. Rodar de novo só completa o que falta.
param([string]$Blender = $env:RAIO_BLENDER, [string]$Pasta = "$env:LOCALAPPDATA\RAIO", [switch]$Desinstalar)
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol = 'Tls12'
function Diz($x) { Write-Host "RAIO | $x" }
function Erro($x) { Write-Host "RAIO | ERRO: $x" -ForegroundColor Red; exit 1 }
$A = Split-Path -Parent $MyInvocation.MyCommand.Path; $L = "$Pasta\lib"; $T = "$Pasta\baixando"; $Cmd = "$Pasta\raio.bat"
function Caminho($tira) {
  $p = @(([Environment]::GetEnvironmentVariable('Path', 'User') -split ';') | Where-Object { $_ -and $_ -ne $Pasta }); if (-not $tira) { $p += $Pasta }
  [Environment]::SetEnvironmentVariable('Path', ($p -join ';'), 'User')
}
if ($Desinstalar) {
  if (-not (Test-Path "$Pasta\raio.txt")) { Erro "não achei o RAIO em $Pasta" }
  foreach ($x in 'bin', 'lib', 'blender', 'baixando') { if (Test-Path "$Pasta\$x") { Remove-Item -Recurse -Force "$Pasta\$x" } }
  foreach ($x in 'raio.py', 'cena_teste.py', 'raio.txt', 'raio.bat', 'instalar.ps1', 'instalar.bat') { if (Test-Path "$Pasta\$x") { Remove-Item -Force "$Pasta\$x" } }
  Caminho $true; Diz 'desinstalado'; exit 0
}
if (-not [Environment]::Is64BitOperatingSystem) { Erro 'precisa do Windows de 64 bits' }
if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') { Erro 'ainda não funciona em processador ARM' }
foreach ($x in 'bin', 'lib', 'baixando') { New-Item -ItemType Directory -Force "$Pasta\$x" | Out-Null }
function Pega($url, $nome, $sha) {
  $f = "$T\$nome"; if ((Test-Path $f) -and ((Get-FileHash $f -Algorithm SHA256).Hash -eq $sha)) { return $f }
  Diz "baixando $nome"
  for ($k = 1; $k -le 3; $k++) { try { Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $f; break } catch { if ($k -eq 3) { Erro "não consegui baixar $url" }; Start-Sleep 2 } }
  if ((Get-FileHash $f -Algorithm SHA256).Hash -ne $sha) { Remove-Item $f; Erro "o arquivo $nome veio diferente do oficial; tente de novo" }
  return $f
}
$G = 'https://github.com/RenderKit'
if (-not (Test-Path "$L\ok-4.4.0-2.3.0.txt")) {
  $e = Pega "$G/embree/releases/download/v4.4.0/embree-4.4.0.x64.windows.zip" 'embree.zip' 'd951e5e6bd295c54cdd66be9cdb44a4e8c42fb38a99f94f79305e48765fc3454'
  $o = Pega "$G/oidn/releases/download/v2.3.0/oidn-2.3.0.x64.windows.zip" 'oidn.zip' '272781c9398eec7aeef9cd1be5b5aad7bb3debfc574308ce930b8e55ee51effd'
  Expand-Archive -Force $e "$T\e"; Expand-Archive -Force $o "$T\o"
  $q = Get-ChildItem -Recurse "$T\e", "$T\o" -Include 'embree4.dll', 'OpenImageDenoise.dll', 'OpenImageDenoise_core.dll', 'OpenImageDenoise_device_cpu.dll', 'tbb12.dll'
  foreach ($x in $q) { Copy-Item -Force $x.FullName $L }
  foreach ($x in 'embree4.dll', 'OpenImageDenoise.dll', 'OpenImageDenoise_core.dll', 'OpenImageDenoise_device_cpu.dll', 'tbb12.dll') { if (-not (Test-Path "$L\$x")) { Erro "faltou a biblioteca $x" } }
  foreach ($d in 'e', 'o') { $li = Get-ChildItem -Recurse "$T\$d" -Filter 'LICENSE*' | Select-Object -First 1; if ($li) { Copy-Item $li.FullName "$L\$(if ($d -eq 'e') { 'embree' } else { 'oidn' })-LICENSE.txt" } }
  Set-Content "$L\ok-4.4.0-2.3.0.txt" 'ok'; Remove-Item -Recurse -Force "$T\e", "$T\o", $e, $o
}
if ($A -ne $Pasta) { Copy-Item -Force "$A\bin\raio-avx2.exe" "$Pasta\bin\"; foreach ($x in 'raio.py', 'cena_teste.py', 'instalar.ps1', 'instalar.bat') { Copy-Item -Force "$A\$x" $Pasta } }
function Serve($x) { try { $v = (& $x --version 2>$null | Select-Object -First 1); if ($v -match 'Blender (\d+)\.(\d+)') { return ([int]$Matches[1] -gt 4) -or (([int]$Matches[1] -eq 4) -and ([int]$Matches[2] -ge 2)) } } catch { }; return $false }
if ($Blender) { if (-not (Serve $Blender)) { Erro "$Blender não abriu ou é mais velho que o Blender 4.2" } }
else {
  $c = @("$Pasta\blender\blender.exe"); $c += @(Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | ForEach-Object { $_.FullName }); $k = Get-Command blender.exe -ErrorAction SilentlyContinue; if ($k) { $c += $k.Source }
  foreach ($x in $c) { if ((Test-Path $x) -and (Serve $x)) { $Blender = $x; break } }
}
if (-not $Blender) {
  Diz 'não achei o Blender 4.2 ou mais novo; vou baixar o oficial (380 MB)'
  $z = Pega 'https://download.blender.org/release/Blender4.2/blender-4.2.3-windows-x64.zip' 'blender.zip' '7f8be9b1dc904e7689b3112659791c29cc9ed9d46ce57c4ea5b31a0621489b3a'
  Expand-Archive -Force $z "$T\b"; if (Test-Path "$Pasta\blender") { Remove-Item -Recurse -Force "$Pasta\blender" }; Move-Item (Get-ChildItem "$T\b" -Directory | Select-Object -First 1).FullName "$Pasta\blender"; Remove-Item -Recurse -Force "$T\b", $z; $Blender = "$Pasta\blender\blender.exe"
  if (-not (Serve $Blender)) { Erro 'o Blender não abriu' }
}
$b = @('@echo off', 'rem RAIO: raio cena.blend [opcoes]   (raio --ajuda)', 'setlocal', 'chcp 65001 >nul', "set `"B=$Blender`"", 'if defined RAIO_BLENDER set "B=%RAIO_BLENDER%"', 'if "%~1"=="" goto ajuda', 'set "P=%~1"', 'if "%P:~0,2%"=="--" goto semcena', 'if not exist "%~1" (echo RAIO ^| ERRO: nao achei o arquivo %~1& exit /b 2)',
  '"%B%" -b "%~f1" --python-exit-code 3 --python "%~dp0raio.py" -- %2 %3 %4 %5 %6 %7 %8 %9', 'exit /b %errorlevel%', ':ajuda', '"%B%" -b --python "%~dp0raio.py" -- --ajuda', 'exit /b 0', ':semcena', '"%B%" -b --python-exit-code 3 --python "%~dp0raio.py" -- %*', 'exit /b %errorlevel%')
[IO.File]::WriteAllLines($Cmd, $b, (New-Object Text.UTF8Encoding $false)); Set-Content "$Pasta\raio.txt" $Blender -Encoding UTF8; Caminho $false; if (Test-Path $T) { Remove-Item -Recurse -Force $T }
Diz 'conferindo com uma cena de prova...'; $X = Join-Path $env:TEMP ('raio_' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $X | Out-Null
$ErrorActionPreference = 'Continue'; & $Cmd --teste --rascunho --quadros 1-2 --sem-video --saida $X *> "$X\log.txt"
if (Test-Path "$X\rascunho\f00002.jpg") { (Select-String -Path "$X\log.txt" -Pattern 's cada' | Select-Object -Last 1).Line; Remove-Item -Recurse -Force $X } else { Get-Content "$X\log.txt" -Tail 15; Erro "a cena de prova falhou (registro em $X\log.txt)" }
Diz 'PRONTO. Abra um terminal novo e use:  raio cena.blend'
