<#
.SYNOPSIS
    Emlak Avcısı Yerel Arka Plan Servisi (Windows Görev Zamanlayıcı Kurulumu).
    Bilgisayarınız açıkken saatte 1 kez sessizce `scripts/tarayici.py --mode local`
    çalıştırarak Sahibinden + Emlakjet + Hepsiemlak taraması yapar.

.EXAMPLE
    # Tek tıkla kurulum (saatte 1 kez, 08:00-23:00 sessiz arka plan)
    powershell -ExecutionPolicy Bypass -File .\scripts\windows_servis_kur.ps1

.EXAMPLE
    # Sahibinden oturum/Cloudflare çerezini tarayıcı penceresiyle 1 kez ısındır
    powershell -ExecutionPolicy Bypass -File .\scripts\windows_servis_kur.ps1 -ProfilHazirla

.EXAMPLE
    # Kurulmuş görevi hemen şimdi test çalıştır
    powershell -ExecutionPolicy Bypass -File .\scripts\windows_servis_kur.ps1 -SimdiCalistir

.EXAMPLE
    # Zamanlanmış görevi kaldır
    powershell -ExecutionPolicy Bypass -File .\scripts\windows_servis_kur.ps1 -Kaldir
#>

[CmdletBinding()]
param(
    [switch]$Kaldir,
    [switch]$SimdiCalistir,
    [switch]$ProfilHazirla,
    [int]$AralikDakika = 60,
    [string]$GorevAdi = "EmlakAvcisiYerelTarama"
)

$ErrorActionPreference = "Stop"

$ProjectDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$ScriptPath = Join-Path $ProjectDir "scripts\tarayici.py"
$LogDir = Join-Path $ProjectDir "logs"
$LogFile = Join-Path $LogDir "yerel_tarama.log"
$RunnerScript = Join-Path $ProjectDir "scripts\_yerel_gorev_calistir.ps1"

function Find-RealPython {
    # 1. Önce proje içi .venv (playwright kurulu), sonra yerel pythoncore kurulumları
    $candidates = @(
        (Join-Path $ProjectDir ".venv\Scripts\python.exe"),
        (Join-Path $env:LOCALAPPDATA "Python\pythoncore-3.14-64\python.exe"),
        (Join-Path $env:LOCALAPPDATA "Python\pythoncore-3.13-64\python.exe"),
        (Join-Path $env:LOCALAPPDATA "Python\pythoncore-3.12-64\python.exe")
    )
    $programsPy = Join-Path $env:LOCALAPPDATA "Programs\Python"
    if (Test-Path $programsPy) {
        Get-ChildItem -Path $programsPy -Directory -Filter "Python3*" -ErrorAction SilentlyContinue |
            Sort-Object Name -Descending | ForEach-Object {
                $candidates += (Join-Path $_.FullName "python.exe")
            }
    }
    foreach ($c in $candidates) {
        if ($c -and (Test-Path $c)) {
            return $c
        }
    }
    # 2. PATH içinden WindowsApps olmayan ilk python.exe
    $cmd = Get-Command python -All -ErrorAction SilentlyContinue |
        Where-Object { $_.Source -notlike "*WindowsApps*" } |
        Select-Object -First 1
    if ($cmd) {
        return $cmd.Source
    }
    throw "Geçerli bir Python 3 kurulumu bulunamadı. Lütfen Python'u kurup tekrar deneyin."
}

if ($Kaldir) {
    Unregister-ScheduledTask -TaskName $GorevAdi -Confirm:$false -ErrorAction SilentlyContinue
    if (Test-Path $RunnerScript) {
        Remove-Item $RunnerScript -Force -ErrorAction SilentlyContinue
    }
    Write-Host "[OK] '$GorevAdi' zamanlanmış görevi kaldırıldı." -ForegroundColor Green
    exit 0
}

$PythonExe = Find-RealPython
Write-Host "[BILGI] Proje Dizini : $ProjectDir" -ForegroundColor Cyan
Write-Host "[BILGI] Python Yolu  : $PythonExe" -ForegroundColor Cyan

if ($ProfilHazirla) {
    Write-Host "[BILGI] Kalıcı tarayıcı profili görünür pencerede açılıyor (.browser_profile)..." -ForegroundColor Yellow
    Write-Host "        Sahibinden doğrulaması çıkarsa tamamlayıp pencere kapanana kadar bekleyin." -ForegroundColor Yellow
    & $PythonExe $ScriptPath --mode local --headed --dry-run --portals sahibinden --city Manisa --district Salihli --max-pages 1
    exit $LASTEXITCODE
}

if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}

# Sessiz çalıştırıcı sarmalayıcı (08:00-23:00 saat kontrolü + loglama)
$runnerContent = @"
`$ErrorActionPreference = 'Continue'
`$hour = (Get-Date).Hour
if (`$hour -lt 8 -or `$hour -gt 23) {
    exit 0
}
`$ts = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
Add-Content -Path '$LogFile' -Value "`n================ [`$ts] YEREL TARAMA BASLADI ================"
Set-Location '$ProjectDir'
& '$PythonExe' '$ScriptPath' --mode local *>> '$LogFile'
`$code = `$LASTEXITCODE
Add-Content -Path '$LogFile' -Value "================ [`$(Get-Date -Format 'HH:mm:ss')] BITTI (kod=`$code) ================"
"@
Set-Content -Path $RunnerScript -Value $runnerContent -Encoding UTF8

$Action = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$RunnerScript`"" `
    -WorkingDirectory $ProjectDir

$TriggerStartup = New-ScheduledTaskTrigger -AtLogOn
$TriggerHourly = New-ScheduledTaskTrigger `
    -Once `
    -At ((Get-Date).Date.AddHours(8)) `
    -RepetitionInterval (New-TimeSpan -Minutes $AralikDakika) `
    -RepetitionDuration (New-TimeSpan -Days 3650)

$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 20)

$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

Register-ScheduledTask `
    -TaskName $GorevAdi `
    -Description "Emlak Avcısı yerel hibrit tarayıcı (Sahibinden + Emlakjet + Hepsiemlak, saatte 1 kez, sıfır AI kotası)" `
    -Action $Action `
    -Trigger @($TriggerHourly, $TriggerStartup) `
    -Settings $Settings `
    -Principal $Principal `
    -Force | Out-Null

Write-Host ""
Write-Host "[OK] '$GorevAdi' başarıyla kuruldu!" -ForegroundColor Green
Write-Host "     • Çalışma sıklığı : Her $AralikDakika dakikada bir (08:00–23:00 arası, sessiz arka plan)"
Write-Host "     • Log dosyası     : $LogFile"
Write-Host "     • Kaldırmak için  : powershell -ExecutionPolicy Bypass -File .\scripts\windows_servis_kur.ps1 -Kaldir"

if ($SimdiCalistir) {
    Start-ScheduledTask -TaskName $GorevAdi
    Write-Host "[OK] Görev şimdi arka planda tetiklendi. Çıktı için: Get-Content -Wait `"$LogFile`"" -ForegroundColor Cyan
}
