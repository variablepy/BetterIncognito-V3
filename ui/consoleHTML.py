content=r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@100..900&display=swap" rel="stylesheet">
    <meta charset="UTF-8">
    <title>BetterIncognito V3 BETA</title>
    <style>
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

    </style>
</head>
<body>
    <div class="top-bar pywebview-drag-region">
        <svg draggable="false" id="clear" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m7 21-4.3-4.3c-1-1-1-2.5 0-3.4l9.6-9.6c1-1 2.5-1 3.4 0l5.6 5.6c1 1 1 2.5 0 3.4L13 21"/><path d="M22 21H7"/><path d="m5 11 9 9"/></svg>
        <svg draggable="false" id="copy" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
           
        <div class="search-container">
            <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg> 
            <input type="text" placeholder="Search...">
        </div>
    </div>
    <div class="output">
    </div>
</body>
<script>
    const minimize = document.querySelector('#minimize')
    const closeButton = document.querySelector('#close');
    const clearButton = document.querySelector('#clear');
    const copyButton = document.querySelector('#copy');
    const outputContainer = document.querySelector('.output');
    const messageTypeMapping = {
        'Enum.MessageType.MessageOutput': 'message',
        'Enum.MessageType.MessageError': 'error',
        'Enum.MessageType.MessageWarning': 'warning'
    };

    function printMessage(message, type = 'Enum.MessageType.MessageOutput') {
        const now = new Date();
        const hours = now.getHours().toString().padStart(2, '0');
        const minutes = now.getMinutes().toString().padStart(2, '0');
        const seconds = now.getSeconds().toString().padStart(2, '0');
        const timeString = `[${hours}:${minutes}:${seconds}]`;

        const escapeHtml = text => text.replace(/&/g, '&amp;')
                                    .replace(/</g, '&lt;')
                                    .replace(/>/g, '&gt;')
                                    .replace(/"/g, '&quot;')
                                    .replace(/'/g, '&#039;')
                                    .replace(/\n/g, '<br>'); 
                                    
        const formattedMessage = escapeHtml(message);

        const fullMessage = `${timeString} ${formattedMessage}`;
        const messageDiv = document.createElement('div');

        const className = messageTypeMapping[type] || 'message';
        messageDiv.className = className;
        messageDiv.innerHTML = fullMessage; 
        messageDiv.style.whiteSpace = 'pre-wrap';

        outputContainer.appendChild(messageDiv);
    }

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
