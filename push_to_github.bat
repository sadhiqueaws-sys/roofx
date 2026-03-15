@echo off
echo 🚀 Push RoofX Construction to GitHub
echo ====================================
echo.
echo First, create a repository on GitHub named "roofx"
echo sadhiqueaws-sys
echo.
echo Step 1: Add GitHub repository 
git remote add origin https://github.com/sadhiqueaws-sys/roofx.git
echo.
echo Step 2: Set main branch
git branch -M main
echo.
echo Step 3: Push to GitHub
git push -u origin main
echo.
echo ✅ Your code will be on GitHub!
echo Visit: https://github.com/sadhiqueaws-sys/roofx.git
echo.
pause
