'use strict';
// Maintainer test only: Node's built-in runner and a narrow VS Code API mock.
const assert = require('node:assert/strict');
const { test } = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../tools/build-buttons/extension.js'), 'utf8');

function fixture({trusted = true, relative = 'src/chapters/01-introduction.typ',
                  save = true, dispatchError = false} = {}) {
    const calls = [], items = [], handlers = new Map();
    const disposable = () => ({dispose() {}});
    const api = {
        StatusBarAlignment: {Left: 1},
        workspace: {
            isTrusted: trusted,
            getWorkspaceFolder: () => relative ? {} : undefined,
            asRelativePath: () => relative,
            saveAll: async (includeUntitled) => { calls.push(['save', includeUntitled]); return save; },
        },
        window: {
            activeTextEditor: {document: {uri: {}}},
            showWarningMessage: (message) => calls.push(['warning', message]),
            showErrorMessage: (message) => calls.push(['error', message]),
            createStatusBarItem: (alignment, priority) => {
                const item = {...disposable(), alignment, priority, shown: false,
                              show() {this.shown = true;}};
                items.push(item);
                return item;
            },
        },
        commands: {
            registerCommand(id, handler) { handlers.set(id, handler); return disposable(); },
            async executeCommand(...args) {
                calls.push(['command', ...args]);
                if (dispatchError) throw new Error('dispatch failure');
            },
        },
    };
    const module = {exports: {}};
    vm.runInNewContext(source, {module, require(id) {
        assert.equal(id, 'vscode');
        return api;
    }});
    const context = {subscriptions: []};
    module.exports.activate(context);
    return {items, calls, context, invoke: (id) => handlers.get('ashiharaThesis.' + id)()};
}

test('two visible buttons invoke existing canonical tasks after saving', async () => {
    const f = fixture();
    assert.deepEqual(f.items.map(i => [i.text, i.command, i.shown]), [
        ['$(play) Build thesis', 'ashiharaThesis.buildThesis', true],
        ['$(file-pdf) Build chapter', 'ashiharaThesis.buildChapter', true],
    ]);
    assert.equal(f.context.subscriptions.length, 4);
    await f.invoke('buildThesis');
    await f.invoke('buildChapter');
    assert.deepEqual(f.calls, [
        ['save', false], ['command', 'workbench.action.tasks.runTask', 'Typst: Build thesis'],
        ['save', false], ['command', 'workbench.action.tasks.runTask', 'Typst: Build chapter'],
    ]);
});

test('Windows-style chapter paths work', async () => {
    const f = fixture({relative: 'src\\chapters\\02-theory.typ'});
    await f.invoke('buildChapter');
    assert.equal(f.calls[1][2], 'Typst: Build chapter');
});

test('non-chapter documents do not dispatch a chapter build', async () => {
    for (const relative of ['', 'src/main.typ', 'src/chapters/notes.md']) {
        const f = fixture({relative});
        await f.invoke('buildChapter');
        assert.equal(f.calls.length, 1);
        assert.equal(f.calls[0][0], 'warning');
    }
});

test('untrusted workspace, failed save and task error handled', async () => {
    const untrusted = fixture({trusted: false});
    await untrusted.invoke('buildThesis');
    assert.deepEqual(untrusted.calls, []);
    const failed = fixture({save: false});
    await failed.invoke('buildThesis');
    assert.deepEqual(failed.calls.map(c => c[0]), ['save', 'warning']);
    const error = fixture({dispatchError: true});
    await error.invoke('buildThesis');
    assert.deepEqual(error.calls.map(c => c[0]), ['save', 'command', 'error']);
});
