'use strict';
const assert = require('node:assert/strict');
const { test } = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../tools/build-buttons/extension.js'), 'utf8');

function fixture({trusted = true, relative = 'src/chapters/01-introduction.typ',
                  save = true, dispatchError = false, switchOnSave} = {}) {
    const calls = [], items = [], handlers = new Map();
    let listener;
    const disposable = () => ({dispose() {}});
    const api = {
        StatusBarAlignment: {Left: 1},
        workspace: {
            isTrusted: trusted,
            getWorkspaceFolder: () => relative ? {} : undefined,
            asRelativePath: () => relative,
            saveAll: async (includeUntitled) => {
                calls.push(['save', includeUntitled]);
                if (switchOnSave !== undefined) setRelative(switchOnSave);
                return save;
            },
        },
        window: {
            activeTextEditor: relative ? {document: {uri: {}}} : undefined,
            onDidChangeActiveTextEditor(fn) { listener = fn; return disposable(); },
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
    function setRelative(next) {
        relative = next;
        api.window.activeTextEditor = next ? {document: {uri: {}}} : undefined;
        listener(api.window.activeTextEditor);
    }
    const module = {exports: {}};
    vm.runInNewContext(source, {module, require(id) {
        assert.equal(id, 'vscode');
        return api;
    }});
    const context = {subscriptions: []};
    module.exports.activate(context);
    return {items, calls, context, setRelative, invoke: () => handlers.get('ashiharaThesis.build')()};
}

test('one constant-label button switches target and tooltip with active file', async () => {
    const f = fixture();
    assert.equal(f.items.length, 1);
    assert.equal(f.items[0].text, '$(play) Build');
    assert.equal(f.items[0].command, 'ashiharaThesis.build');
    assert.equal(f.items[0].shown, true);
    assert.equal(f.context.subscriptions.length, 3);
    for (const [relative, expected] of [
        ['src/chapters/01-introduction.typ', 'Typst: Build chapter'],
        ['src\\chapters\\02-theory.typ', 'Typst: Build chapter'],
        ['src/main.typ', 'Typst: Build thesis'],
        ['src/guide.typ', 'Typst: Build guide'],
        ['src/metadata.typ', 'Typst: Build thesis'],
        ['src/chapters/notes.md', 'Typst: Build thesis'],
        ['src/template/styles.typ', 'Typst: Build thesis'],
        ['', 'Typst: Build thesis'],
    ]) {
        f.setRelative(relative);
        assert.equal(f.items.length, 1);
        assert.ok(f.items[0].tooltip.startsWith(expected));
        f.calls.length = 0;
        await f.invoke();
        assert.deepEqual(f.calls, [
            ['save', false], ['command', 'workbench.action.tasks.runTask', expected],
        ]);
    }
});
test('untrusted workspace, failed save and dispatch failure handled', async () => {
    const untrusted = fixture({trusted: false});
    await untrusted.invoke();
    assert.deepEqual(untrusted.calls, []);
    const failed = fixture({save: false});
    await failed.invoke();
    assert.deepEqual(failed.calls.map(c => c[0]), ['save', 'warning']);
    const error = fixture({dispatchError: true});
    await error.invoke();
    assert.deepEqual(error.calls.map(c => c[0]), ['save', 'command', 'error']);
});
test('does not compile a different chapter if editor changes during save', async () => {
    const f = fixture({switchOnSave: 'src/chapters/02-theory.typ'});
    await f.invoke();
    assert.deepEqual(f.calls.map(c => c[0]), ['save', 'warning']);
});
