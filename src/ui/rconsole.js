const inputForm = document.getElementById('console-input-form');
const inputField = document.getElementById('console-input');
const inputSubmit = document.getElementById('consoleInputSubmit');
let inputRequest = null;
let checkingInput = false;
setInterval(async () => {
    if (checkingInput || !window.pywebview || !window.pywebview.api) return;
    checkingInput = true;
    try {
        const id = await window.pywebview.api.RConsoleInputPending();
        inputForm.hidden = !id;
        if (id !== inputRequest) {
            inputRequest = id;
            inputField.value = '';
            if (id) {
                inputField.focus();
                scrollToLatest('auto');
            }
        }
    } catch (error) {
        inputForm.hidden = true;
    } finally {
        checkingInput = false;
    }
}, 100);
inputForm.addEventListener('submit', async event => {
    event.preventDefault();
    if (!inputRequest || inputField.disabled) return;
    inputField.disabled = true;
    if (inputSubmit) inputSubmit.disabled = true;
    try {
        if (await window.pywebview.api.RConsoleInputSubmit(inputRequest, inputField.value)) {
            inputForm.hidden = true;
            inputRequest = null;
        }
    } finally {
        inputField.disabled = false;
        if (inputSubmit) inputSubmit.disabled = false;
    }
});

function rconsoleApplyTheme(colors) {
    for (const name of ['shell','text','accent','accentText','surface','editor','console','hover','button','active','muted','line','popup','warning','error','success']) {
        document.documentElement.style.setProperty('--' + name, colors[name] || '');
    }
}

const minimize = document.getElementById('minimize');
const maximizeButton = document.getElementById('maximize');
const closeButton = document.getElementById('close');
const clearButton = document.getElementById('clear');
const copyButton = document.getElementById('copy');
const outputContainer = document.querySelector('.output');
const emptyState = document.getElementById('emptyState');
const emptyTitle = document.getElementById('emptyTitle');
const emptyText = document.getElementById('emptyText');
const jumpLatest = document.getElementById('jumpLatest');
const filter = document.getElementById('consoleFilter');
const searchClear = document.getElementById('searchClear');
const levelDropdown = document.getElementById('levelDropdown');
const levelTrigger = document.getElementById('levelTrigger');
const levelTriggerLabel = document.getElementById('levelTriggerLabel');
const levelTriggerCount = document.getElementById('levelTriggerCount');
const levelMenu = document.getElementById('levelMenu');
const filterOptions = Array.from(levelMenu.querySelectorAll('.filter-option'));
const levelLabels = { all: 'All', warning: 'Warnings', error: 'Errors' };
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const messageTypeMapping = {
    'Enum.MessageType.MessageOutput': 'message',
    'Enum.MessageType.MessageInfo': 'info',
    'Enum.MessageType.MessageError': 'error',
    'Enum.MessageType.MessageWarning': 'warning'
};
const CLOSE_MARGIN = 28;
let activeLevel = 'all';
let copyResetTimer = 0;
let updateQueued = false;

