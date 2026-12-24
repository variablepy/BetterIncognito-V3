const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../src/ui/mainHTML.py'), 'utf8');
const statusLabel = {};
const statusIndicator = {};
const statusContext = vm.createContext({ statusText: statusLabel, statusDiv: statusIndicator });
const statusCode = source.slice(source.indexOf('        function setStatus('), source.indexOf('        function refreshStatus('));
vm.runInContext(statusCode, statusContext);
for (const kind of ['', 'busy', 'on']) {
    vm.runInContext(`setStatus(${JSON.stringify(kind)})`, statusContext);
    assert.equal(statusLabel.textContent, 'Status');
    assert.equal(statusIndicator.className, 'status' + (kind ? ' ' + kind : ''));
}

class Element {
    constructor() {
        this.style = {};
        this.attributes = {};
        this.children = [];
        this.listeners = {};
        this.classes = new Set();
        this.classList = {
            add: name => this.classes.add(name),
            remove: name => this.classes.delete(name),
            toggle: (name, enabled) => enabled ? this.classes.add(name) : this.classes.delete(name),
        };
    }
    setAttribute(key, value) { this.attributes[key] = value; }
    getAttribute(key) { return this.attributes[key]; }
    set innerHTML(value) { this.markup = value; this.label = new Element(); this.close = new Element(); }
    querySelector(selector) { return selector === 'span' ? this.label : this.close; }
    addEventListener(name, callback) { this.listeners[name] = callback; }
    appendChild(child) { child.parent = this; this.children.push(child); }
    remove() { this.parent.children.splice(this.parent.children.indexOf(this), 1); }
    scrollIntoView() { throw new Error('Tabs must not scroll ancestors'); }
    get nextElementSibling() { return this.parent.children[this.parent.children.indexOf(this) + 1]; }
    get previousElementSibling() { return this.parent.children[this.parent.children.indexOf(this) - 1]; }
}

let editorCount = 0;
const models = [];
let layouts = 0;
let viewState = null;
const shared = {
    model: null,
    setModel(model) { this.model = model; },
    saveViewState() { return viewState; },
    restoreViewState(state) { viewState = state; },
    layout() { layouts++; },
};
const context = vm.createContext({
    assert, console,
    document: { hidden: false, createElement: () => new Element() },
    monaco: { editor: {
        create() { editorCount++; return shared; },
        createModel(content) {
            const model = {
                content, disposed: false, subscriptionDisposed: false,
                getValue() { return this.content; },
                setValue(value) { this.content = value; this.onChange(); },
                onDidChangeContent(callback) {
                    this.onChange = callback;
                    return { dispose: () => { this.subscriptionDisposed = true; } };
                },
                dispose() { this.disposed = true; },
            };
            models.push(model);
            return model;
        },
    }},
    tabsContainer: new Element(),
    editorContainer: { clientWidth: 640, clientHeight: 400 },
    setView: value => { viewState = value; },
    getView: () => viewState,
    getEditorCount: () => editorCount,
    getLayouts: () => layouts,
    models,
});
const tabs = source.slice(source.indexOf('        function markTabsDirty()'), source.indexOf('        function toggleWindowResize('));
const layout = source.slice(source.indexOf('        function layoutActiveEditor()'), source.indexOf('        const editorResizeObserver'));
vm.runInContext(`
    const editors = {}, editorFiles = {}, editorKeys = {}, tabElements = {};
    const editorViews = {}, editorSubscriptions = {};
    let sharedEditor = null, activeEditorId = null, activeTabElement = null;
    let activeNavigationView = 0;
    let editorWidth = 0, editorHeight = 0, tabsDirty = false, tabsRevision = 0;
    ${tabs}
    ${layout}
    createTab('same', 'scripts text', 'scripts');
    setView({ cursor: 12, scrollTop: 80 });
    createTab('same', '', 'workspace');
    assert.equal(getEditorCount(), 1);
    assert.equal(Object.keys(editors).length, 2);
    assert.equal(editors[activeEditorId].getValue(), '');
    switchTab(editorKeys['scripts:same']);
    assert.equal(getView().cursor, 12);
    assert.equal(editors[activeEditorId].getValue(), 'scripts text');
    assert.equal(getLayouts(), 1);
    switchTab(activeEditorId);
    assert.equal(getLayouts(), 1);
    const workspaceId = editorKeys['workspace:same'];
    deleteTab(workspaceId, tabElements[workspaceId]);
    assert.equal(activeEditorId, editorKeys['scripts:same']);
    assert.equal(models[1].disposed, true);
    assert.equal(models[1].subscriptionDisposed, true);
    const scriptsId = activeEditorId;
    deleteTab(scriptsId, tabElements[scriptsId]);
    assert.equal(activeEditorId, null);
    assert.equal(models[0].disposed, true);
    createTab('new', 'new text', 'scripts');
    assert.equal(getEditorCount(), 1);
    const revision = tabsRevision;
    editors[activeEditorId].setValue('changed');
    assert.equal(tabsRevision, revision + 1);
    editorContainer.clientWidth = 800;
    layoutActiveEditor();
    layoutActiveEditor();
    assert.equal(getLayouts(), 2);
    editorContainer.clientWidth = 0;
    layoutActiveEditor();
    assert.equal(getLayouts(), 2);
    tabsContainer.scrollLeft = 0;
    tabsContainer.clientWidth = 200;
    revealTab({ offsetLeft: 50, offsetWidth: 80 });
    assert.equal(tabsContainer.scrollLeft, 0);
    revealTab({ offsetLeft: 180, offsetWidth: 80 });
    assert.equal(tabsContainer.scrollLeft, 60);
    revealTab({ offsetLeft: 0, offsetWidth: 80 });
    assert.equal(tabsContainer.scrollLeft, 0);
    activeNavigationView = 1;
    editorContainer.clientWidth = 900;
    layoutActiveEditor();
    assert.equal(getLayouts(), 2);
    activeNavigationView = 0;
    layoutActiveEditor();
    assert.equal(getLayouts(), 3);
`, context);

