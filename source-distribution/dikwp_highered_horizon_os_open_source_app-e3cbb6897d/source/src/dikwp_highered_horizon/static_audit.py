from __future__ import annotations
from pathlib import Path
import re

FORBIDDEN = [
    r'\brequests\b', r'\burllib\b', r'\bsubprocess\b', r'os\.system', r'eval\(', r'exec\(',
    r'selenium', r'playwright', r'pyautogui', r'keyring', r'password\s*=', r'socket\.'
]

def static_audit(root: Path):
    findings=[]
    for path in root.rglob('*.py'):
        if path.name == 'static_audit.py':
            continue
        text=path.read_text(encoding='utf-8', errors='ignore')
        for pat in FORBIDDEN:
            if re.search(pat, text, re.I):
                findings.append({'file':str(path), 'pattern':pat})
    return {'pass': len(findings)==0, 'finding_count': len(findings), 'findings': findings, 'policy':'No network imports, subprocess, dynamic execution, credential capture, punitive educational automation, or hidden telemetry in offline core.'}