function isNearBottom() {
    return outputContainer.scrollHeight - outputContainer.scrollTop - outputContainer.clientHeight <= CLOSE_MARGIN;
}
function scrollToLatest(behavior) {
    outputContainer.scrollTo({
        top: outputContainer.scrollHeight,
        behavior: behavior || (reduceMotion.matches ? 'auto' : 'smooth')
    });
}
function updateJump() {
    const canScroll = outputContainer.scrollHeight > outputContainer.clientHeight + 1;
    jumpLatest.hidden = !canScroll || isNearBottom();
}
function rowType(row) {
    const type = row.dataset.type;
    if (type) return type;
    if (row.classList.contains('error')) return 'error';
    if (row.classList.contains('warning')) return 'warning';
    if (row.classList.contains('info')) return 'info';
    return 'message';
}
function matchesFilters(row) {
    if (activeLevel === 'warning' && rowType(row) !== 'warning') return false;
    if (activeLevel === 'error' && rowType(row) !== 'error') return false;
    const query = filter.value.trim().toLowerCase();
    if (query && !(row.dataset.search || '').includes(query)) return false;
    return true;
}
function applyFilters() {
    const rows = Array.from(outputContainer.children);
    let visible = 0;
    let warnings = 0;
    let errors = 0;
    for (const row of rows) {
        const type = rowType(row);
        if (type === 'warning') warnings += 1;
        if (type === 'error') errors += 1;
        const show = matchesFilters(row);
        row.hidden = !show;
        if (show) visible += 1;
    }
    const total = rows.length;
    const counts = { all: total, warning: warnings, error: errors };
    for (const option of filterOptions) {
        const key = option.dataset.filter;
        const badge = option.querySelector('.filter-count');
        if (badge) badge.textContent = String(counts[key] || 0);
        option.dataset.nonzero = String((counts[key] || 0) > 0);
        option.setAttribute('aria-selected', String(key === activeLevel));
    }
    levelTriggerLabel.textContent = levelLabels[activeLevel];
    levelTriggerCount.textContent = String(counts[activeLevel] || 0);
    if (total === 0) {
        emptyTitle.textContent = 'No console output';
        emptyText.textContent = 'Script output will appear here.';
        emptyState.hidden = false;
    } else if (visible === 0) {
        emptyTitle.textContent = 'No matching entries';
        emptyText.textContent = 'Try a different search or severity filter.';
        emptyState.hidden = false;
    } else {
        emptyState.hidden = true;
    }
    searchClear.hidden = filter.value === '';
    updateJump();
}
function scheduleUpdate() {
    if (updateQueued) return;
    updateQueued = true;
    requestAnimationFrame(() => {
        updateQueued = false;
        applyFilters();
    });
}

const observer = new MutationObserver(scheduleUpdate);
observer.observe(outputContainer, { childList: true });

filter.addEventListener('input', () => {
    applyFilters();
    if (isNearBottom()) scrollToLatest('auto');
});
filter.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
        if (filter.value) {
            filter.value = '';
            applyFilters();
        } else {
            filter.blur();
        }
    }
});
searchClear.addEventListener('click', () => {
    filter.value = '';
    applyFilters();
    filter.focus();
});
function setLevelMenu(open) {
    levelMenu.hidden = !open;
    levelTrigger.setAttribute('aria-expanded', String(open));
    if (open) {
        const selected = filterOptions.find(option => option.dataset.filter === activeLevel);
        (selected || filterOptions[0]).focus();
    }
}
levelTrigger.addEventListener('click', () => setLevelMenu(levelMenu.hidden));
levelTrigger.addEventListener('keydown', event => {
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault();
        setLevelMenu(true);
    }
});
filterOptions.forEach(option => {
    option.addEventListener('click', () => {
        activeLevel = option.dataset.filter;
        setLevelMenu(false);
        levelTrigger.focus();
        applyFilters();
        if (isNearBottom()) scrollToLatest('auto');
    });
});
levelMenu.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
        event.preventDefault();
        setLevelMenu(false);
        levelTrigger.focus();
        return;
    }
    if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return;
    event.preventDefault();
    const index = filterOptions.indexOf(document.activeElement);
    const step = event.key === 'ArrowDown' ? 1 : -1;
    const next = (index + step + filterOptions.length) % filterOptions.length;
    filterOptions[next].focus();
});
document.addEventListener('pointerdown', event => {
    if (!levelDropdown.contains(event.target)) setLevelMenu(false);
});
document.addEventListener('keydown', event => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'f') {
        event.preventDefault();
        const active = document.activeElement;
        if (active === inputField) return;
        filter.focus();
        filter.select();
    }
});
outputContainer.addEventListener('scroll', updateJump, { passive: true });
window.addEventListener('resize', updateJump);
jumpLatest.addEventListener('click', () => scrollToLatest());

function rconsolePrintMessage(message, type = 'Enum.MessageType.MessageOutput') {
    rconsolePrintMessages([[message, type]]);
}

