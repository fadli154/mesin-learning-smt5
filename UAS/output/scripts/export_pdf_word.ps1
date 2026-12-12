# Ekspor Artikel_Ilmiah_UAS_Final.docx ke PDF dengan Microsoft Word (Windows) dan cetak jumlah halaman.
$docx = (Resolve-Path "$PSScriptRoot\..\manuscript\Artikel_Ilmiah_UAS_Final.docx").Path
$pdf  = $docx -replace '\.docx$', '.pdf'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($docx, $false, $true)
    "Jumlah halaman: $($doc.ComputeStatistics(2))"
    $doc.ExportAsFixedFormat($pdf, 17)   # 17 = wdExportFormatPDF
    $doc.Close($false)
} finally { $word.Quit() }
"PDF: $pdf"
