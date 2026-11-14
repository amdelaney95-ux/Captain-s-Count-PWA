@echo off
REM One-time setup: connects this folder to its GitHub repository, uploads it and turns on GitHub Pages.
REM build-pwa.bat (in the captains-count project folder) runs this for you the first time.
setlocal
cd /d "%~dp0"
where git >nul 2>nul || (echo Git is not installed. Install "Git for Windows" from git-scm.com. & pause & exit /b 1)

set "OWNER=amdelaney95-ux"
set "NAME=Captains-Count"
set "REPO=https://github.com/%OWNER%/%NAME%.git"
echo This uploads the folder to %REPO%
set "OTHER="
set /p "OTHER=Press Enter to use that, or paste a different repository address: "
if defined OTHER set "REPO=%OTHER%"

if not exist ".git" (
  git init -q -b main || goto :error
  git -c core.safecrlf=false add -A || goto :error
  git -c user.name="Austin" -c user.email="amdelaney95@gmail.com" commit -q -m "Captain's Count for the web: first version" || goto :error
)
git branch -M main
git remote remove origin >nul 2>nul
git remote add origin "%REPO%" || goto :error

REM With the GitHub CLI (gh) installed and signed in, create the public repo automatically.
set "AUTO="
where gh >nul 2>nul && gh auth status >nul 2>nul && set "AUTO=1"
if defined AUTO if not defined OTHER (
  echo Creating the public repository %OWNER%/%NAME% on GitHub...
  gh repo view %OWNER%/%NAME% >nul 2>nul || gh repo create %OWNER%/%NAME% --public --description "Captain's Count, the counting game, for the computer" || goto :error
)
if not defined AUTO (
  echo.
  echo First, create an EMPTY public repository on GitHub named %NAME%
  echo ^(no README, no .gitignore, no license; this folder already has them^).
  echo Opening the "new repository" page in your browser...
  start "" "https://github.com/new?name=%NAME%&visibility=public"
  echo When it's created, come back here.
  pause
)

echo Uploading (a few MB; Git may open a browser window to sign in to GitHub)...
git push -u origin main || goto :error

echo.
if defined AUTO if not defined OTHER (
  echo Turning on GitHub Pages...
  gh api -X POST "repos/%OWNER%/%NAME%/pages" -f "source[branch]=main" -f "source[path]=/" >nul 2>nul && (
    echo Done. The game will be at https://%OWNER%.github.io/%NAME%/ in a minute or two.
    pause
    exit /b 0
  )
)
echo Uploaded. Last step: turn on GitHub Pages in the page that opens now:
echo   Source: Deploy from a branch, branch main, folder / (root), then Save.
echo The game will be at https://%OWNER%.github.io/%NAME%/ a minute or two later.
set "PAGES=%REPO:.git=%/settings/pages"
start "" "%PAGES%"
pause
exit /b 0
:error
echo Something went wrong - see the messages above. Nothing is lost; you can run this again.
pause
exit /b 1
