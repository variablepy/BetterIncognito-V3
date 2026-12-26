content=r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@100..900&display=swap" rel="stylesheet">
    <meta charset="UTF-8">
    <title>Console</title>
    <style id="originalStyles" media="not all">
        body, html {
            height: 100%;
            margin: 0;
        }

        body {
            display: block;
            background-color: #242424;
            color: #e2e2e2;
            font-family: "Inter", sans-serif;
            font-style: normal;
            font-weight: 300;
            overflow: hidden;
        }

        ::-webkit-scrollbar {
            width: 5px;
            height: 5px;
            margin-top: 4px;
        }

        ::-webkit-scrollbar-track {
            background: transparent;
            margin-top: 10px;
        }

        ::-webkit-scrollbar-thumb {
            background-color: #303030;
            border-radius: 5px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: #3b3b3b;
        }

        .top-bar {
            display: flex;
            align-items: center;
            padding: 7px;
            background-color: #282828;
            width: 100%;
        }

        .top-bar img, .top-bar svg {
            margin-right: 6px;
            height: 20px;
            width: 20px;
            cursor: pointer;
            display: flex;
            background-color: #303030;
            border-radius: 7px;
            padding: 9px;
            justify-content: space-between;
            box-shadow: inset 0 1px 2px 0 #ffffff14;
        }

        .search-container {
            display: flex;
            align-items: center;
            flex-grow: 1;
            position: relative;
        }

        .search-container input {
            width: 87%;
            background-color: #303030;
            padding: 13px 20px 10px 40px;
            border: none;
            box-shadow: inset 0 1px 2px 0 #ffffff14;
            border-radius: 4px;
            outline: none;
            color: white;
        } 

        .search-container .search-icon {
            position: absolute;
            left: 5px;
            pointer-events: none;
            box-shadow: none; 
            width: 16px;
            height: 16px;
        }

        .output {
            display: flex;
            flex-direction: column;
            gap: 10px;
            padding: 20px;
            width: 100%;
            height: 100%;
            font-size: 13px;
            font-weight: 500;
            overflow-y: scroll;
        }

        .message {
            color: white;
            z-index: 9999999;
        }

        .error {
            color: rgb(230, 61, 61);
        }

        .warning {
            color: #ffc251;
        }

        .info {
            color: var(--accent, #58a6ff);
        }

        .window-controls {
            display: flex;
            align-items: center;
            gap: 2px;
            margin-left: 6px;
        }

        .window-button {
            width: 28px;
            height: 28px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 6px;
            cursor: pointer;
        }

        .window-button:hover {
            background-color: #3a3a3a;
        }

        .top-bar .window-button svg {
            width: 14px;
            height: 14px;
            margin: 0;
            padding: 0;
            background: transparent;
            box-shadow: none;
        }
        .top-bar strong, .capsule span { display: none; }
        .top-bar button { border: 0; padding: 0; background: none; color: inherit; }
        .top-bar { box-sizing: border-box; }
        .search-container input { box-sizing: border-box; width: 100%; }
        .output { box-sizing: border-box; height: calc(100vh - 52px); overflow-wrap: anywhere; }
    </style>
    <style id="capsuleStyles">
        * { box-sizing: border-box; }
        body {
            display: flex;
            flex-direction: column;
            margin: 0;
            height: 100vh;
            padding: 0 12px 12px;
            background: var(--shell, #303030);
            color: var(--text, #e2e2e2);
            font: 14px Inter, system-ui, sans-serif;
        }
        .top-bar, .search-container {
            display: flex;
            align-items: center;
            gap: 4px;
        }
        .top-bar { flex: none; height: 58px; user-select: none; }
        .top-bar strong { padding: 0 10px 0 6px; margin-right: auto; }
        .search-container {
            background: var(--surface, #242424);
            border-radius: 18px;
            padding: 0 12px;
            width: min(38vw, 280px);
            min-width: 50px;
            gap: 8px;
        }
        .search-icon { width: 16px; height: 16px; flex: none; }
        .search-container input {
            min-width: 0;
            width: 100%;
            height: 32px;
            color: inherit;
            background: transparent;
            border: none;
            outline: none;
            font: inherit;
            font-size: 12px;
        }
        .search-container:focus-within { outline: 1px solid var(--muted, #969696); }
        .output {
            flex: 1;
            overflow: auto;
            padding: 14px 16px;
            border-radius: 16px;
            background: var(--console, #242424);
            font: 13px/1.75 monospace;
            overflow-wrap: anywhere;
            scrollbar-color: var(--active, #454545) transparent;
        }
        .error { color: var(--error, #ff7777); }
        .warning { color: var(--warning, #ffc251); }
        @media (max-width: 520px) { .top-bar strong { display: none; } }

        .capsule {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex: none;
            height: 32px;
            padding: 0 11px;
            color: var(--text, #e2e2e2);
            font: 600 12px Inter, system-ui, sans-serif;
            background: transparent;
            border: none;
            border-radius: 18px;
            cursor: pointer;
            transition: background-color .16s ease, color .16s ease;
        }

        .window-controls {
            display: flex;
            align-items: center;
            gap: 3px;
            padding: 3px;
            flex: none;
            border-radius: 22px;
            background: var(--surface, #242424);
        }
        .window-button {
            display: grid;
            place-items: center;
            width: 32px;
            height: 30px;
            border-radius: 18px;
            padding: 0;
            border: none;
            color: var(--text, #e2e2e2);
            background: transparent;
            cursor: pointer;
            transition: background-color .16s ease, color .16s ease;
        }
        .window-button svg { width: 16px; height: 16px; stroke-width: 2.2; }
        .window-button:hover { background: var(--hover, #454545); }
        #close:hover { background: var(--accent, #e2e2e2); color: var(--accentText, #242424); }
        .window-button:focus-visible { outline: 2px solid var(--text, #e2e2e2); }
        @media (prefers-reduced-motion: reduce) {
            .window-button { transition: none; }
        }

        .capsule svg { width: 17px; height: 17px; flex: none; }
        .capsule:hover { background: var(--hover, #383838); }

        .capsule:focus-visible {
            outline: 2px solid var(--text, #e2e2e2);
            outline-offset: 1px;
        }

        /* Intrinsic label width keeps the transition independent of font metrics. */
        .capsule > span {
            display: grid;
            grid-template-columns: 0fr;
            opacity: 0;
            transform: translateX(-4px);
            transition: grid-template-columns .22s cubic-bezier(.2,.75,.25,1),
                        opacity .16s ease, transform .22s ease;
        }
        .capsule > span > span { overflow: hidden; white-space: nowrap; text-indent: 7px; }
        .capsule:is(:hover, :focus-visible) > span {
            grid-template-columns: 1fr;
            opacity: 1;
            transform: none;
        }
        @media (prefers-reduced-motion: reduce) {
            .capsule, .capsule > span { transition: none; }
        }

        @media (max-width: 390px) {
            .capsule { padding: 0 6px; }
            .search-icon { display: none; }
        }
    </style>
    <style>
        body { display: flex; flex-direction: column; height: 100vh; }
        .top-bar { flex-shrink: 0; }
        .output { flex: 1; min-height: 0; height: auto; }
    </style>
</head>
<body>
    <div class="top-bar pywebview-drag-region">
        <strong>Console</strong>
        <button class="capsule" id="clear" aria-label="Clear"><svg draggable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m7 21-4.3-4.3c-1-1-1-2.5 0-3.4l9.6-9.6c1-1 2.5-1 3.4 0l5.6 5.6c1 1 1 2.5 0 3.4L13 21"/><path d="M22 21H7"/><path d="m5 11 9 9"/></svg><span><span>Clear</span></span></button>
        <button class="capsule" id="copy" aria-label="Copy"><svg draggable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg><span><span>Copy</span></span></button>
           
        <div class="search-container">
            <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg> 
            <input type="text" aria-label="Filter console" placeholder="Filter console">
        </div>
        <div class="window-controls">
            <button type="button" class="window-button" id="minimize" aria-label="Minimize" title="Minimize"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/></svg></button>
            <button type="button" class="window-button" id="close" aria-label="Close" title="Close"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 6l12 12M6 18 18 6"/></svg></button>
        </div>
    </div>
    <div class="output">
    </div>
    <form id="console-input-form" hidden style="padding: 8px; flex-shrink: 0;">
        <input id="console-input" type="text" aria-label="Console input" placeholder="Enter input and press Enter" autocomplete="off" style="box-sizing: border-box; width: 100%; padding: 8px; color: var(--text, #eee); background: var(--console, #242424); border: 1px solid var(--muted, #777);">
    </form>
</body>
<script>
    const inputForm = document.getElementById('console-input-form');
    const inputField = document.getElementById('console-input');
    let inputRequest = null;
    let checkingInput = false;
    setInterval(async () => {
        if (checkingInput || !window.pywebview || !window.pywebview.api) return;
        checkingInput = true;
        try {
            const id = await window.pywebview.api.ConsoleInputPending();
            inputForm.hidden = !id;
            if (id !== inputRequest) {
                inputRequest = id;
                inputField.value = '';
                if (id) inputField.focus();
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
        try {
            if (await window.pywebview.api.ConsoleInputSubmit(inputRequest, inputField.value)) {
                inputForm.hidden = true;
                inputRequest = null;
            }
        } finally {
            inputField.disabled = false;
        }
    });

    function setConsoleLayout(original) {
        document.getElementById('originalStyles').media = original ? 'all' : 'not all';
        document.getElementById('capsuleStyles').media = original ? 'not all' : 'all';
    }
    setConsoleLayout(/*original-ui*/false);
    function applyConsoleTheme(colors, original) {
        setConsoleLayout(original);
        for (const name of ['shell','text','surface','console','hover','accent','accentText','error','warning','muted','button','active']) {
            document.documentElement.style.setProperty('--' + name, colors[name] || '');
        }
    }

    const minimize = document.querySelector('#minimize')
    const closeButton = document.querySelector('#close');
    const clearButton = document.querySelector('#clear');
    const copyButton = document.querySelector('#copy');
    const outputContainer = document.querySelector('.output');
    const messageTypeMapping = {
        'Enum.MessageType.MessageOutput': 'message',
        'Enum.MessageType.MessageInfo': 'info',
        'Enum.MessageType.MessageError': 'error',
        'Enum.MessageType.MessageWarning': 'warning'
    };

    const filter = document.querySelector('.search-container input');
    function filterLine(line) {
        line.hidden = !!filter.value && !line.textContent.toLowerCase().includes(filter.value.toLowerCase());
    }
    filter.addEventListener('input', () => {
        for (const line of outputContainer.children) filterLine(line);
    });

    function printMessage(message, type = 'Enum.MessageType.MessageOutput') {
        printMessages([[message, type]]);
    }

    function printMessages(messages) {
        const fragment = document.createDocumentFragment();
        for (const [message, type = 'Enum.MessageType.MessageOutput'] of messages) {
            const now = new Date();
            const hours = now.getHours().toString().padStart(2, '0');
            const minutes = now.getMinutes().toString().padStart(2, '0');
            const seconds = now.getSeconds().toString().padStart(2, '0');
            const timeString = `[${hours}:${minutes}:${seconds}]`;
            const messageDiv = document.createElement('div');
            messageDiv.className = messageTypeMapping[type] || 'message';
            messageDiv.textContent = `${timeString} ${String(message)}`;
            messageDiv.style.whiteSpace = 'pre-wrap';
            filterLine(messageDiv);
            fragment.appendChild(messageDiv);
        }
        outputContainer.appendChild(fragment);
    }

    if (minimize) {
        minimize.addEventListener('click', () => window.pywebview.api.MinimizeConsole());
    }

    if (closeButton) {
        closeButton.addEventListener('click', () => window.pywebview.api.CloseConsole());
    }

    document.querySelectorAll('.capsule, .window-button, .search-container').forEach(el => {
        el.addEventListener('mousedown', ev => ev.stopPropagation());
    });

    if (clearButton && copyButton) {
        clearButton.addEventListener('click', () => {
            outputContainer.innerHTML = '';
        });

        copyButton.addEventListener('click', () => {
            const textToCopy = Array.from(outputContainer.children)
                                    .map(elem => elem.textContent
                                    .replace(/^\[\d{2}:\d{2}:\d{2}\]\s*/, ''))
                                    .join('\n');

            const textarea = document.createElement('textarea');
            
            textarea.value = textToCopy;
            document.body.appendChild(textarea);
            textarea.select();
            try {
                document.execCommand('copy');
                console.log('Content copied');
            } catch (err) {
                console.log('Failed to copy: ' + err, 'error');
            }
            document.body.removeChild(textarea);
        });
    }

</script>
</html>

"""
