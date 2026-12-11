'use strict';
const vscode = require('vscode');

function target() {
    const editor = vscode.window.activeTextEditor;
    const folder = editor && vscode.workspace.getWorkspaceFolder(editor.document.uri);
    const relative = folder && vscode.workspace.asRelativePath(editor.document.uri, false);
    const path = relative ? relative.replace(/\\/g, '/') : '';
    if (path.startsWith('src/chapters/') && path.endsWith('.typ')) {
        return {task: 'Typst: Build chapter', detail: path};
    }
    if (path === 'src/guide.typ') {
        return {task: 'Typst: Build guide', detail: path};
    }
    return {task: 'Typst: Build thesis', detail: 'src/main.typ'};
}

function activate(context) {
    const command = 'ashiharaThesis.build';
    const item = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 102);
    item.name = 'Typst: Build';
    item.text = '$(play) Build';
    item.command = command;
    function refresh() {
        const selected = target();
        item.tooltip = selected.task + ' (' + selected.detail + ') — generate PDF only';
    }
    context.subscriptions.push(item,
        vscode.window.onDidChangeActiveTextEditor(refresh),
        vscode.commands.registerCommand(command, async () => {
            if (!vscode.workspace.isTrusted) return;
            try {
                const selected = target();
                if (!(await vscode.workspace.saveAll(false))) {
                    vscode.window.showWarningMessage('Build cancelled: save failed.');
                    return;
                }
                const current = target();
                if (current.task !== selected.task || current.detail !== selected.detail) {
                    vscode.window.showWarningMessage('Build cancelled: active build target changed while saving.');
                    return;
                }
                await vscode.commands.executeCommand('workbench.action.tasks.runTask', selected.task);
            } catch (error) {
                vscode.window.showErrorMessage(String(error));
            }
        }));
    refresh();
    item.show();
}
module.exports = { activate };
