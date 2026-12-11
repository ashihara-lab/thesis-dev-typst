'use strict';
const vscode = require('vscode');

function activate(context) {
    async function run(task, chapter) {
        if (!vscode.workspace.isTrusted) {
            return;
        }
        if (chapter) {
            const editor = vscode.window.activeTextEditor;
            const folder = editor && vscode.workspace.getWorkspaceFolder(editor.document.uri);
            const relative = folder && vscode.workspace.asRelativePath(editor.document.uri, false);
            if (!relative || !relative.replace(/\\/g, '/').startsWith('src/chapters/') ||
                !relative.endsWith('.typ')) {
                vscode.window.showWarningMessage('Open a .typ file in src/chapters first.');
                return;
            }
        }
        if (!(await vscode.workspace.saveAll(false))) {
            vscode.window.showWarningMessage('Build cancelled: save failed.');
            return;
        }
        await vscode.commands.executeCommand('workbench.action.tasks.runTask', task);
    }
    for (const [id, label, task, chapter, priority] of [
        ['buildThesis', '$(play) Build thesis', 'Typst: Build thesis', false, 102],
        ['buildChapter', '$(file-pdf) Build chapter', 'Typst: Build chapter', true, 101],
    ]) {
        const command = 'ashiharaThesis.' + id;
        context.subscriptions.push(vscode.commands.registerCommand(command, async () => {
            try {
                await run(task, chapter);
            } catch (error) {
                vscode.window.showErrorMessage(String(error));
            }
        }));
        const item = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, priority);
        item.name = task;
        item.text = label;
        item.tooltip = task + ' using the locked Typst CLI';
        item.command = command;
        item.show();
        context.subscriptions.push(item);
    }
}
module.exports = { activate };
