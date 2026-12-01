@echo off
REM WEBSITE-ONE-1 - publishes the website (this whole folder, as GitHub Pages had it) to Firebase Hosting, site platata-web,
REM project platata-app. Only touches that one Hosting site: never functions, never Firestore, never the partner portal.
REM One time first:  firebase hosting:sites:create platata-web --project platata-app
cd /d "%~dp0.."
call firebase deploy --only hosting:platata-web --project platata-app --non-interactive
echo DEPLOY_EXIT=%ERRORLEVEL%
pause
