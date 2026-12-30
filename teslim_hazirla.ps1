# Raporu PDF'e cevirir ve ALMS icin iki uyeye ayri ZIP hazirlar (teslim/ klasoru).
# Kullanim:  .\teslim_hazirla.ps1 -Video "https://youtu.be/..."
# -Video verilirse baglanti raporun kapagina ve README'ye yazilir. Videonun .mp4 dosyasi
# reports\YusufAkilli_23040301062_PhishGuard_FET445_Presentation.mp4 adiyla durmalidir.
param([string]$Video)
$ErrorActionPreference = 'Stop'
$kok = $PSScriptRoot
$utf8 = New-Object Text.UTF8Encoding $false
$html = Join-Path $kok 'reports\rapor_kaynak.html'
$on = 'YusufAkilli_23040301062_PhishGuard_FET445'
$pdf = Join-Path $kok "reports\${on}_ProjectReport.pdf"

if ($Video) {
    if ($Video -notmatch '^https://(www\.)?(youtube\.com|youtu\.be)/\S+$') { throw 'YouTube baglantisi https://youtu.be/... ya da https://www.youtube.com/... biciminde olmali.' }
    foreach ($f in $html, (Join-Path $kok 'README.md')) {
        $t = [IO.File]::ReadAllText($f, $utf8)
        $i = $t.IndexOf('<!--VIDEO-->') + 12; $j = $t.IndexOf('<!--/VIDEO-->')
        if ($i -lt 12 -or $j -lt $i) { throw "$f icinde VIDEO isareti yok." }
        $yeni = $Video; if ($f -eq $html) { $yeni = $Video.Replace('&', '&amp;') }
        [IO.File]::WriteAllText($f, $t.Substring(0, $i) + $yeni + $t.Substring($j), $utf8)
    }
}

# --- PDF: Edge/Chrome DevTools uzerinden ---
$tarayici = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $tarayici) { throw 'Edge ya da Chrome bulunamadi.' }
$profil = Join-Path $env:TEMP ("phishguard_pdf_" + [guid]::NewGuid().ToString('N'))
$kapi = 9300 + (Get-Random -Maximum 500)
$adres = ([Uri]$html).AbsoluteUri
$surec = Start-Process $tarayici -PassThru -WindowStyle Hidden -ArgumentList '--headless', '--disable-gpu', '--no-first-run', "--remote-debugging-port=$kapi", "--user-data-dir=`"$profil`"", 'about:blank'
$ws = New-Object Net.WebSockets.ClientWebSocket
$yok = [Threading.CancellationToken]::None
$script:no = 0
function Invoke-Cdp($metot, $param) {
    $script:no++
    $b = $utf8.GetBytes((@{ id = $script:no; method = $metot; params = $param } | ConvertTo-Json -Depth 6 -Compress))
    $ws.SendAsync((New-Object 'ArraySegment[byte]' (, $b)), 'Text', $true, $yok).Wait()
    $tampon = New-Object byte[] 1048576
    while ($true) {
        $ms = New-Object IO.MemoryStream
        do {
            $r = $ws.ReceiveAsync((New-Object 'ArraySegment[byte]' (, $tampon)), $yok).Result
            $ms.Write($tampon, 0, $r.Count)
        } until ($r.EndOfMessage)
        $m = $utf8.GetString($ms.ToArray())
        if ($m -match "^\{`"id`":$($script:no)[,}]") { return $m }
    }
}
try {
    $hedef = $null
    foreach ($d in 1..40) {
        try { $hedef = (Invoke-RestMethod "http://127.0.0.1:$kapi/json" -TimeoutSec 2) | Where-Object { $_.type -eq 'page' } | Select-Object -First 1; if ($hedef) { break } } catch {}
        Start-Sleep -Milliseconds 250
    }
    if (-not $hedef) { throw 'Tarayici baslamadi.' }
    $ws.ConnectAsync([Uri]$hedef.webSocketDebuggerUrl, $yok).Wait()
    [void](Invoke-Cdp 'Page.navigate' @{ url = $adres })
    foreach ($d in 1..60) {
        Start-Sleep -Milliseconds 250
        $h = Invoke-Cdp 'Runtime.evaluate' @{ expression = "location.protocol === 'file:' && document.readyState === 'complete' && [...document.images].every(i => i.complete && i.naturalWidth > 0)" }
        if ($h -match '"value":true') { break }
    }
    if ($h -notmatch '"value":true') { throw 'Rapor ya da sekilleri yuklenemedi.' }
    # Ustbilgi ve sayfa numarasi rapor_kaynak.html icindeki @page kuralindan gelir
    $y = Invoke-Cdp 'Page.printToPDF' @{ printBackground = $true; preferCSSPageSize = $true }
    $bas = $y.IndexOf('"data":"') + 8
    if ($bas -lt 8) { throw "PDF olusturulamadi: $($y.Substring(0, [Math]::Min(300, $y.Length)))" }
    [IO.File]::WriteAllBytes($pdf, [Convert]::FromBase64String($y.Substring($bas, $y.IndexOf('"', $bas) - $bas)))
    try { [void](Invoke-Cdp 'Browser.close' @{}) } catch {}
} finally {
    $ws.Dispose()
    if (-not $surec.WaitForExit(5000)) { Stop-Process -Id $surec.Id -Force -Confirm:$false }
    Start-Sleep -Milliseconds 500
    if ($profil -like "$env:TEMP\phishguard_pdf_*") { Remove-Item $profil -Recurse -Force -Confirm:$false -ErrorAction SilentlyContinue }
}
$pdfNehir = $pdf.Replace($on, 'NehirSevil_23040301072_PhishGuard_FET445')
Copy-Item -LiteralPath $pdf $pdfNehir -Force   # ortak rapor, Nehir'in teslim adiyla
Write-Output "PDF: $pdf"
Write-Output "PDF: $pdfNehir"