const sectionAnimations = [];
let folderCollapsed = false;
const folderAnimation = () => {
    const animation = { cancelled: false, cancel() { this.cancelled = true; } };
    sectionAnimations.push(animation);
    return animation;
};
const arrow = { classList: { toggle(name, enabled) { this.down = enabled; } } };
const wrapper = {
    classList: { toggle() { folderCollapsed = !folderCollapsed; return folderCollapsed; } },
    animate: folderAnimation,
};
const section = {
    querySelector: () => wrapper,
    getBoundingClientRect: () => ({ top: 0 }),
};
const nextSection = {
    getBoundingClientRect: () => ({ top: folderCollapsed ? 30 : 100 }),
    animate: folderAnimation,
};
section.parentElement = { children: [section, nextSection] };
const header = {
    parentElement: section,
    setAttribute(name, value) { this[name] = value; },
    querySelector: () => arrow,
};
const folderContext = vm.createContext({
    window: { matchMedia: () => ({ matches: false }) },
    header,
});
const folderCode = source.slice(source.indexOf('        const folderAnimations'), source.indexOf('        folderHeaders.forEach(header => {', source.indexOf('        const folderAnimations')));
vm.runInContext(`let reduceMotion = false; ${folderCode}
    toggleFolder(header);
`, folderContext);
assert.equal(folderCollapsed, true);
assert.equal(header['aria-expanded'], 'false');
assert.equal(wrapper.inert, true);
assert.equal(arrow.classList.down, false);
assert.equal(sectionAnimations.length, 1);
vm.runInContext('toggleFolder(header)', folderContext);
assert.equal(folderCollapsed, false);
assert.equal(wrapper.inert, false);
assert.equal(arrow.classList.down, true);
assert.equal(sectionAnimations[0].cancelled, true);
assert.equal(sectionAnimations.length, 3);
vm.runInContext('reduceMotion = true; toggleFolder(header)', folderContext);
assert.equal(sectionAnimations.length, 3);

const notificationBody = new Element();
const timers = new Map();
let timerId = 0;
const notificationContext = vm.createContext({
    assert,
    document: { createElement: () => new Element(), body: notificationBody },
    setTimeout(callback) { const id = ++timerId; timers.set(id, callback); return id; },
    clearTimeout(id) { timers.delete(id); },
    timers,
});
const notificationCode = source.slice(source.indexOf('        let activeNotification'), source.indexOf('        let categoryScrollFrame'));
vm.runInContext(`let injectionState = true; ${notificationCode}
    notify('warn', 'First');
    const previous = activeNotification;
    assert.equal(previous.className, 'notification warning');
    notify('success', '<plain text>');
    assert.equal(document.body.children.length, 1);
    assert.equal(activeNotification.children[0].textContent, '<plain text>');
    assert.equal(timers.size, 1);
    timers.get(notificationDismissTimer)();
    assert.ok(activeNotification.classes.has('hide'));
    timers.get(notificationRemoveTimer)();
    assert.equal(activeNotification, null);
    assert.equal(document.body.children.length, 0);
    notify('info', 'Client detached!');
    assert.equal(injectionState, false);
`, notificationContext);

const consoleSource = fs.readFileSync(path.join(__dirname, '../src/ui/consoleHTML.py'), 'utf8');
const consoleFunctions = consoleSource.slice(consoleSource.indexOf('    function printMessage('), consoleSource.indexOf('    if (clearButton'));
const output = new Element();
let appends = 0;
const consoleContext = vm.createContext({
    assert, Date,
    document: {
        createElement: () => new Element(),
        createDocumentFragment: () => new Element(),
    },
    outputContainer: { appendChild(fragment) { appends++; output.children.push(...fragment.children); } },
    messageTypeMapping: { 'Enum.MessageType.MessageError': 'error' },
});
vm.runInContext(`${consoleFunctions}
    printMessages([['<literal>\\nsecond line'], ['failure', 'Enum.MessageType.MessageError']]);
`, consoleContext);
assert.equal(appends, 1);
assert.equal(output.children.length, 2);
assert.ok(output.children[0].textContent.endsWith('<literal>\nsecond line'));
assert.equal(output.children[1].className, 'error');

