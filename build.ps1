$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
python -m PyInstaller --windowed --onedir --name 题问 --add-data "mobile.html;." --add-data "ocr.ps1;." --collect-submodules reportlab.graphics.barcode --collect-all pypdfium2 --collect-all pypdfium2_raw --collect-data latex2mathml --copy-metadata latex2mathml desk.py
if ($LASTEXITCODE -ne 0) { throw "Build failed" }
Copy-Item -LiteralPath '题问新手图解.pdf','使用说明.txt' -Destination 'dist/题问' -Force
