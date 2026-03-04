const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('cm', {
  checkForUpdates: async () => ipcRenderer.invoke('updater:check'),
  quitAndInstallUpdate: async () => ipcRenderer.invoke('updater:quit-and-install'),
  onUpdaterStatus: (handler) => {
    if (typeof handler !== 'function') return () => {};
    const listener = (_event, payload) => handler(payload);
    ipcRenderer.on('updater:status', listener);
    return () => ipcRenderer.removeListener('updater:status', listener);
  },
});