# --- ALMS ZIP'leri: rapor ve video, teslim eden uyenin adiyla ---
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
$cikis = Join-Path $kok 'teslim'
New-Item -ItemType Directory -Force $cikis | Out-Null
$haric = '^(\.venv|\.git|\.claude|\.ipynb_checkpoints|teslim|data|results\\oof)(\\|$)|__pycache__|\.ipynb_checkpoints|_olasilik\.csv$'
$dosyalar = Get-ChildItem $kok -Recurse -File -Force | ForEach-Object {
    $yol = $_.FullName.Substring($kok.Length + 1); if ($yol -notmatch $haric) { $yol } }
foreach ($uye in 'YusufAkilli_23040301062', 'NehirSevil_23040301072') {
    $zip = Join-Path $cikis "${uye}_PhishGuard_FET445.zip"
    if (Test-Path $zip) { Remove-Item $zip -Confirm:$false }
    $z = [IO.Compression.ZipFile]::Open($zip, 'Create')
    try {
        foreach ($yol in $dosyalar) {
            $ad = $yol.Replace('\', '/')
            if ($ad -match '_ProjectReport\.pdf$' -and $ad -notmatch $uye) { continue }
            if ($ad -match '_Presentation\.mp4$') { $ad = $ad.Replace('YusufAkilli_23040301062', $uye) }
            [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($z, (Join-Path $kok $yol), "PhishGuard/$ad")
        }
    } finally { $z.Dispose() }
    Write-Output ("ZIP: {0} ({1:N1} MB)" -f $zip, ((Get-Item $zip).Length / 1MB))
}
# --- GitHub'a tarayicidan yuklenecek kopya (web yuklemesi dosya basina 25 MB ve tek seferde 100 dosya kabul eder) ---
$gh = Join-Path $cikis 'github'
foreach ($yol in $dosyalar) {
    if ($yol -match 'konusma_metni') { continue }   # konusma metni GitHub'a konmaz
    if ((Get-Item -LiteralPath (Join-Path $kok $yol) -Force).Length -gt 25MB) { Write-Warning "$yol 25 MB'tan buyuk; GitHub'a git ile gonderilmeli."; continue }
    $hedefDosya = Join-Path $gh $yol
    New-Item -ItemType Directory -Force (Split-Path $hedefDosya) | Out-Null
    Copy-Item -LiteralPath (Join-Path $kok $yol) $hedefDosya -Force
}
Write-Output "GitHub: $gh ($(@(Get-ChildItem $gh -Recurse -File -Force).Count) dosya)"
if (-not ($dosyalar -match '_Presentation\.mp4$')) { Write-Output 'Not: ZIP''lerde .mp4 yok; video raporda YouTube baglantisi olarak veriliyor.' }
if ([IO.File]::ReadAllText($html, $utf8) -match '<!--VIDEO-->\[') { Write-Warning 'Raporun kapaginda YouTube baglantisi henuz yok.' }
