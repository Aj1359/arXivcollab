import subprocess
import re
import os

miktex_bin = r'C:\Users\ranik\AppData\Local\Programs\MiKTeX\miktex\bin\x64'
pdflatex = os.path.join(miktex_bin, 'pdflatex.exe')
mpm = os.path.join(miktex_bin, 'mpm.exe')

for i in range(20):
    print(f'Attempt {i+1}...')
    result = subprocess.run([pdflatex, '-interaction=nonstopmode', 'Comprehensive_ArXiv_Report.tex'], capture_output=True, text=True)
    if result.returncode == 0:
        print('SUCCESS! PDF generated.')
        break
    else:
        with open('Comprehensive_ArXiv_Report.log', 'r', encoding='utf-8', errors='ignore') as log_f:
            log_content = log_f.read()
        
        match = re.search(r"! LaTeX Error: File `(.+?)\.(sty|cls)' not found", log_content)
        if not match:
            print('Failed on unknown error:')
            print(log_content[-1000:])
            break
            
        missing_pkg = match.group(1)
        print(f'Installing {missing_pkg}...')
        # Install directly
        subprocess.run([mpm, '--install=' + missing_pkg])
        
        # also try installing oberdiek bundle if it's one of these standard ones
        standard_oberdiek = ['infwarerr', 'ltxcmds', 'pdfescape', 'kvsetkeys', 'kvdefinekeys', 'hytex', 'etexcmds', 'pdftexcmds']
        if missing_pkg in standard_oberdiek:
             subprocess.run([mpm, '--install=oberdiek'])
