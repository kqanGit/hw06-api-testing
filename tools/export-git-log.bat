@echo off
REM ==== Xuat git commit log ra git-commit-log.txt (HW06 §12) ====
cd /d "%~dp0.."
git log --pretty=format:"%%h %%ad %%an %%s" --date=iso > git-commit-log.txt
echo Da xuat git-commit-log.txt
