const { app, BrowserWindow, dialog, ipcMain } = require('electron');
const path = require('path');
const fs = require('fs');
const { spawn, spawnSync } = require('child_process');
let autoUpdater = null;
try {
  autoUpdater = require('electron-updater').autoUpdater;
} catch {
  autoUpdater = null;
}

let mainWindow;
let pythonProcess;
let updaterReady = false;

function getBackendRoot(isDev) {
  // In production, unpack backend files so Python can read them from disk.
  return isDev ? __dirname : path.join(process.resourcesPath, 'app.asar.unpacked');
}

function fileExists(p) {
  try {
    return !!p && fs.existsSync(p);
  } catch {
    return false;
  }
}

function findPythonExecutable() {
  // Allow explicit override for troubleshooting.
  const explicit = process.env.CM_PYTHON || process.env.PYTHON;
  if (fileExists(explicit)) return explicit;

  // Prefer PATH if available.
  try {
    const res = spawnSync('where', ['python'], { encoding: 'utf8' });
    if (res.status === 0 && res.stdout) {
      const first = res.stdout
        .split(/\r?\n/)
        .map((s) => s.trim())
        .filter(Boolean)[0];
      // Avoid Microsoft Store stub.
      if (fileExists(first) && !/\\WindowsApps\\python\.exe$/i.test(first)) return first;
    }
  } catch {
    // ignore
  }

  // Common Windows install locations.
  const candidates = [];
  for (const v of [314, 313, 312, 311, 310, 39, 38]) {
    candidates.push(`C:\\Python${v}\\python.exe`);
  }
  const local = process.env.LOCALAPPDATA;
  if (local) {
    for (const v of [314, 313, 312, 311, 310]) {
      candidates.push(path.join(local, 'Programs', 'Python', `Python${v}`, 'python.exe'));
    }
  }

  for (const c of candidates) {
    if (fileExists(c)) return c;
  }

  return null;
}

function createWindow() {
  const isDev = !app.isPackaged;
  const preload = path.join(__dirname, 'preload.js');

  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    title: 'Cartier&Miller',
    webPreferences: {
      preload,
      nodeIntegration: false,
      contextIsolation: true,
      sandbox: true,
    },
  });

  if (isDev) {
    if (process.env.ELECTRON_DEVTOOLS === '1') mainWindow.webContents.openDevTools();
    mainWindow.loadURL('http://localhost:5173');
  } else {
    mainWindow.loadFile(path.join(__dirname, 'frontend/dist/index.html'));
  }

  mainWindow.on('closed', function () {
    mainWindow = null;
  });
}

function sendUpdaterStatus(payload) {
  if (!mainWindow || !mainWindow.webContents) return;
  mainWindow.webContents.send('updater:status', payload);
}

function setupUpdater() {
  if (!app.isPackaged || !autoUpdater || updaterReady) return;
  updaterReady = true;
  autoUpdater.autoDownload = true;
  autoUpdater.autoInstallOnAppQuit = true;

  const feedURL = process.env.CM_UPDATE_URL;
  if (feedURL) {
    try {
      autoUpdater.setFeedURL({ provider: 'generic', url: feedURL });
    } catch (e) {
      sendUpdaterStatus({ type: 'error', message: `setFeedURL failed: ${String(e)}` });
    }
  }

  autoUpdater.on('checking-for-update', () => sendUpdaterStatus({ type: 'checking' }));
  autoUpdater.on('update-available', (info) => sendUpdaterStatus({ type: 'update-available', info }));
  autoUpdater.on('update-not-available', (info) => sendUpdaterStatus({ type: 'update-not-available', info }));
  autoUpdater.on('error', (err) => sendUpdaterStatus({ type: 'error', message: err ? err.message : 'unknown' }));
  autoUpdater.on('download-progress', (p) => sendUpdaterStatus({ type: 'download-progress', percent: p.percent || 0 }));
  autoUpdater.on('update-downloaded', (info) => sendUpdaterStatus({ type: 'update-downloaded', info }));

  // Auto check on startup in packaged mode.
  autoUpdater.checkForUpdates().catch((err) => {
    sendUpdaterStatus({ type: 'error', message: err ? err.message : 'check failed' });
  });
}

ipcMain.handle('updater:check', async () => {
  if (!app.isPackaged || !autoUpdater) {
    return { ok: false, message: 'updater not available in dev mode' };
  }
  try {
    setupUpdater();
    await autoUpdater.checkForUpdates();
    return { ok: true };
  } catch (e) {
    return { ok: false, message: String(e) };
  }
});

ipcMain.handle('updater:quit-and-install', async () => {
  if (!app.isPackaged || !autoUpdater) {
    return { ok: false, message: 'updater not available' };
  }
  try {
    autoUpdater.quitAndInstall();
    return { ok: true };
  } catch (e) {
    return { ok: false, message: String(e) };
  }
});

function startBackend() {
  const isDev = !app.isPackaged;
  const backendRoot = getBackendRoot(isDev);
  const dataDir = path.join(app.getPath('userData'), 'backend');
  try {
    fs.mkdirSync(dataDir, { recursive: true });
  } catch {
    // ignore
  }

  let backendLabel = 'backend';

  if (isDev) {
    const backendScript = path.join(backendRoot, 'run.py');
    const pythonExe = findPythonExecutable();
    if (!pythonExe) {
      dialog.showErrorBox(
        'Python Not Found',
        'Dev mode needs Python to start the backend, but python.exe was not found.\n\n' +
          'Fix:\n' +
          '1) Install Python 3.10+ and check \"Add to PATH\"\n' +
          '2) Or set environment variable CM_PYTHON to your python.exe path\n' +
          '   Example: CM_PYTHON=C:\\\\Python314\\\\python.exe'
      );
      return false;
    }
    if (!fileExists(backendScript)) {
      dialog.showErrorBox('Backend Missing', `Backend entry script not found: ${backendScript}`);
      return false;
    }
    backendLabel = pythonExe;
    pythonProcess = spawn(pythonExe, [backendScript], {
      cwd: backendRoot,
      windowsHide: true,
      env: { ...process.env, PYTHONUNBUFFERED: '1', CM_DATA_DIR: dataDir },
    });
  } else {
    const exe = path.join(process.resourcesPath, 'app.asar.unpacked', 'backend-dist', 'backend', 'backend.exe');
    if (!fileExists(exe)) {
      dialog.showErrorBox(
        'Backend Missing',
        `Bundled backend executable not found:\n${exe}\n\nRebuild the installer.`
      );
      return false;
    }
    backendLabel = exe;
    pythonProcess = spawn(exe, [], {
      cwd: path.dirname(exe),
      windowsHide: true,
      env: { ...process.env, CM_DATA_DIR: dataDir },
    });
  }

  pythonProcess.on('error', (err) => {
    dialog.showErrorBox(
      'Backend Start Failed',
      `spawn ${backendLabel} failed:\n${err && err.message ? err.message : String(err)}`
    );
    app.quit();
  });

  // Keep logs in dev; in production consider writing to a file under app.getPath('userData').
  pythonProcess.stdout.on('data', (data) => console.log(`Backend: ${data}`));
  pythonProcess.stderr.on('data', (data) => console.error(`Backend Error: ${data}`));
  return true;
}

app.on('ready', () => {
  const started = startBackend();
  if (!started) {
    app.quit();
    return;
  }
  createWindow();
  setupUpdater();
});

app.on('window-all-closed', function () {
  if (process.platform !== 'darwin') {
    if (pythonProcess) pythonProcess.kill();
    app.quit();
  }
});

app.on('activate', function () {
  if (mainWindow === null) createWindow();
});