function rconsolePrintMessages(messages) {
    if (!Array.isArray(messages) || !messages.length) return;
    const nearBottom = isNearBottom();
    const fragment = document.createDocumentFragment();
    for (const entry of messages) {
        if (!Array.isArray(entry)) continue;
        const message = entry[0];
        const type = entry[1] || 'Enum.MessageType.MessageOutput';
        const kind = messageTypeMapping[type] || 'message';
        const now = new Date();
        const hours = now.getHours().toString().padStart(2, '0');
        const minutes = now.getMinutes().toString().padStart(2, '0');
        const seconds = now.getSeconds().toString().padStart(2, '0');
        const messageDiv = document.createElement('div');
        messageDiv.className = 'log-row ' + kind;
        messageDiv.dataset.type = kind;
        const text = String(message);
        messageDiv.dataset.search = text.toLowerCase();
        const time = document.createElement('span');
        time.className = 'log-time';
        time.textContent = hours + ':' + minutes + ':' + seconds;
        const body = document.createElement('span');
        body.className = 'log-message';
        body.textContent = text;
        messageDiv.append(time, body);
        fragment.appendChild(messageDiv);
    }
    outputContainer.appendChild(fragment);
    while (outputContainer.childElementCount > 2000) outputContainer.firstElementChild.remove();
    applyFilters();
    if (nearBottom) scrollToLatest('auto');
    else updateJump();
}

function rconsoleSetTitle(title) {
    const text = String(title ?? 'RConsole');
    const label = document.querySelector('.top-bar strong');
    if (label) label.textContent = text;
    document.title = text;
}

function rconsoleClearOutput() {
    outputContainer.replaceChildren();
    outputContainer.scrollTop = 0;
    applyFilters();
}

window.rconsoleSetTitle = rconsoleSetTitle;
window.rconsoleClearOutput = rconsoleClearOutput;

if (minimize) {
    minimize.addEventListener('click', () => window.pywebview.api.RConsoleMinimize());
}

function setWindowMaximized(maximized) {
    if (!maximizeButton) return;
    const active = Boolean(maximized);
    maximizeButton.dataset.maximized = String(active);
    const label = active ? 'Restore' : 'Maximize';
    maximizeButton.setAttribute('aria-label', label);
    maximizeButton.dataset.tooltip = label;
}

if (maximizeButton) {
    maximizeButton.addEventListener('click', () => window.pywebview.api.RConsoleToggleMaximize());
}

if (closeButton) {
    closeButton.addEventListener('click', () => window.pywebview.api.RConsoleHide());
}

document.querySelectorAll('button, .search-container, input').forEach(el => {
    el.addEventListener('mousedown', ev => ev.stopPropagation());
});