async function testWorkspace() {
    let calls = 0;
    let renders = 0;
    const signatures = [];
    const responses = [
        { signature: 1, files: [{ name: 'a.lua', content: 'one' }] },
        { signature: 1, files: null },
        { signature: 2, files: [] },
    ];
    const workspaceContext = vm.createContext({
        console,
        document: { querySelector: () => ({}) },
        renderFiles(files, container, root) {
            assert.equal(root, 'workspace');
            assert.ok(Array.isArray(files));
            renders++;
        },
        pywebview: { api: { FetchWorkspaceFiles(signature) {
            signatures.push(signature);
            return Promise.resolve(JSON.stringify(responses[calls++]));
        }}},
    });
    const workspaceCode = source.slice(source.indexOf('        let workspaceSignature'), source.indexOf('        function setActiveNavigation'));
    vm.runInContext(`let workspaceFetching = false, workspaceRefreshQueued = false; ${workspaceCode}`, workspaceContext);
    await vm.runInContext('fetchWorkspace()', workspaceContext);
    await vm.runInContext('fetchWorkspace()', workspaceContext);
    assert.equal(renders, 1);
    await vm.runInContext('fetchWorkspace()', workspaceContext);
    assert.equal(renders, 2);
    assert.deepEqual(signatures, [null, 1, 1]);
}

const navigationIcons = [new Element(), new Element()];
navigationIcons.forEach(icon => {
    Object.defineProperty(icon, 'offsetLeft', { get() { throw new Error('Navigation must not measure icon positions'); } });
});
const navigationMain = new Element();
const navigationSettings = new Element();
navigationSettings.classes.add('view-inactive');
navigationSettings.inert = true;
let navigationLayouts = 0;
const navigationContext = vm.createContext({
    topIsland: navigationIcons,
    mainBackground: navigationMain,
    settingsBackground: navigationSettings,
    layoutActiveEditor() { navigationLayouts++; },
});
const navigationCode = source.slice(source.indexOf('        function setActiveNavigation'), source.indexOf('        const firstIcon'));
vm.runInContext(`let activeNavigationView = 0; ${navigationCode}
    setActiveNavigation(topIsland[0]);
`, navigationContext);
assert.ok(navigationIcons[0].classes.has('active'));
assert.ok(!navigationIcons[1].classes.has('active'));
vm.runInContext('setActiveNavigation(topIsland[1]); setActiveNavigation(topIsland[1]);', navigationContext);
assert.ok(!navigationIcons[0].classes.has('active'));
assert.ok(navigationIcons[1].classes.has('active'));
assert.ok(!source.includes('updateUnderline'));
assert.ok(!source.includes('class="underline'));
assert.match(source, /\.top-navigation::after\s*\{[^}]*bottom:\s*0;[^}]*left:\s*0;[^}]*width:\s*25px;/);
assert.match(source, /\.top-navigation:has\(> \.icon-container:nth-child\(2\)\.active\)::after\s*\{\s*transform:\s*translateX\(32px\);/);
assert.match(source, /\.top-navigation::after\s*\{[^}]*transition:\s*transform 0\.2s/);
vm.runInContext('setNavigationView(1); setNavigationView(1);', navigationContext);
assert.ok(navigationMain.classes.has('view-inactive'));
assert.ok(!navigationSettings.classes.has('view-inactive'));
assert.equal(navigationMain.inert, true);
assert.equal(navigationSettings.inert, false);
assert.equal(navigationLayouts, 0);
vm.runInContext('setNavigationView(0); setNavigationView(0); setNavigationView(99);', navigationContext);
assert.ok(!navigationMain.classes.has('view-inactive'));
assert.ok(navigationSettings.classes.has('view-inactive'));
assert.equal(navigationMain.inert, false);
assert.equal(navigationSettings.inert, true);
assert.equal(navigationLayouts, 1);
assert.equal(navigationMain.style.display, undefined);
assert.equal(navigationSettings.style.display, undefined);
assert.ok(!source.includes('settingsButton.addEventListener'));
assert.ok(!source.includes('settingsBackground.style.display'));
assert.match(source, /\.settings-background\s*\{\s*display:\s*flex;/);
const iconStyle = source.match(/\.icon-container > img, \.icon-container > svg\s*\{([^}]+)\}/)[1];
assert.ok(!iconStyle.includes('transform'));
assert.match(iconStyle, /transition:\s*opacity/);

testWorkspace().then(() => {
    console.log('PASS: shared editor, model cleanup, tab states, folder motion, notifications, layout deduplication, console batching, workspace protocol, anchored sliding indicator, layout-preserving view switches, scale-free icon hover.');
}).catch(error => {
    console.error(error);
    process.exitCode = 1;
});
