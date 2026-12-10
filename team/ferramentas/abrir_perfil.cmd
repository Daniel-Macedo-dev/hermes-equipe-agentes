@echo off
rem Lancador comum de perfil Hermes dentro de uma aba do Orca (proposta M9 r5; entra em equipe/ferramentas/ por commit do coordenador).
rem Uso: abrir_perfil.cmd <perfil> <board|""> [ate 7 args do hermes]
rem   ex.: abrir_perfil.cmd lider-projeto-a projeto-a chat -c "Lider - Project A" --create-if-missing
rem Igual a apps\orca\hermes-orca.cmd (hermes.exe + ORCA_HERMES_*), com -p parametrizado e board opcional.
rem Nao le nem grava credenciais; nao altera config; so exporta variaveis do proprio processo (setlocal).
setlocal
if "%~1"=="" (echo uso: abrir_perfil.cmd ^<perfil^> ^<board^|""^> [args do hermes] & exit /b 2)
set "HERMES_HOME=%LOCALAPPDATA%\hermes"
rem: com o Orca aberto pelo launcher isolado o LOCALAPPDATA aponta para apps\orca\home; usar o HERMES_HOME real, como o hermes-orca.cmd.
if not exist "%HERMES_HOME%\hermes-agent\.hermes\bin\hermes.exe" set "HERMES_HOME=<HERMES_HOME>"
set "ORCA_HERMES_PANE=%ORCA_PANE_KEY%"
set "ORCA_HERMES_TAB=%ORCA_TAB_ID%"
set "ORCA_HERMES_WORKTREE=%ORCA_WORKTREE_ID%"
set "HERMES_KANBAN_BOARD=%~2"
if not defined HERMES_EXE set "HERMES_EXE=%HERMES_HOME%\hermes-agent\.hermes\bin\hermes.exe"
"%HERMES_EXE%" -p %1 %3 %4 %5 %6 %7 %8 %9
