@echo off
title Dawngate Live Coach
cd /d "%~dp0"
where node >nul 2>nul || (echo The Live Coach needs Node.js, and this computer doesn't have it. & pause & exit /b 1)
node tools\live_coach\server.mjs
if errorlevel 1 pause