(() => {
    const tip = document.getElementById('appTooltip');
    if (!tip) return;
    const CANDIDATES = '[data-tooltip], [title], button[aria-label], [role="button"][aria-label]';
    let active = null;
    let showTimer = 0;
    let hideTimer = 0;

    function adoptTitle(el) {
        if (!el || el.nodeType !== 1 || !el.hasAttribute('title')) return;
        const value = el.getAttribute('title');
        el.removeAttribute('title');
        if (value && value.trim()) el.dataset.tooltip = value.trim();
    }
    function adoptTree(root) {
        if (root.nodeType === 1) adoptTitle(root);
        if (root.querySelectorAll) root.querySelectorAll('[title]').forEach(adoptTitle);
    }
    adoptTree(document.body);
    new MutationObserver(records => {
        for (const record of records) adoptTitle(record.target);
    }).observe(document.body, { subtree: true, attributes: true, attributeFilter: ['title'] });

    function tooltipText(el) {
        if (!el) return '';
        if (el.hasAttribute('title')) adoptTitle(el);
        if (el.dataset.tooltip) return el.dataset.tooltip;
        if (el.tagName === 'BUTTON' || el.getAttribute('role') === 'button') {
            return (el.getAttribute('aria-label') || '').trim();
        }
        return '';
    }
    function positionTip() {
        if (!active || !tip.textContent) return;
        tip.style.left = '0px';
        tip.style.top = '0px';
        const rect = active.getBoundingClientRect();
        const width = tip.offsetWidth;
        const height = tip.offsetHeight;
        const gap = 8;
        let x = rect.left + rect.width / 2 - width / 2;
        x = Math.max(6, Math.min(x, window.innerWidth - width - 6));
        let y = rect.top - height - gap;
        let placement = 'above';
        if (y < 6) {
            y = rect.bottom + gap;
            placement = 'below';
        }
        tip.dataset.placement = placement;
        tip.style.left = Math.round(x) + 'px';
        tip.style.top = Math.round(y) + 'px';
    }
    function showTip(el, immediate) {
        const text = tooltipText(el);
        if (!text) return;
        clearTimeout(hideTimer);
        clearTimeout(showTimer);
        active = el;
        const present = () => {
            if (active !== el) return;
            if (!el.isConnected) { hideTip(true); return; }
            tip.textContent = tooltipText(el);
            tip.classList.add('show');
            tip.setAttribute('aria-hidden', 'false');
            positionTip();
        };
        if (immediate) present();
        else showTimer = setTimeout(present, 260);
    }
    function hideTip(immediate) {
        clearTimeout(showTimer);
        clearTimeout(hideTimer);
        active = null;
        const done = () => {
            tip.classList.remove('show');
            tip.setAttribute('aria-hidden', 'true');
        };
        if (immediate) done();
        else hideTimer = setTimeout(done, 60);
    }
    document.addEventListener('pointerover', event => {
        const el = event.target instanceof Element ? event.target.closest(CANDIDATES) : null;
        if (el === active && tip.classList.contains('show')) return;
        if (!el) { hideTip(false); return; }
        showTip(el, false);
    });
    document.addEventListener('pointerout', event => {
        if (!active) return;
        const related = event.relatedTarget;
        if (related instanceof Node && active.contains(related)) return;
        hideTip(false);
    });
    document.addEventListener('pointerdown', () => hideTip(true), true);
    document.addEventListener('scroll', () => hideTip(true), true);
    window.addEventListener('resize', () => hideTip(true));
    window.addEventListener('blur', () => hideTip(true));
    document.addEventListener('keydown', event => {
        if (event.key === 'Escape') hideTip(true);
    });
})();

function flashCopy(state, message) {
    if (!copyButton) return;
    clearTimeout(copyResetTimer);
    copyButton.classList.remove('copied', 'failed');
    if (state) copyButton.classList.add(state);
    copyButton.dataset.tooltip = message;
    copyResetTimer = setTimeout(() => {
        copyButton.classList.remove('copied', 'failed');
        copyButton.dataset.tooltip = 'Copy visible output';
    }, 1300);
}

if (clearButton && copyButton) {
    clearButton.addEventListener('click', () => {
        rconsoleClearOutput();
        if (window.pywebview && window.pywebview.api && window.pywebview.api.RConsoleClear) {
            try {
                const result = window.pywebview.api.RConsoleClear();
                if (result && typeof result.catch === 'function') result.catch(() => {});
            } catch (error) {}
        }
    });

    copyButton.addEventListener('click', async () => {
        const rows = Array.from(outputContainer.children).filter(row => !row.hidden);
        const text = rows.map(row => {
            const body = row.querySelector('.log-message');
            return body ? body.textContent : row.textContent;
        }).join('\n');
        if (!text) {
            flashCopy('failed', 'Nothing to copy');
            return;
        }
        let copied = false;
        if (navigator.clipboard && navigator.clipboard.writeText) {
            try {
                await navigator.clipboard.writeText(text);
                copied = true;
            } catch (error) {}
        }
        if (!copied) {
            const textarea = document.createElement('textarea');
            textarea.value = text;
            textarea.style.position = 'fixed';
            textarea.style.opacity = '0';
            document.body.appendChild(textarea);
            textarea.select();
            try {
                copied = document.execCommand('copy');
            } catch (error) {}
            document.body.removeChild(textarea);
        }
        flashCopy(copied ? 'copied' : 'failed', copied ? 'Copied' : 'Copy failed');
    });
}

applyFilters();
