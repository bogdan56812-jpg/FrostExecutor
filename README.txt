FROST EXECUTOR — GitHub Actions build package

This package builds FrostExecutor.exe on GitHub's Windows runner.
You do NOT need to install Python on your own PC.

STEPS
1. Sign in to GitHub and create a new repository.
2. Choose a repository name, e.g. FrostExecutor. Public or private is fine.
3. Upload the contents of this ZIP to the repository (not the ZIP file itself).
   Make sure main.py is at the repository root and .github/workflows/build.yml exists.
4. Open the repository's Actions tab.
5. Select "Build FrostExecutor" and click "Run workflow".
   Alternatively, pushing/committing to the main branch starts a build automatically.
6. When the run finishes successfully, open that run and find the Artifacts section.
7. Download "FrostExecutor-Windows", unzip it, and run FrostExecutor.exe.

If GitHub asks you to enable Actions, enable them for the repository.

NOTE
This is a Lua text editor/workbench with tabs, syntax highlighting, file open/save,
and a console. It does not inject into Roblox, bypass anti-cheat, or execute code
inside Roblox. Use Roblox Studio's own test environment for game testing.
