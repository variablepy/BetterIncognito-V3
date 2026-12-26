content=r"""

<!DOCTYPE html>
<html lang="en">
<head>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
    <meta charset="UTF-8">
    <title>BetterIncognito V3 BETA</title>
    <style id="originalStyles" media="not all">
        body, html {
            height: 100%;
            margin: 0;
            background-color: #242424;
            color-scheme: dark;
        }

        body {
            display: flex;
            flex-direction: row;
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


        .left-container {
            position: relative;
            display: flex;
            flex-direction: column;
            background-color: #282828;
            width: 300px;
            height: 100%;
            border-right: 1px solid #3a3a3a;
            flex: none;
            overflow: hidden;
        }

        .bottom-left-container {
            flex: 1;
            min-height: 0;
            overflow-y: auto;
            margin-top: 8px;
            padding: 0 12px 10px;
            font-weight: 500;
        }

        .folder-section {
            margin-bottom: 6px;
        }

        .folder-section + .folder-section {
            border-top: 1px solid #343434;
            padding-top: 6px;
        }

        .folder-header {
            display: flex;
            align-items: center;
            height: 28px;
            padding: 0 8px;
            gap: 7px;
            border-radius: 5px;
            color: #b6b6b6;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            cursor: pointer;
            user-select: none;
            transition: background-color 0.12s ease, color 0.12s ease;
        }

        .folder-header:hover {
            background-color: #2f2f2f;
            color: #ededed;
        }

        .folder-header > img, .folder-header > svg:first-child {
            width: 14px;
            height: 14px;
            flex: none;
            opacity: 0.65;
        }

        .folder-arrow {
            margin-left: auto;
            width: 13px;
            height: 13px;
            flex: none;
            opacity: 0.55;
            transition: transform 0.2s ease, opacity 0.12s ease;
        }

        .folder-header:hover .folder-arrow {
            opacity: 0.9;
        }

        .files-container-wrapper {
            position: relative;
            max-height: 170px;
            overflow: hidden;
            overflow-y: auto;
            padding: 2px 0 4px;
        }

        .files-container {
            overflow: visible;
            margin-top: 0;
        }

        .file-wrapper {
            width: 100%;
            border-radius: 5px;
            transition: background-color 0.12s ease;
        }

        .file-wrapper:hover {
            background-color: #2f2f2f;
        }

        .file {
            display: flex;
            align-items: center;
            width: 100%;
            box-sizing: border-box;
            padding: 5px 8px 5px 15px;
            border-radius: 5px;
            font-size: 12px;
            font-weight: 400;
            color: #c4c4c4;
            cursor: pointer;
            overflow: hidden;
            transition: color 0.12s ease;
        }

        .file-wrapper:hover .file {
            color: #f0f0f0;
        }

        .file > img, .file > span > svg {
            width: 14px;
            height: 14px;
            margin-right: 8px;
            flex: none;
            opacity: 0.5;
        }

        .file > span:first-child {
            display: inline-flex;
            align-items: center;
            flex: none;
        }

        .file-name {
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .files-empty {
            padding: 6px 15px 7px;
            color: #6f6f6f;
            font-size: 11px;
            font-weight: 400;
        }

        .main-container {
            display: flex;
            flex-direction: column;
            flex-grow: 1;
            min-width: 0;
            min-height: 0;
            height: 100%;
            box-sizing: border-box;
            padding: 10px 14px 14px;
            overflow: hidden;
        }

        .actions {
            display: flex;
            justify-content: space-between;
            align-items: center; 
            width: 100%
        }

        .action-buttons {
            display: flex;
            justify-content: space-between;
            gap: 4px;
        }

        .action-buttons > button {
            display: flex;
            align-items: center;
            background-color: #303030;
            border: 1px solid #3d3d3d;
            border-radius: 6px;
            padding: 10px;
            width: 20px;
            height: 20px;
            cursor: pointer;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
            overflow: hidden;
            white-space: nowrap;
            interpolate-size: allow-keywords;
            transition: width 0.2s ease-in-out, background-color 0.15s ease;
        }

        .action-buttons > button > span {
            visibility: hidden;
            opacity: 0;
            transition: visibility 0s, opacity 0.5s ease;
            padding-left: 6px;
            font-weight: 600;
        }

        .action-buttons > button:hover > span {
            visibility: visible;
            opacity: 1;
        }

        .action-buttons > button > img, .action-buttons > button > svg {
            width: 20px;
            height: 20px;
            flex-shrink: 0;
        }

        .action-buttons > button:hover {
            background-color: #363636;
            width: fit-content;
        }

        .action-buttons > button:active {
            background-color: #454545;
        }

        .tabs-wrapper {
            display: flex;
            align-items: center;
            position: relative;
            gap: 4px;
            width: 100%;
            max-width: 100%;
            height: 30px;
            flex: none;
            margin-top: 10px;
            overflow: hidden;
            overflow-anchor: none;
        }

        .tabs-gradient-wrapper {
            display: flex;
            align-items: center;
            flex: 1;
            min-width: 0;
            height: 100%;
            overflow: hidden;
        }

        .tabs-container {
            display: flex;
            width: 100%;
            align-items: center;
            gap: 4px;
            height: 100%;
            overflow-y: hidden;
            overflow-x: auto;
            position: relative;
            scrollbar-width: none;
            overflow-anchor: none;
        }

        .tabs-container::-webkit-scrollbar {
            display: none;
        }

        .tab {
            position: relative;
            display: flex;
            align-items: center;
            gap: 7px;
            height: 29px;
            min-width: 0;
            max-width: 190px;
            padding: 0 7px 0 10px;
            box-sizing: border-box;
            flex: none;
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 6px;
            color: #9c9c9c;
            font-size: 12px;
            font-weight: 500;
            white-space: nowrap;
            user-select: none;
            cursor: pointer;
            transition: background-color 0.12s ease, color 0.12s ease, border-color 0.12s ease;
        }

        .tab:hover {
            background-color: #2b2b2b;
            color: #d6d6d6;
        }

        .tab.active {
            background-color: #323232;
            border-color: #464646;
            color: #f2f2f2;
            box-shadow: none;
        }

        .tab > img, .tab > svg:not(.close-tab) {
            width: 13px;
            height: 13px;
            flex: none;
            opacity: 0.45;
        }

        .tab.active > img, .tab.active > svg:not(.close-tab) {
            opacity: 0.8;
        }

        .tab > span {
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .tab > svg.close-tab {
            width: 18px;
            height: 18px;
            padding: 4px;
            box-sizing: border-box;
            margin-left: 1px;
            flex: none;
            border-radius: 4px;
            cursor: pointer;
            opacity: 0;
            transition: opacity 0.12s ease, background-color 0.12s ease, color 0.12s ease;
        }

        .tab:hover > svg.close-tab,
        .tab.active > svg.close-tab {
            opacity: 0.5;
        }

        .tab > svg.close-tab:hover {
            opacity: 1;
            background-color: #464646;
            color: #ffffff;
        }

        .tab.unsaved::after {
            content: '';
            position: absolute;
            right: 14px;
            top: 50%;
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #cfcfcf;
            transform: translateY(-50%);
            pointer-events: none;
            transition: opacity 0.12s ease;
        }

        .tab.unsaved > svg.close-tab {
            opacity: 0;
        }

        .tab.unsaved:hover::after {
            opacity: 0;
        }

        .tab.unsaved:hover > svg.close-tab {
            opacity: 0.6;
        }

        .tab.unsaved > svg.close-tab:hover {
            opacity: 1;
        }

        .editor-container {
            flex: 1;
            min-height: 0;
            width: 100%;
            margin-top: 8px;
            overflow: hidden;
            border-radius: 8px;
            border: 1px solid #383838;
            background-color: #292929;
            box-shadow: 0 1px 0 rgba(255, 255, 255, 0.02), 0 8px 20px rgba(0, 0, 0, 0.14);
        }

        #newTab {
            width: 30px;
            height: 30px;
            padding: 7px;
            box-sizing: border-box;
            flex: none;
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 6px;
            color: #8f8f8f;
            cursor: pointer;
            transition: background-color 0.12s ease, color 0.12s ease;
        }

        #newTab:hover {
            background-color: #2f2f2f;
            color: #e8e8e8;
        }

        #newTab:active {
            background-color: #383838;
        }

        .drag {
            display: flex;
            align-items: center;
            justify-content: space-between;
            position: absolute;
            background-color: #303030;
            width: 100%;
            height: 30px;
            border-bottom: 1px solid #454545;
            user-select: none;
            touch-action: none;
        }

        .left-drag-bar {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 8px;
            padding-left: 12px;
        }

        .left-drag-bar > span {
            font-size: 9px;
        }
        .top-island {
            position: absolute;
            top: 0;
            left: 50%;
            transform: translateX(-50%);
            display: flex;
            align-items: center;
            height: 100%;
            gap: 7px;
            justify-content: center;
            flex-grow: 0;
        }
        .top-navigation {
            position: relative;
            display: flex;
            gap: 7px;
            height: 100%;
            flex: none;
        }

        .icon-container {
            display: flex;
            justify-content: center;
            align-items: center;
            border-radius: 6px;
            padding: 5px;
            width: 25px;
            height: 100%;
            box-sizing: border-box;
            cursor: pointer;
            overflow: visible;
            white-space: nowrap;
            position: relative;
            transition: background-color 0.15s ease, color 0.15s ease;
        }

        .icon-container > img, .icon-container > svg {
            width: 15px;
            height: 15px;
            flex: none;
            opacity: 0.75;
            transition: opacity 0.12s ease;
        }

        .icon-container:hover img, .icon-container:hover svg {
            opacity: 1;
        }

        .top-navigation::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            width: 25px;
            height: 2px;
            background-color: white;
            pointer-events: none;
            transform: translateX(0);
            transition: transform 0.2s cubic-bezier(0.2, 0.8, 0.2, 1);
        }

        .top-navigation:has(> .icon-container:nth-child(2).active)::after {
            transform: translateX(32px);
        }

        .top-navigation:has(> .icon-container:nth-child(3).active)::after {
            transform: translateX(64px);
        }

        .window-controls {
            display: flex;
            align-items: center;
            gap: 1px;
            width: 80px;
            height: 100%;
            margin-left: auto;
        }
        
        #close > img, #close > svg, #minimize > img, #minimize > svg {
            width: 11px;
            height: 11px;
            margin: 0 5px;
            background-color: transparent;
            color: #b0b0b0;
            border: none;
            cursor: pointer;
            transition: color 0.15s ease;
        }

        #close, #minimize {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100%;
            width: 80px;
        }

        #close:hover, #minimize:hover {
            background-color: #3a3a3a;
        }

        #close:hover > svg, #minimize:hover > svg {
            color: #ffffff;
        }

        #attach > img, #attach > svg {
            width: 20px;
            height: 20px;
        }

        .status-holder {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 4px;
        }

        .action-buttons > button {
            cursor: pointer;
        }   

        .status-holder > button:first-child, .action-buttons > button {
            background-color: #303030;
            border-radius: 6px;
            padding: 10px;
            width: 20px;
            height: 20px;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
        }

        .status-holder > button:first-child:hover, .action-buttons > button:hover {
            background-color: #363636;
        }

        .status-holder > button:first-child {
            border-top-right-radius: 0;
            border-bottom-right-radius: 0;
            cursor: pointer;
        }

        .status {
            width: 9px;
            height: 9px;
            flex: none;
            background-color: #ff4545;
            border-radius: 50%;
            transition: background-color 0.25s ease, box-shadow 0.25s ease;
        }

        .status.on {
            background-color: #7dffa8;
            box-shadow: 0 0 8px rgba(125, 255, 168, 0.65);
        }

        .status.waiting {
            background-color: #ff9233;
            box-shadow: 0 0 8px rgba(255, 146, 51, 0.65);
        }

        .status.busy {
            background-color: #ffd644;
            box-shadow: 0 0 8px rgba(255, 214, 68, 0.65);
            animation: statusPulse 1s ease-in-out infinite;
        }

        @keyframes statusPulse {
            50% { opacity: 0.45; }
        }

        .status-label {
            white-space: nowrap;
        }

        .holder {
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 500;
            padding: 12px;
            background-color: #303030;
            border-radius: 7px;
            height: 16px;
            border-top-left-radius: 0;
            border-bottom-left-radius: 0;
            box-shadow: inset 0 1px 2px 0 rgba(255, 255, 255, 0.08);
        }

        .file-name-input {
            outline: none;
            border: 1px solid #4a4a4a;
            border-radius: 4px;
            padding: 2px 6px;
            width: 110px;
            color: #f0f0f0;
            background-color: #303030;
            font-family: inherit;
            font-size: 12px;
            min-width: 0;
            flex: 1;
        }

        .notification {
            position: fixed;
            z-index: 999999;
            left: 50%;
            bottom: 16px;
            box-sizing: border-box;
            width: max-content;
            max-width: min(440px, calc(100vw - 32px));
            padding: 9px 12px;
            background-color: #2d2d2d;
            border: 1px solid #3e3e3e;
            border-radius: 6px;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.18);
            color: #d8d8d8;
            font-size: 12px;
            font-weight: 400;
            line-height: 1.5;
            text-align: left;
            pointer-events: none;
            opacity: 0;
            transform: translate(-50%, 4px);
            will-change: transform, opacity;
        }

        .file-context-menu {
            position: fixed;
            z-index: 1000000;
            min-width: 190px;
            max-width: calc(100vw - 16px);
            max-height: calc(100vh - 16px);
            overflow-y: auto;
            padding: 4px;
            box-sizing: border-box;
            border: 1px solid #414141;
            border-radius: 6px;
            background-color: #292929;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
        }

        .context-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 24px;
            width: 100%;
            padding: 7px 9px;
            border: 0;
            border-radius: 3px;
            background: transparent;
            color: #d6d6d6;
            font: 12px "Inter", sans-serif;
            text-align: left;
            white-space: nowrap;
            cursor: pointer;
        }

        .context-item:hover:not(:disabled), .context-item:focus-visible {
            background-color: #3a3a3a;
            outline: none;
        }

        .context-item:disabled {
            color: #727272;
            cursor: default;
        }

        .context-item.danger {
            color: #e38a8a;
        }

        .context-shortcut {
            color: #909090;
            font-size: 11px;
        }

        .context-separator {
            height: 1px;
            margin: 4px 5px;
            background-color: #3b3b3b;
        }

        .file-confirm-dialog {
            width: 350px;
            max-width: calc(100vw - 32px);
            max-height: calc(100vh - 32px);
            box-sizing: border-box;
            overflow: auto;
            padding: 0;
            border: 1px solid #454545;
            border-radius: 8px;
            background-color: #2c2c2c;
            color: #e2e2e2;
            font: 12px "Inter", sans-serif;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
        }

        .file-confirm-dialog::backdrop {
            background: rgba(0, 0, 0, 0.4);
        }

        .file-confirm-body {
            padding: 18px 20px;
        }

        .file-confirm-title {
            margin: 0 0 8px;
            font-size: 13px;
            font-weight: 600;
            overflow-wrap: anywhere;
        }

        .file-confirm-description {
            margin: 0;
            color: #a8a8a8;
            line-height: 1.5;
        }

        .file-confirm-actions {
            display: flex;
            justify-content: flex-end;
            gap: 8px;
            padding: 12px 20px;
            border-top: 1px solid #3a3a3a;
        }

        .file-confirm-actions button {
            padding: 7px 12px;
            border: 1px solid #494949;
            border-radius: 4px;
            background: #353535;
            color: #e2e2e2;
            font: inherit;
            cursor: pointer;
        }

        .file-confirm-actions button:hover {
            background: #414141;
        }

        .file-confirm-actions button:focus-visible {
            outline: 1px solid #aaa;
            outline-offset: 2px;
        }

        .file-confirm-actions .file-confirm-delete, .file-confirm-actions .file-confirm-overwrite {
            border-color: #a64a4a;
            background: #903b3b;
            color: #fff;
        }

        .file-confirm-actions .file-confirm-delete:hover, .file-confirm-actions .file-confirm-overwrite:hover {
            background: #a34444;
        }

        .file-confirm-actions .file-confirm-save, .file-confirm-actions .file-confirm-unique {
            border-color: #d6d6d6;
            background: #d6d6d6;
            color: #202020;
        }

        .file-confirm-actions .file-confirm-save:hover, .file-confirm-actions .file-confirm-unique:hover {
            background: #ededed;
        }

        .notification-message {
            color: inherit;
            overflow-wrap: anywhere;
            white-space: pre-wrap;
        }

        .notification.show {
            animation: notifyIn 0.14s ease-out both;
        }

        .notification.hide {
            animation: notifyOut 0.12s ease-in both;
        }

        @keyframes notifyIn {
            from {
                opacity: 0;
                transform: translate(-50%, 4px);
            }
            to {
                opacity: 1;
                transform: translate(-50%, 0);
            }
        }

        @keyframes notifyOut {
            0% {
                opacity: 1;
                transform: translate(-50%, 0);
            }
            100% {
                opacity: 0;
                transform: translate(-50%, 4px);
            }
        }

        .files-container-wrapper.collapsed {
            max-height: 0;
            padding-top: 0;
            padding-bottom: 0;
        }

        .collapse-icon {
            transition: transform 0.16s ease-out;
        }

        .rotated {
            transform: rotate(90deg);
        }

        .main-background, .settings-background, .hub-background {
            position: absolute;
            inset: 30px 0 0;
            contain: layout;
        }

        .view-inactive {
            visibility: hidden;
            pointer-events: none;
        }

        .main-background {
            display: flex;
            flex-grow: 1;
            min-width: 0;
            box-sizing: border-box;
            overflow: hidden;
        }

        .settings-background {
            display: flex;
            background-color: #242424;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale; 
        }
        
        .settings-page {
            width: 100%;
            max-width: 760px;
            height: 100%;
            margin: 0 auto;
            box-sizing: border-box;
            padding: 20px 24px 28px;
            overflow-x: hidden;
            overflow-y: auto;
        }

        .settings-rail {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 20px;
        }

        .page-title {
            margin: 0;
            color: #eeeeee;
            font-size: 17px;
            font-weight: 600;
        }

        .settings-section {
            margin-bottom: 20px;
        }

        .settings-section-title {
            margin: 0 0 8px 2px;
            color: #9d9d9d;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }

        .settings-card {
            overflow: hidden;
            border: 1px solid #383838;
            border-radius: 8px;
            background-color: #2b2b2b;
        }

        .setting-option {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 20px;
            padding: 13px 15px;
            border-bottom: 1px solid #353535;
        }

        .setting-option:last-child {
            border-bottom: 0;
        }

        .settings-option-info {
            display: flex;
            flex-direction: column;
            gap: 4px;
            min-width: 0;
        }

        .settings-title {
            color: #e4e4e4;
            font-size: 13px;
            font-weight: 500;
            line-height: 1.3;
        }

        .settings-description {
            color: #969696;
            font-size: 11px;
            font-weight: 400;
            line-height: 1.4;
        }

        .settings-option-button-1 {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex: none;
            height: 28px;
            padding: 0 12px;
            border: 1px solid #4c4c4c;
            border-radius: 5px;
            background-color: #383838;
            color: #e2e2e2;
            font-family: inherit;
            font-size: 11px;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.12s ease, border-color 0.12s ease;
        }

        .settings-option-button-1:hover {
            background-color: #454545;
            border-color: #626262;
        }

        .settings-option-button-1:active {
            background-color: #313131;
        }

        .settings-option-button-2 {
            position: relative;
            flex: none;
            width: 34px;
            height: 20px;
            padding: 0;
            border: 1px solid #595959;
            border-radius: 999px;
            background-color: #3d3d3d;
            cursor: pointer;
            transition: background-color 0.15s ease, border-color 0.15s ease;
        }

        .settings-option-button-2::after {
            content: '';
            position: absolute;
            top: 2px;
            left: 2px;
            width: 14px;
            height: 14px;
            border-radius: 50%;
            background-color: #bdbdbd;
            transition: transform 0.15s ease, background-color 0.15s ease;
        }

        .settings-option-button-2:hover {
            border-color: #727272;
        }

        .settings-option-button-2.on {
            background-color: #3f9162;
            border-color: #50a974;
        }

        .settings-option-button-2.on:hover {
            background-color: #48a16d;
            border-color: #5db886;
        }

        .settings-option-button-2.on::after {
            background-color: #ffffff;
            transform: translateX(14px);
        }

        .settings-option-slider {
            display: flex;
            align-items: center;
            flex: none;
            gap: 10px;
        }

        .settings-option-button-3 {
            -webkit-appearance: none;
            appearance: none;
            width: 120px;
            height: 4px;
            border-radius: 4px;
            background: #464646;
            outline: none;
            cursor: pointer;
        }

        .settings-option-button-3::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #d2d2d2;
            cursor: pointer;
            transition: background-color 0.12s ease;
        }

        .settings-option-button-3::-webkit-slider-thumb:hover {
            background: #ffffff;
        }

        .slider-value {
            min-width: 30px;
            color: #d8d8d8;
            font-size: 11px;
            font-weight: 500;
            font-variant-numeric: tabular-nums;
            text-align: right;
        }

        .hub-background {
            display: flex;
            flex-direction: column;
            gap: 10px;
            box-sizing: border-box;
            padding: 14px 16px 12px;
            background-color: #242424;
        }

        .hub-toolbar {
            display: flex;
            align-items: center;
            flex: none;
            flex-wrap: wrap;
            gap: 8px;
        }

        .ui-dropdown {
            position: relative;
            flex: none;
            z-index: 1;
        }

        .ui-dropdown.open {
            z-index: 6000;
        }

        #hubProviderDropdown, #hubSortDropdown {
            width: auto;
        }

        .ui-dropdown-trigger {
            display: flex;
            align-items: center;
            justify-content: flex-start;
            gap: 5px;
            width: auto;
            height: 31px;
            padding: 0 10px;
            box-sizing: border-box;
            border: 1px solid #3d3d3d;
            border-radius: 6px;
            background-color: #2b2b2b;
            color: #e6e6e6;
            font-family: inherit;
            font-size: 12px;
            font-weight: 500;
            cursor: pointer;
            outline: none;
            transition: background-color 0.12s ease, border-color 0.12s ease;
        }

        .ui-dropdown-trigger:hover {
            background-color: #323232;
            border-color: #525252;
        }

        .ui-dropdown.open .ui-dropdown-trigger,
        .ui-dropdown-trigger:focus-visible {
            background-color: #323232;
            border-color: #6a6a6a;
        }

        .ui-dropdown-label {
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .ui-dropdown-chevron {
            margin-left: 0;
            width: 12px;
            height: 13px;
            flex: none;
            color: #b5b5b5;
            transform: rotate(0deg);
            transform-origin: center;
            transition: transform 0.18s cubic-bezier(0.2, 0.8, 0.2, 1), color 0.12s ease;
        }

        .ui-dropdown.open .ui-dropdown-chevron {
            color: #ffffff;
            transform: rotate(90deg);
        }

        .ui-dropdown-menu {
            position: absolute;
            top: calc(100% + 6px);
            left: 0;
            z-index: 6000;
            width: max-content;
            min-width: 100%;
            max-width: 240px;
            max-height: 240px;
            margin: 0;
            padding: 4px;
            box-sizing: border-box;
            overflow-y: auto;
            border: 1px solid #434343;
            border-radius: 7px;
            background-color: #2b2b2b;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.24);
            opacity: 0;
            visibility: hidden;
            transform: translateY(-5px) scale(0.98);
            transform-origin: top center;
            pointer-events: none;
            transition: opacity 0.13s ease, transform 0.17s cubic-bezier(0.2, 0.8, 0.2, 1), visibility 0s linear 0.17s;
        }

        .ui-dropdown.align-right .ui-dropdown-menu {
            right: 0;
            left: auto;
            transform-origin: top right;
        }

        .ui-dropdown.open .ui-dropdown-menu {
            opacity: 1;
            visibility: visible;
            transform: translateY(0) scale(1);
            pointer-events: auto;
            transition: opacity 0.14s ease, transform 0.18s cubic-bezier(0.2, 0.8, 0.2, 1), visibility 0s linear 0s;
        }

        .ui-dropdown-option {
            display: flex;
            align-items: center;
            width: 100%;
            padding: 7px 10px;
            border: 0;
            border-radius: 4px;
            background: transparent;
            color: #cfcfcf;
            font-family: inherit;
            font-size: 12px;
            text-align: left;
            white-space: nowrap;
            cursor: pointer;
            transition: background-color 0.1s ease, color 0.1s ease;
        }

        .ui-dropdown-option.selected {
            background-color: #404040;
            color: #ffffff;
            font-weight: 500;
        }

        .ui-dropdown-option:hover,
        .ui-dropdown-option.highlighted {
            background-color: #383838;
            color: #ffffff;
        }

        .hub-search {
            flex: 1;
            min-width: 140px;
            height: 31px;
            padding: 0 11px;
            box-sizing: border-box;
            border: 1px solid #3d3d3d;
            border-radius: 6px;
            background-color: #2b2b2b;
            color: #e8e8e8;
            font-family: inherit;
            font-size: 12px;
            outline: none;
        }

        .hub-search::placeholder {
            color: #7d7d7d;
        }

        .hub-search:focus {
            border-color: #5c5c5c;
        }

        .hub-action-btn {
            height: 31px;
            flex: none;
            padding: 0 12px;
            border: 1px solid #474747;
            border-radius: 6px;
            background-color: #383838;
            color: #e6e6e6;
            font-family: inherit;
            font-size: 12px;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.12s ease, border-color 0.12s ease;
        }

        .hub-action-btn:hover:not(:disabled) {
            background-color: #464646;
            border-color: #5e5e5e;
        }

        .hub-action-btn:disabled {
            opacity: 0.55;
            cursor: default;
        }

        .hub-action-btn[hidden] {
            display: none;
        }

        .hub-grid.loading {
            opacity: 0.55;
            pointer-events: none;
        }

        .hub-grid {
            transition: opacity 0.12s ease;
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
            grid-auto-rows: 296px;
            align-content: start;
            flex: 1;
            min-height: 0;
            gap: 12px;
            padding-right: 4px;
            overflow-x: hidden;
            overflow-y: auto;
        }

        .hub-status-box {
            display: flex;
            grid-column: 1 / -1;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 10px;
            padding: 42px 20px;
            color: #8f8f8f;
            font-size: 12px;
            text-align: center;
        }

        .hub-card {
            display: flex;
            flex-direction: column;
            height: 100%;
            min-width: 0;
            overflow: hidden;
            border: 1px solid #383838;
            border-radius: 8px;
            background-color: #2b2b2b;
            transition: border-color 0.12s ease;
        }

        .hub-card:hover {
            border-color: #4d4d4d;
        }

        .hub-card-media {
            position: relative;
            width: 100%;
            height: 124px;
            flex: none;
            overflow: hidden;
            background-color: #232323;
        }

        .hub-card-media img {
            position: relative;
            z-index: 1;
            display: block;
            width: 100%;
            height: 100%;
            object-fit: cover;
        }

        .hub-card-fallback {
            position: absolute;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #525252;
        }

        .hub-card-fallback svg {
            width: 28px;
            height: 28px;
        }

        .hub-card-body {
            display: flex;
            flex: 1;
            min-height: 0;
            flex-direction: column;
            gap: 6px;
            padding: 10px 12px 11px;
        }

        .hub-card-title {
            display: -webkit-box;
            height: 32px;
            flex: none;
            overflow: hidden;
            color: #eaeaea;
            font-size: 12px;
            font-weight: 600;
            line-height: 16px;
            overflow-wrap: anywhere;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 2;
        }

        .hub-card-tags {
            display: flex;
            flex: none;
            flex-wrap: nowrap;
            height: 19px;
            overflow: hidden;
            gap: 4px;
        }

        .hub-tag {
            flex: none;
            max-width: 46%;
            padding: 2px 6px;
            overflow: hidden;
            border-radius: 4px;
            background-color: #363636;
            color: #bdbdbd;
            font-size: 10px;
            line-height: 1.3;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .hub-tag.key {
            background-color: #3a352b;
            color: #d8c28a;
        }

        .hub-card-desc {
            display: -webkit-box;
            height: 48px;
            flex: none;
            overflow: hidden;
            color: #9d9d9d;
            font-size: 11px;
            line-height: 16px;
            overflow-wrap: anywhere;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 3;
        }

        .hub-card-actions {
            display: flex;
            flex: none;
            gap: 6px;
            margin-top: auto;
            padding-top: 0;
        }

        .hub-card-btn {
            flex: 1;
            height: 28px;
            border: 1px solid #4a4a4a;
            border-radius: 5px;
            background-color: #383838;
            color: #e2e2e2;
            font-family: inherit;
            font-size: 11px;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.12s ease, border-color 0.12s ease;
        }

        .hub-card-btn:hover:not(:disabled) {
            background-color: #474747;
            border-color: #626262;
        }

        .hub-card-btn.primary {
            background-color: #464646;
            border-color: #5f5f5f;
            color: #ffffff;
        }

        .hub-card-btn.primary:hover:not(:disabled) {
            background-color: #545454;
            border-color: #7a7a7a;
        }

        .hub-card-btn:disabled {
            opacity: 0.55;
            cursor: default;
        }

        .hub-pagination {
            display: flex;
            align-items: center;
            justify-content: center;
            flex: none;
            gap: 5px;
            min-height: 30px;
        }

        .hub-pagination[hidden] {
            display: none;
        }

        .hub-page-numbers {
            display: flex;
            align-items: center;
            gap: 4px;
        }

        .hub-page-btn {
            height: 28px;
            min-width: 28px;
            padding: 0 8px;
            border: 1px solid #3d3d3d;
            border-radius: 5px;
            background-color: #2b2b2b;
            color: #cfcfcf;
            font-family: inherit;
            font-size: 11px;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.12s ease, border-color 0.12s ease, color 0.12s ease;
        }

        .hub-page-btn:hover:not(:disabled):not(.active) {
            background-color: #383838;
            border-color: #565656;
        }

        .hub-page-btn.active {
            background-color: #404040;
            border-color: #6a6a6a;
            color: #ffffff;
            font-weight: 600;
        }

        .hub-page-btn:disabled {
            opacity: 0.45;
            cursor: default;
        }

        .hub-page-ellipsis {
            padding: 0 2px;
            color: #7c7c7c;
            font-size: 12px;
        }

        .left-container-handle {
            position: absolute;
            width: 6px;
            height: 100%;
            z-index: 99999;
            right: 0;
            cursor: e-resize
        }

        .handle {
            position: absolute;
            width: 6px;
            height: 6px;
            z-index: 99999;
        }
        #top-left-handle { top: 0; left: 0; cursor: nw-resize; z-index: 999999; }
        #top-right-handle { top: 0; right: 0; cursor: ne-resize; z-index: 999999; }
        #bottom-left-handle { bottom: 0; left: 0; cursor: sw-resize; z-index: 999999; }
        #bottom-right-handle { bottom: 0; right: 0; cursor: se-resize; z-index: 999999; }
        #left-handle { height: 100%; top: 50%; left: 0; transform: translateY(-50%); cursor: w-resize; }
        #right-handle { height: 100%; top: 50%; right: 0; transform: translateY(-50%); cursor: e-resize; }
        #top-handle { width: 100%; top: 0; left: 50%; transform: translateX(-50%); cursor: n-resize; }
        #bottom-handle { width: 100%; bottom: 0; left: 50%; transform: translateX(-50%); cursor: s-resize; }
        
        .seperator {
            background-color: rgb(138, 138, 138);
            width: 5px;
            height: 5px;
            border-radius: 50%;
        }

        /* The two layouts share native buttons, editor models and file state. */
        .capsule, .window-button {
            font: inherit;
            color: inherit;
            background: transparent;
            border: none;
            padding: 0;
            cursor: pointer;
        }
        .action-buttons > button, #attach { box-sizing: content-box; }
        .action-buttons > button { border: 1px solid #3d3d3d; }
        .actions { order: -1; }
        .status-holder .holder { flex-direction: row-reverse; }
        #newTab svg { width: 100%; height: 100%; }
        .left-drag-bar svg, .icon-container span, #attach span, #filesToggle, #newTab span,
        .settings-rail nav, .settings-rail svg, .settings-section-title svg, #themePanel,
        .hub-toolbar .page-title, .hub-query svg, .context-item svg, .notice-symbol,
        .file-confirm-body > svg { display: none; }
        .hub-query { display: flex; flex: 1; }
        .layout-switch { margin-left: auto; margin-right: 8px; }
        .left-container { max-width: 45%; }
    </style>
    <style id="capsuleStyles">
        body, html {
            --header: 40px;
            height: 100%;
            margin: 0;
            background-color: var(--shell, #303030);
            color-scheme: var(--scheme, dark);
        }

        body {
            display: flex;
            flex-direction: row;
            background-color: var(--shell, #303030);
            color: var(--text, #e2e2e2);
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
            background-color: var(--shell, #303030);
            border-radius: 5px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: var(--hover, #3b3b3b);
        }


        .left-container {
            position: relative;
            display: flex;
            flex-direction: column;
            background-color: var(--sidebar, #282828);
            width: 218px;
            height: 100%;
            max-width: 40%;
            margin-right: 0;
            border-right: 1px solid var(--line, #343434);
            border-radius: 0;
            flex: none;
            overflow: hidden;
        }

        .left-container[hidden] { display: none; }

        .bottom-left-container {
            flex: 1;
            min-height: 0;
            overflow-y: auto;
            margin-top: 8px;
            padding: 0 12px 10px;
            font-weight: 500;
        }

        .folder-section {
            margin-bottom: 6px;
        }

        .folder-section + .folder-section {
            border-top: 1px solid var(--line, #343434);
            padding-top: 6px;
        }

        .folder-header {
            display: flex;
            align-items: center;
            height: 28px;
            padding: 0 8px;
            gap: 7px;
            border-radius: 5px;
            color: var(--muted, #b6b6b6);
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            cursor: pointer;
            user-select: none;
            transition: background-color 0.12s ease, color 0.12s ease;
        }

        .folder-header:hover {
            background-color: var(--hover, #2f2f2f);
            color: var(--text);
        }

        .folder-header > img, .folder-header > svg:first-child {
            width: 14px;
            height: 14px;
            flex: none;
            opacity: 0.65;
        }

        .folder-arrow {
            margin-left: auto;
            width: 13px;
            height: 13px;
            flex: none;
            opacity: 0.55;
            transition: transform 0.2s ease, opacity 0.12s ease;
        }

        .folder-header:hover .folder-arrow {
            opacity: 0.9;
        }

        .files-container-wrapper {
            position: relative;
            max-height: 170px;
            overflow: hidden;
            overflow-y: auto;
            padding: 2px 0 4px;
        }

        .files-container {
            overflow: visible;
            margin-top: 0;
        }

        .file-wrapper {
            width: 100%;
            border-radius: 5px;
            transition: background-color 0.12s ease;
        }

        .file-wrapper:hover {
            background-color: var(--hover, #2f2f2f);
        }

        .file {
            display: flex;
            align-items: center;
            width: 100%;
            box-sizing: border-box;
            padding: 5px 8px 5px 15px;
            border-radius: 5px;
            font-size: 12px;
            font-weight: 400;
            color: var(--text, #c4c4c4);
            cursor: pointer;
            overflow: hidden;
            transition: color 0.12s ease;
        }

        .file-wrapper:hover .file {
            color: var(--text);
        }

        .file > img, .file > span > svg {
            width: 14px;
            height: 14px;
            margin-right: 8px;
            flex: none;
            opacity: 0.5;
        }

        .file > span:first-child {
            display: inline-flex;
            align-items: center;
            flex: none;
        }

        .file-name {
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .files-empty {
            padding: 6px 15px 7px;
            color: var(--muted);
            font-size: 11px;
            font-weight: 400;
        }

        .main-container {
            flex: 1;
            min-width: 0;
            display: flex;
            flex-direction: column;
        }

        .tabs-wrapper {
            display: flex;
            align-items: center;
            flex: none;
            box-sizing: border-box;
            padding: 3px 10px;
            gap: 6px;
            height: 36px;
            background: var(--editor, #242424);
            border-radius: 0;
            border-bottom: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 6%, transparent);
        }

        .tabs-gradient-wrapper {
            display: flex;
            align-items: center;
            flex: 1;
            min-width: 0;
            height: 100%;
            overflow: hidden;
        }

        .tabs-container {
            display: flex;
            width: 100%;
            align-items: center;
            gap: 4px;
            height: 100%;
            overflow-y: hidden;
            overflow-x: auto;
            position: relative;
            scrollbar-width: none;
            overflow-anchor: none;
        }

        .tabs-container::-webkit-scrollbar {
            display: none;
        }

        .tab {
            position: relative;
            display: flex;
            align-items: center;
            gap: 7px;
            height: 28px;
            min-width: 0;
            max-width: 190px;
            padding: 0 7px 0 10px;
            box-sizing: border-box;
            flex: none;
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 4px;
            color: var(--muted, #b6b6b6);
            font-size: 12px;
            font-weight: 500;
            white-space: nowrap;
            user-select: none;
            cursor: pointer;
            transition: background-color 0.12s ease, color 0.12s ease, border-color 0.12s ease;
        }

        .tab:hover {
            background-color: var(--hover, #2b2b2b);
            color: var(--text);
        }

        .tab.active {
            background-color: color-mix(in srgb, var(--text, #e2e2e2) 8%, var(--editor, #242424));
            border-color: color-mix(in srgb, var(--text, #e2e2e2) 5%, transparent);
            color: var(--text, #f2f2f2);
            box-shadow: none;
        }

        .tab > img, .tab > svg:not(.close-tab) {
            width: 13px;
            height: 13px;
            flex: none;
            opacity: 0.45;
        }

        .tab.active > img, .tab.active > svg:not(.close-tab) {
            opacity: 0.8;
        }

        .tab > span {
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .tab > svg.close-tab {
            width: 18px;
            height: 18px;
            padding: 4px;
            box-sizing: border-box;
            margin-left: 1px;
            flex: none;
            border-radius: 4px;
            cursor: pointer;
            opacity: 0;
            transition: opacity 0.12s ease, background-color 0.12s ease, color 0.12s ease;
        }

        .tab:hover > svg.close-tab,
        .tab.active > svg.close-tab {
            opacity: 0.5;
        }

        .tab > svg.close-tab:hover {
            opacity: 1;
            background-color: var(--hover, #464646);
            color: var(--text);
        }

        .tab.unsaved::after {
            content: '';
            position: absolute;
            right: 14px;
            top: 50%;
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: var(--text, #cfcfcf);
            transform: translateY(-50%);
            pointer-events: none;
            transition: opacity 0.12s ease;
        }

        .tab.unsaved > svg.close-tab {
            opacity: 0;
        }

        .tab.unsaved:hover::after {
            opacity: 0;
        }

        .tab.unsaved:hover > svg.close-tab {
            opacity: 0.6;
        }

        .tab.unsaved > svg.close-tab:hover {
            opacity: 1;
        }

        .editor-container {
            flex: 1;
            min-height: 0;
            overflow: hidden;
            background: var(--editor, #242424);
            border-radius: 0;
        }

        .drag, .left-drag-bar, .top-navigation, .actions, .holder {
            display: flex;
            align-items: center;
            user-select: none;
        }

        .drag {
            position: absolute;
            inset: 0 0 auto;
            height: var(--header);
            box-sizing: border-box;
            padding: 0 8px 0 12px;
            justify-content: space-between;
            touch-action: none;
            background: var(--editor, #242424);
            border-bottom: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 6%, transparent);
        }

        .left-drag-bar { gap: 8px; }
        .left-drag-bar h2 { font-size: 13px; font-weight: 600; letter-spacing: -.3px; margin: 0; }
        .left-drag-bar > svg { width: 19px; height: 22px; opacity: .85; }
        #version_app { color: var(--muted, #b6b6b6); font-size: 11px; }
        .top-island { position: absolute; left: 50%; transform: translateX(-50%); }
        .top-navigation { background: transparent; padding: 0; border-radius: 0; gap: 2px; }
        .window-controls {
            display: flex;
            align-items: center;
            gap: 3px;
            padding: 0;
            flex: none;
            border-radius: 0;
            background: transparent;
        }
        .window-button {
            display: grid;
            place-items: center;
            width: 32px;
            height: 30px;
            border-radius: 3px;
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

        .capsule {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex: none;
            height: 28px;
            padding: 0 11px;
            color: var(--text, #e2e2e2);
            font: 600 12px Inter, system-ui, sans-serif;
            background: transparent;
            border: none;
            border-radius: 3px;
            cursor: pointer;
            transition: background-color .16s ease, color .16s ease;
        }


        .capsule svg { width: 17px; height: 17px; flex: none; }
        .capsule:hover { background: var(--hover, #383838); }
        .capsule.active, .capsule[aria-expanded="true"] { background: var(--active, #454545); }
        .top-navigation .capsule { color: var(--muted, #b6b6b6); padding-inline: 10px; }
        .top-navigation .capsule.active {
            background: color-mix(in srgb, var(--text, #e2e2e2) 7%, transparent);
            color: var(--text, #e2e2e2);
        }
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

        #execute { background: transparent; color: var(--text, #e2e2e2); padding: 0 10px; }
        #execute:hover { background: var(--hover, #383838); }
        .actions {
            flex: none;
            height: 28px;
            gap: 2px;
            padding: 0 6px 0 12px;
            background: var(--editor, #242424);
            border-top: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 6%, transparent);
            color: var(--muted, #b6b6b6);
        }
        .holder { margin-right: auto; gap: 7px; font-size: 11px; font-weight: 500; }
        .actions .capsule { height: 24px; padding-inline: 8px; color: var(--muted, #b6b6b6); }
        .actions .capsule:hover { color: var(--text, #e2e2e2); }
        .actions .capsule svg { width: 16px; height: 16px; }
        .actions .capsule > span { display: none; }
        .tabs-wrapper > .capsule { height: 28px; }

        .status {
            width: 7px;
            height: 7px;
            flex: none;
            background-color: var(--error, #ff4545);
            border-radius: 50%;
            transition: background-color 0.25s ease;
        }

        .status.on {
            background-color: var(--success, #7dffa8);
        }

        .status.waiting {
            background-color: #ff9233;
        }

        .status.busy {
            background-color: #ffd644;
            animation: statusPulse 1s ease-in-out infinite;
        }

        @keyframes statusPulse {
            50% { opacity: 0.45; }
        }

        .status-label {
            white-space: nowrap;
        }

        .file-name-input {
            outline: none;
            border: 1px solid var(--line, #4a4a4a);
            border-radius: 4px;
            padding: 2px 6px;
            width: 110px;
            color: var(--text);
            background-color: var(--shell, #303030);
            font-family: inherit;
            font-size: 12px;
            min-width: 0;
            flex: 1;
        }

        .notification, .file-context-menu, .file-confirm-dialog {
            box-sizing: border-box;
            background: var(--popup);
            border: 1px solid var(--line);
            color: var(--text);
            box-shadow: 0 8px 26px #0004;
            font: 500 12px/1.5 Inter, system-ui, sans-serif;
        }
        .notification {
            position: fixed;
            z-index: 999999;
            left: 50%;
            bottom: 16px;
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 8px 18px 8px 9px;
            border-radius: 22px;
            width: max-content;
            max-width: min(460px, calc(100vw - 32px));
            pointer-events: none;
            transform: translateX(-50%);
        }
        .notice-symbol, .file-confirm-body > svg {
            display: grid;
            place-items: center;
            background: var(--button);
            border-radius: 50%;
            width: 26px;
            height: 26px;
            flex: none;
        }
        .success .notice-symbol { color: var(--success); }
        .warning .notice-symbol { color: var(--warning); }
        .error .notice-symbol, .context-item.danger { color: var(--error); }
        .file-context-menu {
            position: fixed;
            z-index: 1000000;
            min-width: 212px;
            max-width: calc(100vw - 16px);
            max-height: calc(100vh - 16px);
            overflow-y: auto;
            padding: 6px;
            border-radius: 19px;
        }
        .context-item {
            display: flex;
            align-items: center;
            gap: 10px;
            width: 100%;
            padding: 7px 11px;
            border: 0;
            border-radius: 18px;
            background: transparent;
            color: inherit;
            font: inherit;
            white-space: nowrap;
            cursor: pointer;
        }
        .context-item svg, .notice-symbol svg { width: 16px; height: 16px; }
        .context-item:hover:not(:disabled), .context-item:focus-visible {
            background: var(--hover);
            outline: none;
        }
        .context-item:disabled { opacity: .5; cursor: default; }
        .context-shortcut { margin-left: auto; padding-left: 18px; color: var(--muted); font-size: 11px; }
        .context-separator { height: 1px; margin: 5px 10px; background: var(--line); }
        .file-confirm-dialog {
            width: 384px;
            max-width: calc(100vw - 32px);
            max-height: calc(100vh - 32px);
            overflow: auto;
            padding: 22px;
            border-radius: 22px;
        }
        .file-confirm-dialog::backdrop { background: #0008; }
        .file-confirm-body > svg { padding: 9px; width: 21px; height: 21px; }
        .file-confirm-title { margin: 14px 0 6px; font-size: 17px; overflow-wrap: anywhere; }
        .file-confirm-description { margin: 0; color: var(--muted); overflow-wrap: anywhere; }
        .file-confirm-actions { display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 8px; margin-top: 22px; }
        .file-confirm-actions button {
            padding: 8px 15px;
            border: none;
            border-radius: 22px;
            background: var(--button);
            color: var(--text);
            font: inherit;
            cursor: pointer;
        }
        .file-confirm-actions button:hover { background: var(--hover); }
        .file-confirm-actions button:focus-visible { outline: 2px solid var(--text); outline-offset: 2px; }
        .file-confirm-actions :is(.file-confirm-delete,.file-confirm-overwrite) {
            background: var(--error);
            color: var(--accentText, #242424);
        }
        .file-confirm-actions :is(.file-confirm-save,.file-confirm-unique) {
            background: var(--accent);
            color: var(--accentText);
        }
        .file-confirm-actions button:not(.file-confirm-cancel):hover { filter: brightness(1.12); }
        body .monaco-menu-container > .monaco-scrollable-element,
        body .monaco-menu .monaco-action-bar.vertical, body .monaco-editor .suggest-widget,
        body .monaco-editor .monaco-hover, body .monaco-editor .find-widget,
        body .monaco-editor .quick-input-widget, body .monaco-quick-input-widget {
            border-radius: 15px;
            overflow: hidden;
        }
        body .monaco-menu .monaco-action-bar.vertical .action-menu-item,
        body .monaco-editor .suggest-widget .monaco-list-row { border-radius: 14px; }
        body .monaco-menu .monaco-action-bar.vertical .action-menu-item:not(.separator) { padding: 3px 8px; }
        body .monaco-menu .monaco-action-bar.vertical .action-label { font-size: 12px; }

        .notification-message {
            color: inherit;
            overflow-wrap: anywhere;
            white-space: pre-wrap;
        }

        .notification.show {
            animation: notifyIn 0.14s ease-out both;
        }

        .notification.hide {
            animation: notifyOut 0.12s ease-in both;
        }

        @keyframes notifyIn {
            from {
                opacity: 0;
                transform: translate(-50%, 4px);
            }
            to {
                opacity: 1;
                transform: translate(-50%, 0);
            }
        }

        @keyframes notifyOut {
            0% {
                opacity: 1;
                transform: translate(-50%, 0);
            }
            100% {
                opacity: 0;
                transform: translate(-50%, 4px);
            }
        }

        .files-container-wrapper.collapsed {
            max-height: 0;
            padding-top: 0;
            padding-bottom: 0;
        }

        .collapse-icon {
            transition: transform 0.16s ease-out;
        }

        .rotated {
            transform: rotate(90deg);
        }

        .main-background, .settings-background, .hub-background {
            position: absolute;
            inset: var(--header) 0 0;
            contain: layout;
        }

        .view-inactive {
            visibility: hidden;
            pointer-events: none;
        }

        .main-background {
            display: flex;
            flex-grow: 1;
            min-width: 0;
            box-sizing: border-box;
            overflow: hidden;
        }

        .settings-background {
            display: flex;
            background-color: var(--surface, #242424);
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale; 
        }
        
        .settings-page {
            box-sizing: border-box;
            display: grid;
            grid-template-columns: 184px minmax(0,1fr);
            grid-template-rows: minmax(0,1fr);
            gap: 20px;
            width: 100%;
            max-width: 1120px;
            margin: 0 auto;
            padding: 20px;
        }
        .settings-rail { display: flex; flex-direction: column; gap: 20px; }
        .settings-rail .page-title { margin: 8px 12px; }
        .settings-rail nav { display: grid; gap: 5px; }
        .settings-rail nav button, .theme-tools button {
            display: flex;
            align-items: center;
            justify-content: flex-start;
            gap: 9px;
            background: transparent;
            color: var(--text);
            border: 0;
            padding: 11px 14px;
            border-radius: 22px;
            cursor: pointer;
            font: 600 13px Inter, system-ui, sans-serif;
        }
        .settings-rail svg { width: 17px; height: 17px; }
        .settings-rail nav button:hover, .theme-tools button:hover { background: var(--hover); }
        .settings-rail nav button[aria-pressed=true] { background: var(--active); }
        .settings-rail #resetEditorSettings[hidden] { display: none; }
        .settings-rail #resetEditorSettings { margin-top: auto; justify-content: center; }
        .settings-page small {
            font-size: 10px;
            font-weight: 600;
            padding: 3px 8px;
            border-radius: 14px;
            background: var(--accent);
            color: var(--accentText);
        }
        .settings-rail small { margin-left: auto; }
        .settings-page .settings-section { overflow: auto; padding: 10px 20px; }
        .settings-page .settings-section-title { font-size: 16px; margin: 10px 0; }
        .settings-page .setting-option { padding: clamp(10px, calc(5vh - 12px), 18px) 0; }
        .settings-page .settings-description { font-size: 12px; }
        #themePanel:not([hidden]) { display: flex; flex-direction: column; gap: 10px; }
        .theme-tools, .theme-preview, .hub-toolbar { display: flex; align-items: center; gap: 8px; }
        #themePanel .settings-section-title { margin-right: auto; }
        .theme-tools button { font-size: 12px; padding: 8px 12px; background: var(--button); }
        .theme-tools button:disabled { opacity: .5; cursor: default; }
        /* Keep a recovery action legible even with matching foreground and background. */
        #themeUndo:focus-visible, #themeUndo:hover { color: #242424; background: #e2e2e2; }
        #themeSave, .theme-preview strong { background: var(--accent); color: var(--accentText); }
        #themeSave:hover:not(:disabled) { filter: brightness(1.1); }
        .theme-preview {
            background: var(--editor);
            padding: 12px 16px;
            color: var(--code);
            border-radius: 14px;
            font: 13px/1.65 monospace;
            justify-content: space-between;
        }
        .theme-preview strong { border-radius: 18px; font: 600 12px system-ui; padding: 7px 14px; }
        .theme-preview span { color: var(--numbers); margin-right: 10px; }
        .theme-preview b { color: var(--keyword); }
        .theme-preview i { color: var(--string); font-style: normal; }
        .theme-preview em { color: var(--functionName); font-style: normal; }
        .theme-preview u { color: var(--comment); text-decoration: none; }
        #themeFields { overflow: auto; padding: 0 6px 10px 0; }
        #themeFields::-webkit-scrollbar-thumb { background: var(--muted); }
        #themeFields h4 { margin: 10px 0; font-size: 13px; }
        .swatches { display: grid; grid-template-columns: repeat(auto-fit,minmax(216px,1fr)); gap: 6px; }
        .swatch {
            display: flex;
            align-items: center;
            gap: 6px;
            border-radius: 16px;
            background: var(--surface);
            padding: 6px 10px;
            font-size: 12px;
        }
        .swatch input[type=color] {
            cursor: pointer;
            width: 24px;
            height: 24px;
            border: 1px solid var(--line);
            padding: 0;
            border-radius: 50%;
            overflow: hidden;
            background: transparent;
        }
        .swatch input::-webkit-color-swatch-wrapper { padding: 0; }
        .swatch input::-webkit-color-swatch { border: none; border-radius: 50%; }
        .swatch input[type=text] {
            border: none;
            margin-left: auto;
            background: transparent;
            color: var(--muted);
            font: 12px monospace;
            width: 7.5ch;
        }
        .swatch input[aria-invalid=true] { outline: 1px solid var(--error); }
        .page-title {
            flex: none;
            margin: 0 8px 0 2px;
            font-size: 19px;
            letter-spacing: -.5px;
            font-weight: 600;
        }
        .settings-section {
            padding: 6px 16px;
            border-radius: 16px;
            background: var(--card, #2b2b2b);
        }
        .settings-section-title, .settings-option-button-1, .hub-query {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .settings-section-title { margin: 10px 0 6px; font-size: 14px; font-weight: 600; }
        .settings-section-title svg, .hub-query svg, .settings-option-button-1 svg {
            width: 16px;
            height: 16px;
            flex: none;
        }
        .setting-option {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            padding: 12px 0;
        }
        .setting-option + .setting-option { border-top: 1px solid var(--line, #383838); }
        .settings-option-info { display: grid; gap: 3px; }
        .settings-title { font-size: 13px; font-weight: 600; }
        .settings-description { font-size: 11px; color: var(--muted, #b6b6b6); line-height: 1.4; }
        .settings-option-button-1, .hub-action-btn, .hub-card-btn, .hub-page-btn, .ui-dropdown-trigger {
            border: none;
            border-radius: 20px;
            padding: 0 14px;
            background: var(--button, #383838);
            color: var(--text, #e2e2e2);
            font: 600 12px Inter, system-ui, sans-serif;
            height: 34px;
            cursor: pointer;
            transition: background-color .16s ease, color .16s ease;
        }
        .settings-option-button-1:hover, .ui-dropdown-trigger:hover, .hub-action-btn:hover:not(:disabled), .hub-page-btn:hover:not(:disabled):not(.active) {
            background: var(--hover, #454545);
        }
        .settings-page :focus-visible, .hub-background button:focus-visible {
            outline: 2px solid var(--text, #e2e2e2);
            outline-offset: 1px;
        }
        @media (max-height: 505px) {
            .settings-page { padding: 14px; gap: 12px; }
            .setting-option { padding: 8px 0; }
        }

        .settings-option-button-2 {
            position: relative;
            flex: none;
            width: 34px;
            height: 20px;
            padding: 0;
            border: 1px solid var(--line, #595959);
            border-radius: 999px;
            background-color: var(--active, #3d3d3d);
            cursor: pointer;
            transition: background-color 0.15s ease, border-color 0.15s ease;
        }

        .settings-option-button-2::after {
            content: '';
            position: absolute;
            top: 2px;
            left: 2px;
            width: 14px;
            height: 14px;
            border-radius: 50%;
            background-color: var(--muted, #bdbdbd);
            transition: transform 0.15s ease, background-color 0.15s ease;
        }

        .settings-option-button-2:hover {
            border-color: var(--line, #727272);
        }

        .settings-option-button-2.on { background: var(--accent); border-color: var(--accent); }
        .settings-option-button-2.on:hover { filter: brightness(1.12); }
        .settings-option-button-2.on::after { background: var(--accentText, #242424); transform: translateX(14px); }

        .settings-option-slider {
            display: flex;
            align-items: center;
            flex: none;
            gap: 10px;
        }

        .settings-option-button-3 {
            -webkit-appearance: none;
            appearance: none;
            width: clamp(88px, 12vw, 140px);
            height: 4px;
            border-radius: 4px;
            background: var(--line);
            outline: none;
            cursor: pointer;
        }

        .settings-option-button-3::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: var(--accent, #d2d2d2);
            cursor: pointer;
            transition: background-color 0.12s ease;
        }

        .settings-option-button-3::-webkit-slider-thumb:hover {
            filter: brightness(1.12);
        }

        .slider-value {
            background: var(--button, #383838);
            padding: 5px 8px;
            border-radius: 14px;
            color: var(--text, #e2e2e2);
            font-size: 11px;
            font-weight: 500;
            font-variant-numeric: tabular-nums;
            text-align: right;
        }

        .hub-background {
            display: flex;
            flex-direction: column;
            gap: 10px;
            box-sizing: border-box;
            padding: 14px 16px 12px;
            background-color: var(--surface, #242424);
        }

        .hub-toolbar { flex: none; }
        .hub-query {
            flex: 1;
            min-width: 0;
            height: 34px;
            padding: 0 14px;
            color: var(--muted, #b6b6b6);
            border-radius: 20px;
            background: var(--button, #303030);
        }
        .hub-query:focus-within { outline: 1px solid var(--muted, #b6b6b6); }
        .hub-search {
            flex: 1;
            min-width: 0;
            background: transparent;
            color: var(--text, #e2e2e2);
            border: none;
            outline: none;
            font: 12px Inter, system-ui, sans-serif;
        }
        .hub-search::placeholder { color: var(--muted, #b6b6b6); }

        .ui-dropdown {
            position: relative;
            flex: none;
            z-index: 1;
        }

        .ui-dropdown.open {
            z-index: 6000;
        }

        #hubProviderDropdown, #hubSortDropdown {
            width: auto;
        }

        .ui-dropdown-trigger { display: flex; align-items: center; gap: 10px; }
        .ui-dropdown.open .ui-dropdown-trigger { background: var(--active, #454545); }

        .ui-dropdown-label {
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .ui-dropdown-chevron {
            margin-left: 0;
            width: 12px;
            height: 13px;
            flex: none;
            color: var(--muted);
            transform: rotate(0deg);
            transform-origin: center;
            transition: transform 0.18s cubic-bezier(0.2, 0.8, 0.2, 1), color 0.12s ease;
        }

        .ui-dropdown.open .ui-dropdown-chevron {
            color: var(--text);
            transform: rotate(90deg);
        }

        .ui-dropdown-menu {
            position: absolute;
            top: calc(100% + 6px);
            left: 0;
            z-index: 6000;
            width: max-content;
            min-width: 100%;
            max-width: 240px;
            max-height: 240px;
            margin: 0;
            padding: 4px;
            box-sizing: border-box;
            overflow-y: auto;
            border: 1px solid var(--line, #434343);
            border-radius: 14px;
            background-color: var(--popup, #2b2b2b);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.24);
            opacity: 0;
            visibility: hidden;
            transform: translateY(-5px) scale(0.98);
            transform-origin: top center;
            pointer-events: none;
            transition: opacity 0.13s ease, transform 0.17s cubic-bezier(0.2, 0.8, 0.2, 1), visibility 0s linear 0.17s;
        }

        .ui-dropdown.align-right .ui-dropdown-menu {
            right: 0;
            left: auto;
            transform-origin: top right;
        }

        .ui-dropdown.open .ui-dropdown-menu {
            opacity: 1;
            visibility: visible;
            transform: translateY(0) scale(1);
            pointer-events: auto;
            transition: opacity 0.14s ease, transform 0.18s cubic-bezier(0.2, 0.8, 0.2, 1), visibility 0s linear 0s;
        }

        .ui-dropdown-option {
            display: flex;
            align-items: center;
            width: 100%;
            padding: 7px 10px;
            border: 0;
            border-radius: 12px;
            background: transparent;
            color: var(--text, #cfcfcf);
            font-family: inherit;
            font-size: 12px;
            text-align: left;
            white-space: nowrap;
            cursor: pointer;
            transition: background-color 0.1s ease, color 0.1s ease;
        }

        .ui-dropdown-option.selected {
            background-color: var(--active);
            color: var(--text);
            font-weight: 500;
        }

        .ui-dropdown-option:hover,
        .ui-dropdown-option.highlighted {
            background-color: var(--hover, #383838);
            color: var(--text);
        }

        .hub-background button:disabled { opacity: .5; cursor: default; }

        .hub-grid.loading {
            opacity: 0.55;
            pointer-events: none;
        }

        .hub-grid {
            transition: opacity 0.12s ease;
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
            grid-auto-rows: clamp(252px, calc(100vh - 180px), 300px);
            align-content: start;
            flex: 1;
            min-height: 0;
            gap: 12px;
            padding-right: 4px;
            overflow-x: hidden;
            overflow-y: auto;
        }

        .hub-status-box {
            display: flex;
            grid-column: 1 / -1;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 10px;
            padding: 0 20px;
            color: var(--muted, #b6b6b6);
            font-size: 12px;
            text-align: center;
        }

        .hub-card {
            display: flex;
            flex-direction: column;
            min-width: 0;
            padding: 7px;
            border-radius: 16px;
            background: var(--card, #303030);
            transition: background-color .16s ease;
        }
        .hub-card:hover { background: var(--hover, #353535); }
        .hub-card-media {
            position: relative;
            flex: 1;
            min-height: 0;
            overflow: hidden;
            border-radius: 11px;
            background: var(--surface, #242424);
        }

        .hub-card-media img {
            position: relative;
            z-index: 1;
            display: block;
            width: 100%;
            height: 100%;
            object-fit: cover;
        }

        .hub-card-fallback {
            position: absolute;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--muted, #969696);
        }

        .hub-card-fallback svg {
            width: 28px;
            height: 28px;
        }

        .hub-card-body {
            display: flex;
            flex-direction: column;
            height: 144px;
            padding: 10px 5px 5px;
            gap: 7px;
        }

        .hub-card-title {
            display: -webkit-box;
            height: 32px;
            flex: none;
            overflow: hidden;
            color: var(--text, #eaeaea);
            font-size: 13px;
            font-weight: 600;
            line-height: 16px;
            overflow-wrap: anywhere;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 2;
        }

        .hub-card-tags {
            display: flex;
            flex: none;
            flex-wrap: nowrap;
            height: 19px;
            overflow: hidden;
            gap: 4px;
        }

        .hub-tag {
            min-width: 0;
            max-width: 50%;
            padding: 2px 6px;
            overflow: hidden;
            border-radius: 12px;
            background-color: var(--active, #454545);
            color: var(--muted, #bdbdbd);
            font-size: 10px;
            line-height: 1.3;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        .hub-tag.key {
            background-color: #3a352b;
            color: #d8c28a;
        }

        .hub-card-desc {
            display: -webkit-box;
            height: 32px;
            flex: none;
            overflow: hidden;
            color: var(--muted, #b6b6b6);
            font-size: 11px;
            line-height: 16px;
            overflow-wrap: anywhere;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 2;
        }

        .hub-card-actions {
            display: flex;
            flex: none;
            gap: 6px;
            margin-top: auto;
            padding-top: 0;
        }

        .hub-card-btn { flex: 1; height: 30px; padding: 0 6px; background: var(--button); }
        .hub-card-btn:hover:not(:disabled) { background: var(--hover, #545454); }
        .hub-card-btn.primary, .hub-page-btn.active { background: var(--accent, #e2e2e2); color: var(--accentText, #242424); }
        .hub-card-btn.primary:hover:not(:disabled) { filter: brightness(1.12); }

        .hub-pagination {
            display: flex;
            align-items: center;
            justify-content: center;
            flex: none;
            gap: 5px;
            min-height: 30px;
        }

        .hub-pagination[hidden] {
            display: none;
        }

        .hub-page-numbers {
            display: flex;
            align-items: center;
            gap: 4px;
        }

        .hub-page-btn { min-width: 28px; height: 28px; padding: 0 8px; background: transparent; }
        .hub-page-nav { padding: 0 14px; background: var(--button, #383838); }
        .hub-page-ellipsis {
            padding: 0 2px;
            color: #7c7c7c;
            font-size: 12px;
        }

        .left-container-handle {
            position: absolute;
            width: 6px;
            height: 100%;
            z-index: 99999;
            right: 0;
            cursor: e-resize
        }

        .handle {
            position: absolute;
            width: 6px;
            height: 6px;
            z-index: 99999;
        }
        #top-left-handle { top: 0; left: 0; cursor: nw-resize; z-index: 999999; }
        #top-right-handle { top: 0; right: 0; cursor: ne-resize; z-index: 999999; }
        #bottom-left-handle { bottom: 0; left: 0; cursor: sw-resize; z-index: 999999; }
        #bottom-right-handle { bottom: 0; right: 0; cursor: se-resize; z-index: 999999; }
        #left-handle { height: 100%; top: 50%; left: 0; transform: translateY(-50%); cursor: w-resize; }
        #right-handle { height: 100%; top: 50%; right: 0; transform: translateY(-50%); cursor: e-resize; }
        #top-handle { width: 100%; top: 0; left: 50%; transform: translateX(-50%); cursor: n-resize; }
        #bottom-handle { width: 100%; bottom: 0; left: 50%; transform: translateX(-50%); cursor: s-resize; }
        
        .settings-background, .hub-background {
            bottom: 12px;
            border-radius: 16px;
            overflow: hidden;
        }
        #themePanel { padding: 10px 16px 14px; }
        #themePanel .theme-tools h3 { margin: 0 auto 0 0; }
        #themePanel [hidden] { display: none; }
        .theme-tabs, .image-actions, .theme-footer, .library-row {
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .theme-tabs, .theme-footer, .theme-tools, .theme-preview { flex: none; }
        #themePanel :is(.theme-tabs,.image-actions,.theme-footer,.library-row) button,
        #presetList button, #themeName {
            min-width: 0;
            border: 0;
            padding: 8px 12px;
            border-radius: 20px;
            color: var(--text);
            background: var(--button);
            font: 600 12px Inter, system-ui, sans-serif;
            cursor: pointer;
        }
        #themePanel .theme-tabs button { background: transparent; padding: 7px 10px; }
        #themePanel .theme-tabs button[aria-pressed=true] { background: var(--active); }
        #themePanel :is(.theme-tabs,.image-actions,.theme-footer,.library-row,#presetList) button:hover:not(:disabled) {
            background: var(--hover);
        }
        #themePanel button:disabled { opacity: .5; cursor: default; }
        #themeImport { margin-left: auto; }
        #themePanel .theme-tabs :is(#themeImport,#themeExport) { background: var(--surface); }
        #themePanel .theme-tabs :is(#themeImport,#themeExport):hover { background: var(--hover); }
        #themeName { flex: 1; cursor: text; background: var(--surface); padding-left: 15px; }
        #themeName::placeholder { color: var(--muted); }
        #themePanel .theme-footer #themeCopy { padding-inline: 19px; }
        .theme-scroll { flex: 1; overflow: auto; min-height: 0; padding: 0 5px 0 2px; }
        .theme-scroll::-webkit-scrollbar-thumb { background: var(--muted); }
        .theme-scroll h4 { font-size: 12px; margin: 6px 0 9px; }
        #savedList, #themeImage { font-size: 12px; color: var(--muted); }
        #presetList { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 7px; margin-bottom: 14px; }
        #presetList button, #themePanel .library-row button:first-child {
            display: flex;
            align-items: center;
            gap: 10px;
            background: var(--surface);
            height: 42px;
        }
        #themePanel button[data-selected=true] {
            box-shadow: inset 0 0 0 1px var(--accent);
        }
        #themePanel button[data-selected=true]::after {
            content: '✓';
            color: var(--accent);
            margin-left: auto;
        }
        .preset-dots { display: flex; padding-left: 4px; }
        .preset-dots i { width: 14px; height: 14px; border-radius: 50%; border: 1px solid var(--surface); margin-left: -4px; }
        .library-row { margin: 4px 0; }
        .library-row button:first-child { flex: 1; overflow-wrap: anywhere; text-align: left; }
        .image-actions { gap: 12px; margin: 12px 0; }
        #imageDim { accent-color: var(--accent); flex: 1; }
        #dimValue { width: 5ch; }
        #themePanel .theme-preview { padding: 7px 13px; }
        .theme-preview, .editor-container { position: relative; isolation: isolate; }
        .with-wallpaper .editor-container::before, .with-wallpaper .theme-preview::before {
            content: "";
            position: absolute;
            inset: 0;
            z-index: -1;
            background: var(--wallpaper) center / cover no-repeat;
            opacity: var(--image-opacity);
            border-radius: inherit;
            pointer-events: none;
        }
        .with-wallpaper .editor-container :is(.monaco-editor,.monaco-editor-background,.margin) {
            background-color: transparent !important;
        }
        @media (max-height: 490px) {
            #themePanel:not([hidden]) { gap: 6px; }
            #presetList button { height: 36px; }
        }
        .seperator { display: none; }
        /* New UI settings. Keep navigation and content moving independently. */
        @keyframes settingsEnter {
            from { opacity: 0; transform: translateY(8px); }
            to { opacity: 1; transform: none; }
        }
        @keyframes settingsReveal {
            from { opacity: .35; transform: translateX(10px); }
            to { opacity: 1; transform: none; }
        }
        @keyframes presetSelected {
            from { opacity: 0; transform: scale(.55); }
            to { opacity: 1; transform: scale(1); }
        }
        @media (prefers-reduced-motion: no-preference) {
            .settings-background:not(.view-inactive, .reduce-motion) .settings-page {
                animation: settingsEnter 220ms cubic-bezier(.2,.75,.25,1);
            }
            .settings-background:not(.reduce-motion) .settings-section:not([hidden]),
            .settings-background:not(.reduce-motion) #themePanel > :is(.theme-scroll, #themeFields, .theme-preview):not([hidden]) {
                animation: settingsReveal 190ms cubic-bezier(.2,.75,.25,1);
            }
            .settings-background:not(.reduce-motion) .settings-rail nav {
                position: relative;
                isolation: isolate;
                grid-auto-rows: 1fr;
            }
            .settings-background:not(.reduce-motion) .settings-rail nav::before {
                content: "";
                position: absolute;
                inset: 0;
                height: calc((100% - 15px) / 4);
                border-radius: 22px;
                background: var(--active);
                pointer-events: none;
                z-index: -1;
                transition: transform 240ms cubic-bezier(.2,.8,.2,1);
            }
            .settings-rail nav:has([aria-controls="editorPanel"][aria-pressed=true])::before {
                transform: translateY(calc(100% + 5px));
            }
            .settings-rail nav:has([aria-controls="themePanel"][aria-pressed=true])::before {
                transform: translateY(calc(300% + 15px));
            }
            .settings-background:not(.reduce-motion) .settings-rail nav button[aria-pressed=true] {
                background: transparent;
            }
            .settings-background:not(.reduce-motion) :is(.settings-rail, #themePanel) button {
                transition: transform 140ms ease, background-color 160ms ease, box-shadow 160ms ease;
            }
            .settings-background:not(.reduce-motion) #presetList button:hover {
                transform: translateY(-2px);
            }
            .settings-background:not(.reduce-motion) :is(.settings-rail, #themePanel) button:active:not(:disabled) {
                transform: scale(.97);
            }
            .settings-background:not(.reduce-motion) #themePanel button[data-selected=true]::after {
                animation: presetSelected 180ms ease-out;
            }
        }
        @media (prefers-reduced-motion: reduce) {
            .settings-page *, .settings-page *::after { transition: none !important; }
        }

        .settings-rail nav:has([aria-controls="effectsPanel"][aria-pressed=true])::before {
            transform: translateY(calc(200% + 10px));
        }
        .season-picker { display: flex; gap: 5px; margin: 12px 0; }
        .season-picker button {
            flex: 1;
            border: none;
            border-radius: 20px;
            padding: 8px;
            color: var(--text);
            background: var(--button);
            font: 600 12px Inter, system-ui, sans-serif;
            cursor: pointer;
        }
        .season-picker button:hover { background: var(--hover); }
        .season-picker button[aria-pressed=true] { background: var(--accent); color: var(--accentText); }
        #seasonPreview {
            position: relative;
            height: clamp(70px, 17vh, 160px);
            border-radius: 14px;
            overflow: hidden;
        }
        .season-control {
            display: flex;
            align-items: center;
            gap: 12px;
            font-size: 13px;
            font-weight: 600;
            padding: 9px 0;
        }
        .season-control input { width: 45%; margin-left: auto; accent-color: var(--accent); }
        .season-control output { width: 52px; color: var(--muted); font-size: 12px; text-align: right; }
        .season-layer {
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
        }
        .editor-container > .season-layer { z-index: -1; opacity: .52; }
        .editor-container.has-season :is(.monaco-editor, .monaco-editor-background, .margin) {
            background-color: transparent !important;
        }
        .action-buttons, .status-holder { display: contents; }
        .holder { order: -1; }
        #attach { order: 1; }
        .layout-switch { justify-content: center; }
        .settings-rail #resetEditorSettings { margin-top: 0; }
        .settings-rail .layout-switch { margin-top: auto; }
    </style>
    <style>
        #layoutPicker {
            position: fixed;
            inset: 0;
            z-index: 99;
            background: #242424;
            color: #e2e2e2;
            font: 14px Inter, system-ui, sans-serif;
            text-align: center;
            overflow: auto;
        }
        #layoutPicker:not([hidden]) { display: grid; place-items: center; }
        .layout-options { width: min(90%, 1050px); padding: 38px 0 20px; }
        .layout-options h1 { margin: 0; font-size: 24px; letter-spacing: -.65px; }
        .layout-options p { margin: 8px 0 24px; color: #b6b6b6; font-size: 13px; }
        .layout-previews { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
        .layout-previews button {
            padding: 9px;
            border: 1px solid #454545;
            background: #303030;
            border-radius: 18px;
            color: inherit;
            cursor: pointer;
            min-width: 0;
        }
        .layout-previews button:hover, .layout-previews button:focus-visible {
            background: #383838;
            border-color: #e2e2e2;
        }
        .layout-previews button:focus-visible { outline: 2px solid #e2e2e2; outline-offset: 3px; }
        .layout-previews img { display: block; width: 100%; height: auto; border-radius: 10px; }
        .layout-previews span {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 13px 9px 5px;
            font: 600 16px Inter, system-ui, sans-serif;
        }
        .layout-previews span::after { content: "→"; font-size: 21px; }
        #layoutError { margin-top: 10px; color: #ffacac; }
        #layoutError:empty { display: none; }
        .startup {
            color: var(--text, #e2e2e2);
            position: fixed;
            inset: 0;
            z-index: 100;
            display: grid;
            place-content: center;
            justify-items: center;
            gap: 16px;
            background: var(--shell, #303030);
            font: 700 21px Inter, system-ui, sans-serif;
            letter-spacing: -.7px;
            user-select: none;
            transition: opacity .22s ease;
        }
        .startup svg {
            width: 49px;
            height: 56px;
            color: var(--accent, #e2e2e2);
            animation: unfold .52s cubic-bezier(.2,.85,.28,1) both;
        }
        .startup-track {
            width: 132px;
            height: 5px;
            margin-top: 5px;
            border-radius: 12px;
            background: var(--active, #454545);
            overflow: hidden;
        }
        .startup-track::after {
            display: block;
            content: "";
            width: 40%;
            height: 100%;
            border-radius: inherit;
            background: var(--accent, #e2e2e2);
            animation: sweep .85s ease-in-out infinite alternate;
        }
        @keyframes unfold {
            from { opacity: 0; transform: translateY(9px) scale(.78) rotate(-10deg); }
            to { opacity: 1; transform: none; }
        }
        @keyframes sweep {
            from { transform: translateX(0); }
            to { transform: translateX(150%); }
        }
    </style>
    <style id="secondaryViewStyles">
        .left-container {
            box-sizing: border-box;
            width: 208px;
            background: var(--editor, #242424);
            border-right-color: color-mix(in srgb, var(--text, #e2e2e2) 7%, transparent);
        }
        .bottom-left-container { margin-top: 4px; padding: 0 6px 10px; }
        .folder-section + .folder-section {
            padding-top: 8px;
            border-top-color: color-mix(in srgb, var(--text, #e2e2e2) 6%, transparent);
        }
        .folder-header { height: 30px; letter-spacing: .035em; border-radius: 3px; }
        .files-container-wrapper { max-height: none; overflow-y: hidden; }
        .file { padding: 5px 7px 5px 12px; border-radius: 3px; }
        .file-wrapper { border-radius: 3px; }
        #filesToggle {
            width: 30px;
            padding: 0;
            margin-right: 2px;
            color: var(--muted, #b6b6b6);
            border: 1px solid transparent;
        }
        #filesToggle > span { display: none; }
        #filesToggle svg { width: 16px; height: 16px; }
        #filesToggle[aria-expanded="true"] {
            background: color-mix(in srgb, var(--text, #e2e2e2) 7%, transparent);
            border-color: color-mix(in srgb, var(--text, #e2e2e2) 7%, transparent);
            color: var(--text, #e2e2e2);
        }
        /* Match the editor's compact, flat chrome in the secondary views. */
        .settings-background, .hub-background {
            bottom: 0;
            border-radius: 0;
            background: var(--editor, #242424);
        }
        .settings-page {
            max-width: none;
            grid-template-columns: 164px minmax(0, 1fr);
            gap: 0;
            padding: 0;
        }
        .settings-rail {
            min-height: 0;
            overflow-y: auto;
            box-sizing: border-box;
            padding: 16px 10px 12px;
            gap: 12px;
            border-right: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 6%, transparent);
        }
        .settings-rail .page-title { margin: 0 8px 8px; font-size: 16px; }
        .settings-rail nav { gap: 3px; }
        .settings-background .settings-rail nav::before { display: none; }
        .settings-rail nav button {
            min-height: 32px;
            padding: 7px 9px;
            border-radius: 4px;
            font-size: 12px;
            color: var(--muted, #b6b6b6);
        }
        .settings-background .settings-page .settings-rail nav button[aria-pressed=true] {
            background: color-mix(in srgb, var(--text, #e2e2e2) 8%, transparent);
            color: var(--text, #e2e2e2);
        }
        .settings-page .settings-section {
            min-width: 0;
            min-height: 0;
            padding: 16px 22px;
            border-radius: 0;
            background: transparent;
        }
        .settings-page .settings-section-title { margin: 0 0 12px; font-size: 14px; }
        .settings-page .setting-option { padding: 12px 0; gap: 16px; }
        .setting-option + .setting-option {
            border-color: color-mix(in srgb, var(--text, #e2e2e2) 6%, transparent);
        }
        .settings-page small { padding: 2px 5px; border-radius: 3px; font-size: 9px; }
        .settings-option-button-1, .hub-action-btn, .hub-card-btn,
        .hub-page-btn, .ui-dropdown-trigger {
            height: 30px;
            border-radius: 4px;
            padding-inline: 10px;
            font-weight: 500;
        }
        .settings-rail .settings-option-button-1 {
            flex: none;
            margin-inline: 0;
            width: 100%;
            box-sizing: border-box;
            background: color-mix(in srgb, var(--text, #e2e2e2) 5%, transparent);
            border: 0;
            border-radius: 4px;
            justify-content: center;
            padding: 0 8px;
            height: 30px;
            min-height: 30px;
            gap: 6px;
            white-space: nowrap;
            font-size: 11px;
            font-weight: 500;
            color: var(--text, #e2e2e2);
        }
        .settings-rail .settings-option-button-1:hover {
            background: color-mix(in srgb, var(--text, #e2e2e2) 10%, transparent);
        }
        .settings-rail .layout-switch { margin-top: auto; }
        .settings-rail #resetEditorSettings { margin-top: -6px; justify-content: center; }
        .slider-value, .theme-preview, .theme-preview strong, .swatch { border-radius: 4px; }
        #themePanel { padding: 16px 22px; }
        #themePanel :is(.theme-tabs,.image-actions,.theme-footer,.library-row) button,
        #presetList button, #themeName { border-radius: 4px; padding: 6px 10px; }
        .theme-tools button { border-radius: 4px; padding: 6px 10px; }

        .hub-background { padding: 12px; gap: 10px; }
        .hub-toolbar { gap: 8px; min-width: 0; }
        .hub-toolbar .page-title { font-size: 16px; margin: 0 8px 0 0; }
        .hub-query {
            box-sizing: border-box;
            height: 30px;
            padding: 0 10px;
            border-radius: 4px;
            background: color-mix(in srgb, var(--text, #e2e2e2) 5%, transparent);
            border: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 8%, transparent);
        }
        .ui-dropdown-menu { border-radius: 5px; }
        .ui-dropdown-option { border-radius: 3px; }
        .hub-grid {
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            grid-auto-rows: 252px;
            gap: 10px;
            padding-right: 2px;
        }
        .hub-card {
            box-sizing: border-box;
            padding: 0;
            overflow: hidden;
            border-radius: 5px;
            border: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 8%, transparent);
            background: color-mix(in srgb, var(--text, #e2e2e2) 3%, var(--editor, #242424));
        }
        .hub-card:hover {
            background: color-mix(in srgb, var(--text, #e2e2e2) 5%, var(--editor, #242424));
            border-color: color-mix(in srgb, var(--text, #e2e2e2) 16%, transparent);
        }
        .hub-card-media { flex: none; height: 108px; border-radius: 0; }
        .hub-card-body {
            flex: 1;
            min-height: 0;
            height: auto;
            padding: 10px;
            gap: 6px;
        }
        .hub-tag {
            border-radius: 3px;
            padding: 2px 4px;
            background: color-mix(in srgb, var(--text, #e2e2e2) 6%, transparent);
        }
        .hub-card-btn { height: 28px; }
        .hub-card-desc { height: 16px; -webkit-line-clamp: 1; }
        .hub-card-btn.primary {
            background: color-mix(in srgb, var(--text, #e2e2e2) 12%, var(--editor, #242424));
            color: var(--text, #e2e2e2);
        }
        .hub-pagination {
            min-height: 30px;
            padding-top: 8px;
            border-top: 1px solid color-mix(in srgb, var(--text, #e2e2e2) 6%, transparent);
        }
        .hub-page-btn { height: 26px; min-width: 26px; }
        .hub-page-btn.active {
            background: color-mix(in srgb, var(--text, #e2e2e2) 12%, transparent);
            color: var(--text, #e2e2e2);
        }
        @media (max-width: 720px) {
            .settings-page { grid-template-columns: 140px minmax(0, 1fr); }
            .settings-page .settings-section, #themePanel { padding: 14px; }
            .hub-toolbar { flex-wrap: wrap; }
            .hub-toolbar .page-title { flex-basis: 100%; }
        }
    </style>
    <style>
        .choosing .top-island { visibility: hidden; }
        .choosing .window-controls, .starting .window-controls { position: relative; z-index: 101; }
        .starting .top-island, .starting .main-background { visibility: hidden; }
        .startup.leaving { opacity: 0; pointer-events: none; }
        @media (prefers-reduced-motion: reduce) {
            .startup { transition: none; }
            .startup svg, .startup-track::after { animation: none; }
            .startup-track::after { width: 100%; }
        }
    </style>
    <script>
        let originalUI = /*original-ui*/false;
        function selectStyles(original) {
            document.getElementById('originalStyles').media = original ? 'all' : 'not all';
            document.getElementById('capsuleStyles').media = original ? 'not all' : 'all';
            document.getElementById('secondaryViewStyles').media = original ? 'not all' : 'all';
        }
        selectStyles(originalUI);
        const initialColors = /*saved-theme*/{};
        for (const key of ['shell', 'text', 'accent', 'active', 'surface', 'muted']) {
            if (initialColors[key]) document.documentElement.style.setProperty('--' + key, initialColors[key]);
        }
    </script>
</head>
<body class="starting">
    <section id="layoutPicker" aria-labelledby="layoutTitle" hidden>
        <div class="layout-options">
            <h1 id="layoutTitle">Choose your layout</h1>
            <p>You can switch layouts anytime in Settings.</p>
            <div class="layout-previews">
                <button type="button" data-layout="old" aria-label="Old UI">
                    <img alt="" width="980" height="525" draggable="false" src="__OLD_PREVIEW__">
                    <span>Old UI</span>
                </button>
                <button type="button" data-layout="new" aria-label="New UI">
                    <img alt="" width="980" height="525" draggable="false" src="__NEW_PREVIEW__">
                    <span>New UI</span>
                </button>
            </div>
            <div id="layoutError" role="alert"></div>
        </div>
    </section>
    <div class="startup" role="status" aria-label="Loading BetterIncognito">
        <svg viewBox="0 0 21 24" aria-hidden="true"><use href="#brandMark"/></svg>
        BetterIncognito
        <div class="startup-track" aria-hidden="true"></div>
    </div>
    <script>
        // Install the fallback before the external editor loader can block or fail.
        const layoutPicker = document.getElementById('layoutPicker');
        const chooseOnLaunch = /*choose-layout*/false;
        const finishStartup = (() => {
            const splash = document.querySelector('.startup');
            const motion = matchMedia('(prefers-reduced-motion: reduce)');
            const started = performance.now();
            let finishing = false;
            function finish() {
                if (finishing) return;
                finishing = true;
                clearTimeout(deadline);
                const delay = motion.matches ? 0 : Math.max(0, 650 - (performance.now() - started));
                setTimeout(() => {
                    if (chooseOnLaunch) {
                        document.body.classList.add('choosing');
                        document.querySelector('.main-background').inert = true;
                        layoutPicker.hidden = false;
                    }
                    document.body.classList.remove('starting');
                    document.dispatchEvent(new Event('startupfinished'));
                    splash.classList.add('leaving');
                    setTimeout(() => splash.remove(), motion.matches ? 0 : 240);
                }, delay);
            }
            const deadline = setTimeout(finish, 6000);
            return finish;
        })();
    </script>
    <div id="top-left-handle" class="handle"></div>
    <div id="top-right-handle" class="handle"></div>
    <div id="bottom-left-handle" class="handle"></div>
    <div id="bottom-right-handle" class="handle"></div>
    <div id="left-handle" class="handle"></div>
    <div id="right-handle" class="handle"></div>
    <div id="top-handle" class="handle"></div>
    <div id="bottom-handle" class="handle"></div>
    <div class="drag">
        <div class="left-drag-bar">
            
            <svg width="21" height="24" viewBox="0 0 21 24" aria-hidden="true">
                <g id="brandMark">
                    <path fill="#969696" d="M2 1h10a6 6 0 0 1 0 12H2z"/>
                    <path fill="currentColor" d="M2 1l14 10a6.5 6.5 0 0 1-4 12H2l13-10L2 4z"/>
                    <path fill="var(--muted, #b6b6b6)" d="M2 5l10 7-10 8z"/>
                </g>
            </svg>
            <h2>BetterIncognito</h2>
            <div class="seperator"></div>
            <span id="version_app">v3</span>
        </div>
        <div class="top-island">
            <div class="top-navigation">
            <button type="button" class="icon-container capsule" aria-label="Editor"><svg draggable="false" id="editor" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m8 6-6 6 6 6"/><path d="m16 6 6 6-6 6"/></svg><span><span>Editor</span></span></button>
            <button type="button" class="icon-container capsule" aria-label="Cloud Scripts"><svg draggable="false" id="cloudHub" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/></svg><span><span>Cloud Scripts</span></span></button>
            <button type="button" class="icon-container capsule" aria-label="Settings"><svg draggable="false" id="settings" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/></svg><span><span>Settings</span></span></button>
            </div>
        </div>
        <div class="window-controls">
            <button type="button" class="window-button" id="minimize" aria-label="Minimize" title="Minimize"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/></svg></button>
            <button type="button" class="window-button" id="close" aria-label="Close" title="Close"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 6l12 12M6 18 18 6"/></svg></button>
        </div>
    </div>
    <div class="settings-background view-inactive" inert aria-hidden="true">
        <div class="settings-page">
            <div class="settings-rail">
                <h2 class="page-title">Settings</h2>
                <nav aria-label="Settings sections">
                    <button type="button" aria-controls="windowPanel" aria-pressed="true">Window</button>
                    <button type="button" aria-controls="editorPanel" aria-pressed="false">Editor</button>
                    <button type="button" aria-controls="effectsPanel" aria-pressed="false">Effects</button>
                    <button type="button" aria-controls="themePanel" aria-pressed="false">Themes <small>Beta</small></button>
                </nav>
                <button type="button" class="settings-option-button-1 layout-switch" id="switchLayout">Use Old UI</button>
                <button type="button" id="resetEditorSettings" class="settings-option-button-1">Reset preferences</button>
            </div>
            <section id="windowPanel" class="settings-section">
                <h3 class="settings-section-title"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 4h18v16H3zM3 9h18M6 6.5h.1M9 6.5h.1"/></svg>Window</h3>
                <div class="settings-card">
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Always on top</span>
                            <span class="settings-description">Keep this window above other apps.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-action="topMost" aria-label="Always on top"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Lock window size</span>
                            <span class="settings-description">Prevent resizing from the edges.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-action="lockSize" aria-label="Lock Window Size"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Reduce animations</span>
                            <span class="settings-description">Limit motion in the interface.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-action="reduceAnimations" aria-label="Reduce Animations"></button>
                    </div>
                </div>
            </section>
            <section id="editorPanel" class="settings-section" hidden>
                <h3 class="settings-section-title"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M8 6l-6 6 6 6M16 6l6 6-6 6M14 4l-4 16"/></svg>Editor</h3>
                <div class="settings-card">
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Font size</span>
                            <span class="settings-description">10 to 28 pixels</span>
                        </div>
                        <div class="settings-option-slider">
                            <input type="range" id="fontSizeSlider" class="settings-option-button-3" min="10" max="28" step="1" value="14" aria-label="Font Size">
                            <span class="slider-value">14px</span>
                        </div>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Auto-completion</span>
                            <span class="settings-description">Suggest code as you type.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-setting="luaSuggestions" aria-label="Auto-Completion"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Minimap</span>
                            <span class="settings-description">Show a preview beside your code.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-setting="minimap" aria-label="Minimap"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Smooth cursor</span>
                            <span class="settings-description">Animate cursor movement.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-setting="smoothCursor" aria-label="Smooth Cursor"></button>
                    </div>
                    <div class="setting-option">
                        <div class="settings-option-info">
                            <span class="settings-title">Smooth scrolling</span>
                            <span class="settings-description">Ease between scroll positions.</span>
                        </div>
                        <button type="button" class="settings-option-button-2" data-setting="smoothScroll" aria-label="Smooth scrolling"></button>
                    </div>
                </div>
            </section>
            <section class="settings-section" id="effectsPanel" hidden>
                <h3 class="settings-section-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M10 4l2.5 7 6.5 2-6.5 2.5L10 22l-2.5-6.5L1 13l6.5-2zM19 2v6m-3-3h6"/></svg>Seasonal effects</h3>
                <div class="season-picker" aria-label="Preview a season">
                    <button type="button">Christmas</button>
                    <button type="button">Halloween</button>
                    <button type="button">Easter</button>
                </div>
                <div id="seasonPreview" aria-hidden="true"></div>
                <div class="setting-option">
                    <div class="settings-option-info">
                        <span class="settings-title" id="seasonLabel"></span>
                        <span class="settings-description" id="seasonDescription"></span>
                    </div>
                    <button type="button" class="settings-option-button-2" id="seasonEnabled" aria-labelledby="seasonLabel"></button>
                </div>
                <label class="season-control">Speed
                    <input type="range" id="seasonSpeed" min="25" max="200" step="5">
                    <output for="seasonSpeed"></output>
                </label>
                <label class="season-control">Density
                    <input type="range" id="seasonDensity" min="5" max="100" step="5">
                    <output for="seasonDensity"></output>
                </label>
            </section>
            <section class="settings-section" id="themePanel" hidden>
                <div class="theme-tools">
                    <h3 class="settings-section-title"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 22a10 10 0 1 1 10-10c0 7-10 0-8 6q2 4-2 4Z"/><circle cx="7" cy="10" r="1"/><circle cx="12" cy="7" r="1"/><circle cx="17" cy="10" r="1"/></svg>Themes <small>Beta</small></h3>
                    <button id="themeUndo">Revert</button>
                    <button id="themeSave">Apply</button>
                </div>
                <nav class="theme-tabs" aria-label="Theme tools">
                    <button aria-controls="themeLibrary" aria-pressed="true">Library</button>
                    <button aria-controls="themeFields" aria-pressed="false">Colors</button>
                    <button aria-controls="themeImage" aria-pressed="false">Image</button>
                    <button id="themeImport">Import JSON</button>
                    <button id="themeExport">Export JSON</button>
                </nav>
                <div class="theme-preview" aria-label="Theme preview">
                    <div><span>1</span> <b>local</b> name = <i>"Hello"</i><br><span>2</span> <em>print</em>(name) <u>-- Preview</u></div>
                    <strong>Button</strong>
                </div>
                <div id="themeLibrary" class="theme-scroll">
                    <h4>Presets</h4>
                    <div id="presetList"></div>
                    <h4>My themes</h4>
                    <div id="savedList"></div>
                </div>
                <div id="themeFields" aria-label="Theme colors" hidden></div>
                <div id="themeImage" class="theme-scroll" hidden>
                    <div class="image-actions">
                        <button id="chooseImage">Choose image</button>
                        <button id="removeImage">Remove</button>
                        <span>PNG, JPEG or WebP · up to 10 MB</span>
                    </div>
                    <label class="image-actions">Dimming
                        <input type="range" id="imageDim" min="0" max="100" value="70">
                        <output id="dimValue" for="imageDim">70%</output>
                    </label>
                    <p>Images are stored locally and included in exported JSON.</p>
                </div>
                <div class="theme-footer">
                    <input type="text" id="themeName" placeholder="Theme name" maxlength="40" aria-label="Theme name">
                    <button id="themeCopy">Save as</button>
                </div>
                <input id="imageFile" type="file" accept="image/png,image/jpeg,image/webp" hidden>
                <input id="themeFile" type="file" accept=".json,application/json" hidden>

            </section>
        </div>
    </div>

    <div class="hub-background view-inactive" inert aria-hidden="true">
        <div class="hub-toolbar">
            <h2 class="page-title">Cloud Scripts</h2>
            <label class="hub-query">
                <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6"/></svg>
                <input type="text" id="hubSearch" class="hub-search" placeholder="Search scripts or games..." maxlength="80" aria-label="Search cloud scripts">
            </label>
            <div id="hubProviderDropdown" class="ui-dropdown"></div>
            <div id="hubSortDropdown" class="ui-dropdown align-right"></div>
        </div>
        <div id="hubGrid" class="hub-grid"></div>
        <div class="hub-pagination" id="hubPagination">
            <button type="button" id="hubPrevPage" class="hub-page-btn hub-page-nav" aria-label="Previous page">Prev</button>
            <div class="hub-page-numbers" id="hubPageNumbers"></div>
            <button type="button" id="hubNextPage" class="hub-page-btn hub-page-nav" aria-label="Next page">Next</button>
        </div>
    </div>

    <div class="main-background" aria-hidden="false">
        <div class="left-container" id="explorer" hidden>
            <div class="left-container-handle"></div>
            <div class="bottom-left-container">
                <div class="folder-section">
                    <div class="folder-header" data-folder="scripts">
                        <svg draggable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>
                        <span>Scripts</span>
                        <svg class="folder-arrow collapse-icon rotated" draggable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>
                    </div>
                    <div class="files-container-wrapper">
                        <div class="files-container scripts-files"></div>
                    </div>
                </div>
                <div class="folder-section">
                    <div class="folder-header" data-folder="workspace">
                        <svg draggable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>
                        <span>Workspace</span>
                        <svg class="folder-arrow collapse-icon rotated" draggable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>
                    </div>
                    <div class="files-container-wrapper">
                        <div class="files-container workspace-files"></div>
                    </div>
                </div>
            </div>
        </div>
        <div class="main-container">
            <div class="tabs-wrapper">
                <button type="button" class="capsule" id="filesToggle" aria-label="Files" aria-controls="explorer" aria-expanded="false"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M3 7V5a1 1 0 0 1 1-1h5l3 3h8a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V7Z"/></svg><span><span>Files</span></span></button>
                <div class="tabs-gradient-wrapper">
                    <div class="tabs-container"></div>
                </div>
                <button type="button" class="capsule" id="newTab" aria-label="New tab"><svg draggable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5v14M5 12h14"/></svg><span><span>New tab</span></span></button>
                <button type="button" class="capsule" id="execute" aria-label="Execute"><svg draggable="false" viewBox="0 0 640 640" fill="currentColor"><path d="M187.2 100.9C174.8 94.1 159.8 94.4 147.6 101.6C135.4 108.8 128 121.9 128 136L128 504C128 518.1 135.5 531.2 147.6 538.4C159.7 545.6 174.8 545.9 187.2 539.1L523.2 355.1C536 348.1 544 334.6 544 320C544 305.4 536 291.9 523.2 284.9L187.2 100.9z"/></svg><span><span>Execute</span></span></button>
            </div>
            <div class="editor-container"></div>
            <div class="actions">
                <div class="action-buttons">
                    <button type="button" class="capsule" id="clear" aria-label="Clear"><svg draggable="false" viewBox="0 0 640 640" fill="currentColor"><path d="M210.5 480L333.5 480L398.8 414.7L225.3 241.2L98.6 367.9L210.6 479.9zM256 544L210.5 544C193.5 544 177.2 537.3 165.2 525.3L49 409C38.1 398.1 32 383.4 32 368C32 352.6 38.1 337.9 49 327L295 81C305.9 70.1 320.6 64 336 64C351.4 64 366.1 70.1 377 81L559 263C569.9 273.9 576 288.6 576 304C576 319.4 569.9 334.1 559 345L424 480L544 480C561.7 480 576 494.3 576 512C576 529.7 561.7 544 544 544L256 544z"/></svg><span><span>Clear</span></span></button>
                    <button type="button" class="capsule" id="console" aria-label="Console"><svg draggable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m4 17 6-6-6-6"/><path d="M12 19h8"/></svg><span><span>Console</span></span></button>
                </div>
                <div class="status-holder">
                    <button type="button" class="capsule" id="attach" aria-label="Attach"><svg draggable="false" viewBox="0 0 640 640" fill="currentColor"><path d="M288.6 76.8C344.8 20.6 436 20.6 492.2 76.8C548.4 133 548.4 224.2 492.2 280.4L328.2 444.4C293.8 478.8 238.1 478.8 203.7 444.4C169.3 410 169.3 354.3 203.7 319.9L356.5 167.3C369 154.8 389.3 154.8 401.8 167.3C414.3 179.8 414.3 200.1 401.8 212.6L249 365.3C239.6 374.7 239.6 389.9 249 399.2C258.4 408.5 273.6 408.6 282.9 399.2L446.9 235.2C478.1 204 478.1 153.3 446.9 122.1C415.7 90.9 365 90.9 333.8 122.1L169.8 286.1C116.7 339.2 116.7 425.3 169.8 478.4C222.9 531.5 309 531.5 362.1 478.4L492.3 348.3C504.8 335.8 525.1 335.8 537.6 348.3C550.1 360.8 550.1 381.1 537.6 393.6L407.4 523.6C329.3 601.7 202.7 601.7 124.6 523.6C46.5 445.5 46.5 318.9 124.6 240.8L288.6 76.8z"/></svg><span><span>Attach</span></span></button>
                    <div class="holder" role="status">
                        <div class="status"></div>
                        <span id="statusText" class="status-label">Status</span>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.33.0/min/vs/loader.js"></script>
    <script>
        const imgIds = {
            "editor": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAEQUlEQVR4nO2cTahVVRTHr0FKGpETDZvYpN5r4iCnfUBNNGqik1AqqEYZlHMNqlGG5sA0sEIhDQILaqQO8jWLoJFFk6Ampmj5WRHv7y/uuZfHq87e55zr/jr3rR9ceIN39lp7vf32f6+19rmDgWEYhmEYhmEYhmEYRnuAZR1+3egKsALpPaSrSH8iHQbu6DyQ4QdpHzdv8q+PdLDhMaMLwG1Iv9cE+kqngQw/wMz/gjwK9OWGR40uANsdgZ7rNJAxwf48CvTehkeNLiB9XRto2NZpIKNRCK86Aj3jedToAjDr2DauDf8InQYz3JgQJgITwmSBPuPYn7dPfc0EWI90Emke6RywI4MQzk445iqkD5D+GH8ODOsog9IYO/p9zcS3JMwIJxZCpPdrxjs8KA2kQ47JnwhuC7aFzgiRrjv+Q4IvlIkBnq51cjT5T4Pbk/Y6bO2b0P9lw0KUY8yLwL2h5zCJk/cgXXAGGp7sgxAi7fcsllNZz+bjlfCFx8EjfckIGWnMj54F81rYmXRzbocnyD8Bd/UpIwQeQvrbMf5fwIZwM2nv1Gx1DKp3SsCjiUujZwKNv8uzeM4mbZON+3TfeRx6o68ZIaOt6SvP3N4NYaedM9IejyPfArf3uTQK3Oc5hQyNbQ5ly+fEI1XmV+/EdeD+aSiNAs96FtN5YG1Ie/81fjfSzx5lfmGaSqNIxz3B/jy0vbaGP4tmOJEQTrCwXoxh9DlPkH8F1gQ3WkBpFHi4Yat8YDBV4jDI1yNEeju6+Lc47kxUX+hTj3AYSKRvPDF4M4SR3SUc4MncIxwnaDeiJGjAxlJSUhILocOHlz2L7hdgdYwiy6tRZlNwj7BFEe1ouImNBjyZurdGpB5hZz9gbZWwuBdgt4NBVfB2F8LXRZtJoh7hrQA8VZ226uNzrM+BnskphLEDXczWQYQeYcStY1NvxZAChDCaGJZ0vEOaK+HWaJTj3cLg8/Ov50xYKOTWaIuE5bEQE60/WiVIwSng1miLFPyt3heVKCEjbC4qLQ9nDJ7PUSYlsxAmLZMuGJU+SV34J6MQtij8vzQVrSwyC2G2Vtai5qxSNGfJKIRZm7MLTkjvpLhuQCYhbCH+we8TZr1AQ54eYVNHaX8s2y6HHox9JYwMQljUlbBFTr0S65IjGYSwyEuOi4osX8a4tkvqyzLNRbSdoW2Gvoj+RB9Ko8PLi54Fc7qIl0QbXq04UsLrEy3sXXLYu1TEqxUtXhY62oceobOjBFsHJTHe487WnD4e70OP0PGVQeW9/rZovz5R/btJPwDP9KVHCCyvgi39Vq3u4c8hq3IlQgGl0SUBhfQIpx4K6RFONfiFMHyRfalCAT3CJQEmhIkCLRPCVIGeMyFME+jLKTPCJQt1X1AyDL4JYfBAf1gT6AOBzRjAnUgfV52O0ecjYKVFJmYDmCkv6hiGYRiGYRiGYRiGMQjMP/4Yv/FE4HhAAAAAAElFTkSuQmCC",
            "settings": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAHHUlEQVR4nO2dSYwVRRiAW2VkdePgimhERcCDC8OAoERjhAgHEGUOGhENmxoECS7oRZBF2YJeNCKMLC6IQUBREy8KDsaDxhhAogk7iBuKxoXFz5TzT/JsuupVdVdP93vT34m811X1/0VP1V//Ui8ICgoKCgoKCgoKSgBOBZ4B9gP7gDnqs9JnCjwgExtmjo++qxrgQuBa27dS3uIw+yzbtgV6A12D1gJQA6wsmazdQJ1FGx01ZdpeB+wteX4F0CaodoCpEZO1A2hnaFNnmOhaQ7v2wK6INg8H1Q7wgWbCHtU83wnYaJho9V0nTdtpmjYbgmoHeEWj/DFgBtAT6AHcAcyVpaUc6pl5wEhp2wuYKX1GsSSodoB6suf2oNqh6W3LmsuDagcYkfUsA8ODSkUsg/HADYZnzgW2ZT3LwFYli0HOG4H7gb5BngDmhxRZBXQIPTNEc+jICiXLkJCMHYDVoecWBHnAYON+DUwC7gPWkV/WAvcCk0XmKPrkYaLHUf2My8NED6T6GRDkAVmTfXMAeBV4CBgEXAqcJX6PNvLvbsAtwETgtZT2gNeDvCCbiG59c+Ew8HzcNRE4SVkKwELgZ5KzRflLgjyhHDUeFPsNON+TPB2BB+UvIy4Tg7wh1oUPGjzLpZxSs4CjMWQZFeQNYL2jEsc1n/+Thjkljn/Xw9LaIE8AQx0V+BDoBxzRfL9ZrbcpyHkasMZR1mFBHpBjtctu/3JzVARYZHjurpTkPRl4yUFeFZ05Jw1ZooSrkc3uPWCpcjOK3/c2xz/H5UrRkn6VifaDQcGOKemjrJMXHX0jI8TzWC8+dRXAmFIulOYqWGmMLy7vRMXqgAmGNjO8KXHiuKeITElZ7kugrh6E2QGcaVD4S027P4CLvSiiX7O/8aBfFx/CqJSAJBwpZ0UANxnar0qshHnsWsOmbMtVPgRRORF7EgixwHKctwx9aH3cPpB4Y1x2ecuYkmPtzhhCHNQtGWGAS4A/Nf18oZaYICWA04HvYi6Jfm1+lXcBPGaILEcx2XGMmYa+xnhVyC7fRIc6ZT5iykXxIdDTlsL8qt6UGMflfYa/jjNS3hgPWer2VFpylAqk8i5sWBSz/7sNfc7zr9H/xn7BUrfuacrhOtEDEhwmPtX0+XeaqQJAf0vdeqYlg2sCzMEkmxdNJqXO6bTer0Yn2PQ/Weg3Mi0ZXE2hlR7GWWboXzn1G4GxvpPRI6LgUcz1OaZuw7Cxqad6GOsCCQSUQ3n6zvOj4X/jKsuqHDt1iZU+nEoqrWATdgzyNO4TluM1+nLuSP6JDSqLtU/icUM1I65c5knpsVQG8WtqNDUjtpztaaIbqSzca2pivsnNtPU00YeoLA7EUTJJjkRrnei9lbp0fEJlMTvuZjgn5pvtazMcQ2Xgp8BUzLvaMkU7pQz2NNFPWo632dfBxcG8+1hSGPzFDEPetahysjQOLF2A33N6YNmVyoElJIiqlGqJI/iKMkfwTbK0+D6CmyI9zcz3OaZOEFViVo4fEzqV+knGUhTr/GoUy6lUn5YMcdyk/RMkuHyWkZt0gKVuV6YlQ6kwKnHGhudi9n9Pho5/26SaHmnK4RrKOuwaeqLJO7g/w1DWL5a6zUpLjubg7OOOwVmn4nZgdobBWRVsteWYeBb9JqknSDf43iHdoBvwl6afz3OabrAn7l6URgLNQstx1mSYQLMg4akwedoBcA3JOFquAhW42dD+jcRKmMeui1kNUEpvX1fyJGWnStHV9K8qrL4yJDlelFgJ85LxrQf9/FwhVOaUZsu7UX4B4AFDm+leFND/B2/ITdpuiVNpiiSiN8ilJcqeHi5J2rasDCWid5ZTZBR7UkxEV4eixY5lcMNU4owk3y+Wmp1JLXY/kyo7CF0OVY6GktIKVVOo484UJ1mVd7hsdi1TWlEO4Fbc2KgsCUNecmOKxUJvV2SxUDNyS4ALxw2f16ZkXWyv6PI3BTAaPyxNwbJ4NqYJNzrIG7IxJOWwLye+LBOT5XQaF6f87tSRi/y2eSy67xtnjZZM1P5Sv2jrIDKxPS3LJ0/XSBxUp0J5KweLadVZgsY1UqPYXb6bJDIkKbDXsTrIA63kYpSBWc9za7nqZ3zW89xsNpkurxodw/RrSZRdPUpusdma28urNNexvRlxHdvQnF3HtjfiOrb2si+0WPgs7ps9weKCwa1kzxbTsRq4XpZE7wenFoMmp0zWVO6VmbbQZJJlzRVBtUM+3uj0q6qyBr2L8piUKPeSJJ162WR3W0Zw5pb4yVX76YaIvdcLsnIJ+qjGNENipcrc1PGR7pisrrPXtHk/qHaIvh9vtylHQqqf4vyYQju5gaBV/phCTSgGqezZfhZt4v48SF1o+VnWKn4eJHSFUG/bnIiEP3ijHFFXe7mSp9ohuqbGvWakwKmmpvhRsoKCgoKCgoKCIIp/AclJ1fInWnk5AAAAAElFTkSuQmCC",
            "incognito-logo": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAGi0lEQVR4nO1caahVVRTelqVF2USQ2QwRTTT+CBqNCv+kTdIczaDQQFD5pxwi1LR+NCAVmREVCUVFE/TD/GGFJkFqg1lkpA2mlqn37u87zxWrt1/dbu/ed8+5+5x97nF/sEDfu2fvb31v3X3WWXudbUxERERERERERERERETEfyEiwwDcB+AnADUAP5P8lOT8JEmuE5F9TEroNXqtjqFj6Zhu7PUA7tU5zc4EERnmxJBWBqAO4O0kSa4WkRFtxhqhn9HP6jXtxiT5rNmZAOCuIQRpFn0DyccAnC0io9T03+5nG1KOdYfZGSAihwL4M404Pg3AFhE5xFQdAN4MJXKD2K+bKgPAGaFFbhD7TFNVAHinREK/ZaoIa+1JAHaUSOgd1tpTTNUA4IXQ4g5iz5sqQUT2BbCtBMI2R/V2EdnPVAUA7gwtahuxJ5uqgOTnoQVtY5+ZqtwEGV7MtmatPd70OkjODC1kB/aQ6XWQXFMCIYeyNT1d2QNweglElA6Xj97NqUlODy0gOzQAD5peBcnloQVk57bU9CJE5OAyPXJz6IjeISJjTK8BwO2hxWNKs9beanoNWh0LLRzTR/UbptegNxcAUwHcr9GdJMkNSZJMJHkRgHMAnFav14+u1WpH1Wq1I7Tm0MZ2azWP/q7dtbVa7UidQ+fSOXVu5aBclJNycxyV6wPFqhQRERERERGRDVqYEZED6/X6sa7B5VJr7W3a+kVyhja8kHwGwEIA7wL4AMAi1wo2YF+T/FYNwFoAmxqMDakYm363duA6N8Y/Y+ocbi6dcyHJpx2XGcpN82flqpyVu/oQvMikKZNLzyaTfBTAqyQ/ArAOQF/oXJj+cuo+AD8639THueqz+p7L9peI7JkkyfUAXgHwQ2gBWBJTLVQT1UY16kpka+1NADaGdoolN9XIWntjJpFJXtZLRSGGF1u1uiSL0KtCk2fv2YrUQmsDd6DI2KJ1bHcD0rbcKbqEudqE1krGqQ383y1vUxpuzMvdGCG4b88S0V8WRG4jgJdVsHq9fpyPtEpEdtGxrLU3u5v4poLE/iI1WQCTchb4PZLjRWS4yRla4SM5AcD7Ofs0KQu5XXPaivoEwLkmEHRu5ZCDX8tVs0yk6vX6Mb7WO/Q/yd0d/Inr3xeV7gGQePLtD9WqK1LuK8cuiWwjeYEpGdwmxPZuA4jkxV4IJUlyTda/vuaXSZJMbB5TRHYnOVtfTcvha9zMYR3JWTrnIL5dmfV5QTVJkuQq4xOu6LI1A5kXW4w3K2+BB7FZg3EB8FIGv7ZmekDpBNrNoylMGkLW2hNaOLeuaKF1zhZ+nZhyrFXW2pNNnhCRkRoZnT7QtErfWHw0/20tfBre4R9K1/OZqkGuIjeRG0PyCQCb0zqmyCjUCpKPuFryV76EHoqPe+B5XJuCTCjoK8K6VhUg9MP6xNcUhXMKEHpCu1ekC0feQptA45iyIS1RpEgX9bN5j1NZoZmuQX11AeNUVujpKSJxagHjVFNoEdlDNz47EGiJfjbvcXpG6FZrZbsyqPSLNI3kN43Xu3/rz6a2E8fXOK3y6HZrehBo2tUqnxaRg0zJoflxC6E3N6aUochpMf1CkvP0XKRWXz3vRZccoEWzNuu6+jZPfW3XPpzH4/d4AAtStCGsFpEDTEmh3HR5SbHttsDtDI3MK3rndrEJ8J2WI8skuHJRTsoti09Oizleo9zVFrII3Eyuj+RYb8Sy+zPWY/vaXG/EAPzqiZRok6MJDNfk6MUf1cYbMZ89d+g/pWuUCQR3lJu3vg9dt72R08qZx4gW3aQ1gaBz+/RFG3e8kdOEXo8w8yj0LyGi2kWzt2UQwGveUz7X5/GUx0iYbQqG2zTwxf/JzH0cnR536eOOjf4xzsuN6P95n+Wjj8PtmE8rhLSeaAvAeiD9fRGHR4nI/u7Vi2752iRJrjVFguT5AH738BX8WET2znNd9tEC5s5THWdCQFsJPKV+S0RkL9/89JUHkh96EHl98INTROQwkis9iL1Ux/LI63CSyzzwWumTV1fQdZbkYg+R85u+C9JNI6Re6/qifbx7s7h0BxDqlrzruBcPtozk5Wl6p13x/gpfrcbqS6naDBqhRXJfBSi6CCf5nLX2FmvtqSIyWsuTzkbrsRDuZcz57rNe5lUfghf8h4Lmxh4dlkBWWH6fGe6V49BCSZffpEWmzKhINEvpo7oK0cyyR3XFollKG9VVimaWPaojIiIiIiIiIkwr/AX2WGikU6aAUQAAAABJRU5ErkJggg==",
            "newFile": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAExklEQVR4nO2dTY8VRRSGe2EGXWgwGiPowmjUlUE0YEycQYhx5W8wuMEVuiCCO4WtBjJuUHZsXPkJIcSF7ojRGBy/SPgLIGCiprveM8Nr6k7HzDBdfT+qu6tO3TpJream+q2nz5yqU3Xq3qLIli1btmzZsmVTYyTvJvA2RX4g8A9FGKwBhiKXCOwtUjKSj1Lkl6BwpRF4SZFXi2Q8OUbIkhjsOlyEByqJwx7F5NAgZQ5gE/g7MqD/Jgk7OFjZAnOx9eUDFUVeK7RZcLCyuY00pQg7RtBJwo4VdHKwYwadFOzYQScDWwPoJGBrAa0etibQqmFrA60WtkbQKmFrBa0OtmbQqmBrB60GdgqgrVFk/9gt1pBnkKHB8s5G7uwNtsilbulNJy48XNnkecc8x+OGDZjuyE0vLDxc2QzDwu7Ls7ulN50ozlMrMmjJoEN7IbNHS3BwOXRIeKg5RksGHdzjmD1agkPKoUPCA8wxWuJqOWGRDDq4FzJ7tISDBqxRZIUiywQOUeRlluXjJO8nuUByG8mHWFVPUuQAgbcociaHDpkQLvAdjTlI8oFCkykBXFHktPXYQqtFDvg2gbM+e9PRWHCY4mxXCSwVqViknvwZye1FShZhqDgysXa7srDHViInCHxJkSsEbhJAfSR2kyJ/1H87PlqZkNv6JeoSGw9k4erq6xNpBp63SzUCf83wnFsU+YTGPNc/3Y2iY/Hk1fGQLRwC33T43Is05tl5An2kVSN5T52YrPbynyRyyl7VThs08Gmrvqp6miK/DqBlxWaRqYK+SvJepzbgBQJ/DvjSr/dWNhZ4hbE0BvLw16ftM/uAHRD02dZwMaQnN3l212Ek0EBKV1pdT3xDxORxbaXTCTLQIE636Fn2eIE2SXmH5I5RA47WXxs0q86TekEDa65duHqdPPsSDji6pU9bMDl7f0JjdmkF/a1Ti28yQu7Y0if5sKfeCzpBG3OwJa326ruXMdrVkTG7dYEGbpN80KHjTJSgx8wpcYIW+dm5CzfLBtFQoO0uILmgCfSyQ8P+LvrvdYzAPj2ggUMODSeiBy3yvibQ+xo1AF9HDxr4Qg/osnzMoeHKNMmI14A3Pne6pOZ3PaDZXIsx0b5GQzLSlU2U1ADXNYFecAx0vEd16MkzJTVApQn0XR6ge6vtIPlIaqDv8wgdXjdqWxkA76YVOkrvydDrRu2W55I7R30mNxkCLzVqAL7qov9exwh8rge0MW84NBxXAPo9PaBFPlKcgi9qAv1Ty6bSrWhBAzd0bSoBa3mbdDjYbzqPseLd+PcvGwtQO/Fji5aLXn03LP0mSkbaQZ/3hhzsxxRM84Gn9Zy6Fm5WKMdmSkbaD2ef6Qb0+m2lmMoNTnmA+T+pmTIZcbUPOoG8oZh7ZVDQgGFVPdXyAzzD6mlulzuvMK1/wmlo2OeceuzdQFuWFQoycI1l+USnkO9Yyx6myPcDTpCvOPUAewMWOe4p5skI7Bl513CQbxB4sZhH4/oV4yHC2uXewoUW4/oEedJr6ef2Ytvnh71frdBkNGaXrYUbZWvdFMKf72ydnKLRmN0U+bi+Rzh9HLb3yoe6jZWC0X5dBLBki1ts3YU9BRkdi60nLrbZI7Lf7KZ9/ZlFn124/wBxdyCcb06LmQAAAABJRU5ErkJggg==",
            "saveFile": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAACD0lEQVR4nO2cMU4cQRQFfwRIcALgDJCBD2VDiENChwuHAhEZn8EnsLAERIXGGlnWyqyY2em3f/+8ipG6XtHqzSbCGGOMMcYYY4wxxgSwB1wCD8BvPkA0YOhZK/Su0/1bgWPgx0fiblHoXLH7mzw4ckcjn/8y9O/Txe6fi1HEdoTOEbt/k6uH3nxs4ImRRBufQWcNVP4Wm2Js5A6lz4T+m4k9QvQvSp+J/fWxR4r+QenTwF8be8ahtbFZgxD6tPCXxl7HMIQ+LfylsdexC6FPC//WWyYTDaFPC//WWyYTDaFPC//WWyYTjQQ4tAiHFjGL0MBhc8HV7kdzCX3VXHC1+9e5hH7tYqtvdndef253/iQopA0OLcM3WoRDi3BoEQ4twqFFOLQIhxbh0CIcWoRDi3BoEQ4twqFFZA79DCyAM2C/uej7/vvAOXADvFQL/RM4iWQAp71bidDPGSMvxR58sxViQ1lEcoDbCqHPIjnApwqhDyI5nePWh44tgWy70glV3ZVOqOqudEJVd6UTqrornVDVXemEqu5KJ1R1VzqhqrvSCVXdlU6o6q50QlV3pROquiudUNVd6YSq7konVHVXOqGqu9IJVd21zufYCvEr9QcGC3GvCH2x6ZUJ+KwIvQs8Ml++AzvNQ//zWePHmUY+kkReutlfuveq+A/kE3DXPReym2yMMcYYY4wxxhgTuXkDb/0B3KqLFqEAAAAASUVORK5CYII=",
            "saveAll": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAACY0lEQVR4nO3cPW7VQBiF4REgQApsIFAjKugCS4B10PJThpKSMvxshIYlgKgIWwAqOgRSoHrRgIVQZBvPeObcsX2eerjz+Y3joMnNDcHMzMzMzGyLgIvAI+Ad8J0JZu6X9JojYzwJSwFcBT5MifuvmXv2Sl2/mNjdnZwcOZq5b6/U9YuJ3T0usoS2Qrcdu3smryV0u7GBb2QK8/ZNes3E0Z6G1uRGjmrsW3DOtmJnXMBfNfYtPGc7sTMv4Lca+1aYs43YuwqtnLOJ2BsJvfvYzBAWMmfV2KfPLipdwH7xwftn3C8UmupnFyNr5zgsOvjwjI8ppPrZxcj6OX7G2LXu7O5OPuz2KaL62cXI+k0Jtc8uHLp86N6zC4cuH7qXQ//h0CIOLeLQIg4t4tAiDi3i0CIOLeLQIg4t4tAiSwx9AhwBB8BesQsYnnMPuAU8A37kDl1yoKQNMuf9BNwIOwLc7GZYdeiTXUY+FTv5zl5S6KPQCOD5mkMfhEYAt9cc+lJoRJxltaFDYxxaxKFFHFrEoUUcWsShRRxaxKFFHFrEoUUcWsShRRxaxKFFHFrEoUUcequhh34FNeeDURboqyL0tdIf9bNAbxWh7wysf8h23FeEfjGw/gJwzPq9B84rQn8Ezo78kf7xyiNfKRb5P6GjeyP/Lt7ZD+JzbCU/IOM1vImPi6J38sTQn4HLxTfdoglf6ddDjxBLMPHbKr7H+EzK61pe6OiVHyOa0NGX7oNUzs3Zc5PIE989/xK4C1xv6R2jzVrJf830ZxcZoX12oeCzCxGfXQj57ELIZxdmZmZmZmZhfX4BCA6DqXhR6dwAAAAASUVORK5CYII=",
            "undo": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAC1UlEQVR4nO3cz4uNURzH8S8ZimwoIqykyJ6bv4CEsBUri8kCGylTiH+ADJaSv2CSjZ9rtmOUO9lJzSS/Fn7OW6f73NwmwzzPzD3ne879vHazO/c9T+c59zznuWYiIiIiIiLyB3Cx50/pV2QA1Y0QOVDoCJEDhY4QOVDoCJEDhY4QOVDoCJEDhY4QOVDoCJEDhY4QOVDoCJEDhY4QuY++Ae+BNvAYuAWcAnYCS7L+5zqK/D/vgNvAnuyiZxR5tgngBDBk3mUcudcb4Ih5VUjkXg+ALeZJgZG7PgBHzYuCQwczwIh5UXjs4Dqw1DwAzlG2UfNiAK7sC+ZF4Vf2DHDQvCj8yp4GNpsXHjaVgCFgHbALOF3td/xYhNj3zROP26TAGuAS8HmBsQ+bJ143/oH1wJ0FhJ4Elpkn87lBWrqxnQS+N4x93Lzx/HAW2N9w7n7pcov1X1e2pR9buFk20TKPPB+gAe42CH3TvOIvV7Y5UC0FPzV4UuNv+pgrtjkBXG5wVe8wz3B4bBdY2+DGOGzeUV3Z5gjwpGboG5YDnL1aAZypGfpR6jFnCWjVDD2ZesxZovP1vI6p1GPOErCiZuivqcecJRQ6Dk0dkehmGAlwtuYcreVdE8CzIr+weFLsV3BvgKvUtz31uLMCbAC+1Iz81vU2qUfAvayPihW60ujanXrs2QAOAD+pbzz12LNB57hB09NLx1KP3z1gY8M5uavt7gCNw3XylQari9kOpf4sbgDLqw2iVnWze9pwLp5tzEoFrKpivQA+ks4UsMlKBGyrjl95OIi+10oErAZe4cN5KxUwgg9l79DRWUalds3N6299fHb3K/GcXO504SR0eClonw0K4HWCyGPFLuHmEl6ijBi47eo9wgTLu4k+Bx4PG0QDv3cBbK1iLKbwZGTU7asRqQArq/dMnle/pTHfH6+arub5h1XYYfcHx0VERERERERERESseL8BBy3/MpQdp94AAAAASUVORK5CYII=",
            "redo": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAC2ElEQVR4nO3bTW/NQRTH8SFKQiwQDxssWAnrK3gFggWJrbAUlJWFJvey6o5EPHXT8B6EBbUXO9E2qWCHBJHopi6+MjE3uWkl7cxtZ86Z//m8gnN/d3L+8+icMcYYY4wxxhgZgNHSNTQC/1jYmYK2sDMGbWFnDNrCzhi0hZ0xaAs7Y9AWdsagLeyMQVvYGYO2sDMGXU/YwCrgAHARuA9MAG+Bb8AcMnSc4nCPAGPAZ3TQEzYwBJwFptFJftjAaeAD+skMG9gNPKUussIGTgBfqdOok8D/68Af6tUpHfBq4A516xQNOQR9i7q1pbSLmnUkhHys8p7cljKF80vmWnWcBMs0T+4Cz4FhoAVs8yvJFapXZch+xTeIH6G3b8pYs7qQhwZcVo/7kVugbj0he8C5xIB/AVcL1i3/wzdvq3M6sRcfLVy7jpHshf3kFBcE1C5/JPeETftY404AFSO5r218SphdbHcCqBjJXjjji9V2QkitawHfZyND/plznrwY0e2iXzitjvHMCSJ+JPcALyKDHnaCiB/JPcD7yKBbpWtWCfgSGfTW0jWrlHCDaG3pmlWyoDOx1pEJ8C6ydbRy1VaVcOMzxuXSNauUsGCZKF2zSglL8C6wuXTd6gD7iXe9dN3qhG3Sj5FBzwI7SteuDvAgYVQ/LF23OsBh0lwqXbvG9jGVEHTXXx8rXb8q4T2KuusG6oQLNLFbpv0e2Qdy6WGfYjCzwA1gy8oOiwoATxhcN5zcXAEO+hNz215dGPSuwo+CvgOvwp+0wdUMOC7kIvobYK+rGTCCDFPARlcz4CYyjLiahedvt0unDMy4JghtpGTP/g2sc00QXmrFXk1YLs0J2gN2Ao/JrxmtYz7gZMKh7iCuuaYC1gBngMkVDnmy+undUgGHgHsJJzWLeQ3sKf37RAL2AeeBu+FR50z4iM5FLMFfhseg60v/HmOMMcYYY4wxxhhjjDHuf/4CUwgDGss7Nn8AAAAASUVORK5CYII=",
            "folder-icon": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAACXklEQVR4nO3cv04UURTH8aFCrEQSYmGhBJ5ALXgC18Q30DcwiIWWoNFnUB6BBDp6bUz804lWSiXEB4AlYtyYr5nkFhsh4xnmzrk7c3+fF7hnvplsZg/sFIWIiIiIiIiISKaAC8Aq8BE45vz+APvAJrCc+romCnAV2G0Qtyr689TXN0l3chuRxz0ochc+Ltp2AiwUOQufyR52ipwBQ/zcLXLlGHnSlU9aH4CHwLRC+/hUPonpjvaLHe/Odhq6q1YU2sd7hfYxVGgnCu1EoZ0otBOFdqLQThTaiUI7UWgn0bd4IiIiIvEAM8AzYA8YeT0i9cAoNFsv/+HIEvld6ol74G3Zsir009QT9shaVejy1pc4vlaF/hXpEIGfuqN9fKsKveE0RA5eVYW+k3q6HhlUhZ4GjlJP2ANDy7P0duope2CrMnIIfT/1lD1wzxL6sr56N/4qPvff0CH2m2ZnZe21KXII/Sj1tB22Wif0tdTTdth1c+gQ+3PqiTtot1bkEPpF6qk7qP4vgIFbqafuoJvnCT0FHKSevEN+lM1qhw6xtWSKsUQyhB7UOCh3t5uE1pLJvkRq9ntDLZkiLZEMobVkirFEMoS+BPw2HJbzEmm2cegQW0umGEskQ2gtmWIskQyhtWSKtUQyxNaSKcYSyRBaS6bT4r9GrlyYnHFQ7m60EVpLplhLJENsLZliLJEMobVkirFEMi6ZDscOy9VhK69j+ye2Pj7gZauRQ+grmf/lZR+Ybz10iL0UDszNd2DRJfJY7IvAE+BLeFNuX52Ea3xcXrNrZBERERERERGRYjL9BcEs+3kWPNUUAAAAAElFTkSuQmCC",
            "folder-arrow": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAABVklEQVR4nO3aPU7DQBBA4SUFUHBwqIhEH+5AEXEiOABCKR8y8jaAkA3Z8f68r4wsZebFdiwlKUmSJEmSJEmSJEmSJEmSFAu4Au6AV+AFuJ1e83M4b+RL4InvnoFrY5eNnBk7IHJm7IDImbEDIhs7MHLmmb3wEe7I744Lj/HR7x9n8ufZuubYH99sVPwhnLEDImfGXogz3AKMHRA5M3ZgGPyCjAti7MAQw8cm8NIeNjYbLD5c7C0XZpTYNSxKBTMUVdOCVDRL94tR4UzdLkTFs3W3CA3M2M0CNDRr84PT2szNDdzi7M0M2vIO1Q/Ywy7VDtbTTiv+EtDcz/3UtBvwUMUg28belx5iB7z3GnlF7DfgIhUOfeo58sLYU4NdKgl47D3ygtiHVBpwM8c+zZfQfY+Rv8Tez7tOOx+mBilK0XtUhaZ9R9tZkiRJkiRJkiRJkiRJUmrMB8iTOG5Bg5VCAAAAAElFTkSuQmCC",
            "execute": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAACLUlEQVR4nO3dMYoUQRTG8RZRERQ2EQ011sQLeItNDb2CeIMVFTHcK3iF3guMuRNPMGuwywTiJj3g/E16QBBl131Vr96r73eCqo+G7q/7FT0MIiIiIiIiGQG3gbfAN+Ac+Ag88F5XOsARf/oOvAHueq8vjflK/ps18Aq46b3O8LicJXDovdYegt4bgefeaw6Jq9sBn4En3mvPHvTeBHwCDrz3EALXtwFeA3e895I96L0V8BK44b2nJmFvAbzw3lcPQf/+hPLMe3/NoKwtcAw8HHpHHRdz1b8/9Iq61t1Wenwsu6v0+DrpptLjb9dFpacdU+pKT3s2KSs97VqlqvS0b5Gi0hPHGLrSE8t2rvSPhmiI6SJcpSe2dZhKTw7L5is9uZw0W+nJZ9dkpSevqalKT36bJio9/Vi5Vnr688Wl0tOvsWqlp2/befD+loKu472CruNcQdehoCt5pyu6/M3wg26GZenxrjAVlsJUwQvTS6XC9Jq0ML34r0CfsgrTx9nCNG5QmAZoCot7yos4Rg05lqWx3cI0iN5FZbZGO6amJouseadLq5XZmnPIY7PTn9acAl42P89srXLA6zAT+tYqBfxjPnNyb+hV4YC3YSuztcI3uqfe+2tGgYAXKU66WjMMeJXq7LY1g4A3KSuztWsEPKWuzNb+I+Cfc2V+7L32UK4Y8thNZbZ2yYC/dleZrQGn/wi438psTT9TqPt7kKP5yj7T70FERERERESGeH4Ba6DZnW6HaMEAAAAASUVORK5CYII=",
            "clear": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAC4klEQVR4nO3dQW7TQBTG8VmQFrIBLgZh1XIStpXgAqwQJRJnANGmHIJCWSFRwYr2FC9/ZDtVSRsSJ43nvXl+n2SpUltp5qdPiT0ZxylFIpFIJBKJRCKRSCRPgAHwDJExIt8QuUDkcvbzuP4dDDINx2eAfUTOmU5ZelR/A/va4y0uwD1EXq8Evg1+COxoj7+IALuIHK2NfI09Ae5rz8N0gB1EPm6MfI39GXigPR/fyNPAzocc2BmRAzsjcmCnfMh9xiY3ch+x0ULuEzbayH3AxgqyZ2ysIXvExiqyJ2zuukCUD3tS7Kof1pt8G/t9Ki2U0uSbBzxPpYTSmjzf6t9FvIRQapPnWz1KlkPJTZ5v9TgZR/6gjrQd6NNkMXhCbqAvk7XgDbmBvkiWgkfkBvpLshK8IjfQh8lCXJzCTZcc8FTb2HeTp3Wbf6lfsMya/GnFQI8ReVlwm/fsN1nk5GorFvCiwDa/KaPJzO93Q+SgIGTdZdJ1m3wzRTR7yfiLQC4C2wuyaWxvyCaxvSKbwvaObAK7L8iq2H1DVjnPNoA8aHEx0tnNN+TAtnDzUHXZ2WIXT6eDpEts7SbXE4Q9K02gC2wTTW5umPyh2eROsS00uZ4UPLHYBLaBbaHJV6lv5V08yO/AUHlsBy6Qq1QfQFrepcMm2NaQqyDy5z/Qj5KRsA62ReQV0I+ToSDyqljkEl46Wn/abhl5xZvhmfaboRvkKtXehSUTOKomqji2XRfI/6xxnFs74afN1l8rFyNbvATP2mw8NXmDRaUs7cFjkxdMcKLZbDw32Uqb8N5kCxOmb8gaE6evyDkB6DtyDggCuXsQArl7GAK5eyACuV0qxHqj+eqN6MMF/zvsxcVIZuyzelUQHs6OUf0ZZCCrf0nrSTS5a2wJ5LaLQMd3QI7X5AxfDf9W/YZJ5w87+Kl+s6STx3eMEHmHyNfZ4zuq43T2cIPqTCQe3xGJRCKRSCQSiUQiKVP+AmTgs+tI8fSDAAAAAElFTkSuQmCC",
            "console": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAACQklEQVR4nO3awU4TURTG8dGFlAVvwDPiY5CyMYoLXOkzmCA8AuzgIawkLkxsUTff+cyUWVSgpdg7554z/f7JXXaY+eX2TGmnaZRSSimllFJKKaW2NJIjkq8JXBKY0YxbtYAZgQuSByR3+kLeJ3Bd/WItyGotyP3SyCMh22PYV0V39nxc1N5BFnSRB+Wg25lc+4Is6AIuSkJPq1+QBV3AtBx07Yux4It8IWgTNKvvRO1oq4+n0WH1YTWjTdCsveu0o60+lEaH1UeMMKObLYuACdohQTslaKcE7ZSgnRK0U4J2StBOCdopQTslaKdCQ5PcJfChe5zqO4Gj3h6n2mroFtnuvRb4khE7LHR7AkufCUE+7LDQ3cn9XPo9bjLs6NBvVn5pngg7NjS5M8ccAHZo6PnryVcEPj+Bfd4+HtwELjz0ULBTQA8BOw109pmdCvoZ2IdNsNJBrzVGgJsmWEOF/toEKx00NTr6h+Z6yGe6GerjHUOPDib/DJ1iRnMAyOGhu5l8usZMHq3xS817Aj9WHus5qz1We0xyNz808G5T5O44J8WAH57DSWpoki8J3G6MfHecXz1C37Z/Izv0702QF44j6JVIwMdNkBeOo9HxxG7cI/CJwJ/ukYO3//PPSHczPO7hZng8iJvhP29/FjqhSqWAHkKCdkrQTgnaKUE7JWinBO2UoIcOrWWCpudG0I62ZNDARGPCln0x9a0Icgc9FrQtgx6Xg777cXWsnW2LwJO5ScCHMZVSSimllFJKKaWanvsLcUUQHAHImrwAAAAASUVORK5CYII=",
            "attach": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAADZ0lEQVR4nO2cO4wNURjHP494S4SEREUiIhoRUYmIQiUKKqGg0KMiGo2g8IrnolDSErtREaUSQRCJ1wqJZ7yC/e9PZu8mi7XMvXfOzLlnvl9yq5ubO+c3//nOzJlvxsxxHMdxHMdxHMepDmA80iGkt0i9SHuBcRVuUpognaS/n98+Une2A6retmQAViH1DxPdkH0FmFD1NnY8wDSkZ3+V7LKLA+n8PyW77PYB1uaS7LJbB5iJ9Kop0V6zmwfpctOSXXZzAFtaluyy8wHMQfrQtmgvIyMDjEa6Vohklz0ywPZCJbvs4QALkL4EEe1lpAEwFulGMMkuuwF9fbuDS667bGAx0vfSRNdRNo015lulSq6jbKQDlUiuk2xgOZIqFd2Q3ZPszQNgCtKjyiUPyd5nKYK0p3K5v4vutRQBZiHdiUj0a0sVYpItHbSUIQbZUlc0bQvAJGAd0hGk60gvkD4Pbug7pPtIl4BdwNKOkJ2NAVZbRAs9Z5E+NjmIh8C27OwiStnSBWBGeIP/H/j0gUOq3fNc6SWwGRgVhWzpDbDeYgBYgfS84AFeypOgoLIbXU2zLQaAjcEWeKRHwLycd79vF/i/n4GteY6q0kA6FfjQ7QXml5bsbOKGuRYb2V5HOh5Y9ktgYdBkS1+BHcAYi5WOly3dBBZZJzAo+0RHyZZ+IO2P5uIjSdnS3WYvlKIietlSP9JpYLJ1OtHKlh4DKy0lBmWfjujUbx8w1VKEiJKdPJSX7PguMhKV/SCK1bWalJHuqNYnKpZ9Jqhs2FT1OOshWwOTY66bB3WRfTZgqrdVPcaY+ud6Qk6MVncILXko1UusrgDjBm5RhZbcEL3T6ghlJXmofFy0ukEeydn3RU6Q0j2rE+QpF4M9x4Ve1EjvrS6QN8m/9BoXdp4t9VkdaCbJNvy37Sdb+mSp00qSC1+Ikp5ayrST5EKTLV21VClSctuypQOWIkWUi0LLCKyx1AiR5LaSnb1SAiZaSoRMcsvJlrosJcqUnFt21n2UowO1YyijXLTU6ycdtVSoIskjyO764z+fZC8XtBSIQfJfZUvfgGWWAjFJ/kP2KWCDpUCMkpME6ZhLLueVZ42HMT3JwUV/dcklgHTOa3J5LyY5N5Ds7PFj6bBPfAHxJkLHcRzHcRzHcRzHcSw+fgIhCpbOR6lhggAAAABJRU5ErkJggg==",
            "newTab": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFoAAABaCAYAAAA4qEECAAAACXBIWXMAAAsTAAALEwEAmpwYAAAB1klEQVR4nO3byUoDQRRA0ezirP/g9HkOIILDQvDrVNw4G8FPMIIuw5U2DQ5E7YaOlXp9D2STTV5f3qIDVZ2OJEmSpPCAaWAq9RwhAUvAMfDIhwfgCFhMPV8IwPq3wN8VwddSz5k1YA7o8bc7YDb1vNkCdqluJ/W82QLOa4Q+Sz1vtoDXGqFfUs+bLWpKPW+2MLShQ8GNNnQouNGGDgU32tCh4EYbOhTcaEOHghtt6FBwow0dCm60oUPBjTZ0KLjRhg6Ftm50cb4N2C5OBQHPtE+/fPatsZ31K05sAtepn3SCXAEr4zjVaeTRp1ibO58NHI74EQ0dNBm6OOyt0XpNRe4Cgx9+RLy36Ro6l9DlVle53tBWvUYil6EPUj/NBNtr+vWueG/UV7fAQmOhy9grxv7iAlhuNPKn2DPAJnBa/h1tmz5wAmwULTpRUFPqebOFoQ0dCm60oUPBjTZ0KLjRhg4FN9rQoeBGGzoU3GhDh4IbbehQcKMNHQputKFDwY02dCi40f8Wul+j9dM/jRUPw4s5VZ2knjdbDG+AVbWRet7cr9tdVYh8GeosXArAKnDzS+TrsZ3qbBtgHtgvbx4Mys99+d186vlCYnh5qZk7I5IkSZI6k+wNJgs9CuOiKBgAAAAASUVORK5CYII="
        }

        function loadIcons() {
            document.querySelectorAll('img').forEach(img => {
                if (img.id && imgIds[img.id] && img.src !== imgIds[img.id]) {
                    img.src = imgIds[img.id];
                }
            });
        
        }

        loadIcons()

        
        const versionLabel = document.querySelector('#version_app')
        const editorContainer = document.querySelector('.editor-container');
        const tabsContainer = document.querySelector('.tabs-container');
        const newTabButton = document.getElementById('newTab');
        const attachButton = document.getElementById('attach');
        const executeButton = document.getElementById('execute');
        const dragRegion = document.querySelector('.drag')
        const statusDiv = document.querySelector('.status');
        const statusText = document.getElementById('statusText');
        let injecting = false;

        function setStatus(kind) {
            if (statusDiv) statusDiv.className = 'status' + (kind ? ' ' + kind : '');
            if (statusText) statusText.textContent = originalUI ? 'Status' : kind === 'on' ? 'Attached' : kind === 'waiting' ? 'Waiting for game…' : kind === 'busy' ? 'Connecting…' : 'Disconnected';
        }

        function refreshStatus() {
            if (statusRequestPending) return Promise.resolve();
            statusRequestPending = true;
            return pywebview.api.GetStatus().then(response => {
                const result = JSON.parse(response);
                injectionState = result.attached;
                if (result.attached) {
                    if (result.state === 'menu' || result.state === 'loading' || result.state === 'teleporting') {
                        setStatus('waiting');
                    } else {
                        setStatus('on');
                    }
                } else {
                    setStatus('');
                }
            }).catch(error => {
                console.error('Error fetching status:', error);
            }).finally(() => {
                statusRequestPending = false;
            });
        }

        setInterval(() => {
            if (!injecting && !document.hidden) refreshStatus();
        }, 3000);
        const minimize = document.querySelector('#minimize')
        const closeButton = document.querySelector('#close');
        const folderHeaders = document.querySelectorAll('.folder-header');
        const consoleButton = document.getElementById('console');
        const leftContainer = document.querySelector('.left-container');
        const resizeHandle = document.querySelector('.left-container-handle');
        const topIsland = document.querySelectorAll('.top-navigation > .icon-container')

        const settingsType2Buttons = document.querySelectorAll('.settings-option-button-2:not(#seasonEnabled)');
        const fontSizeSlider = document.getElementById('fontSizeSlider');
        const resetEditorSettingsButton = document.getElementById('resetEditorSettings');
        const editorSettingDefaults = { luaSuggestions: true, minimap: true, smoothCursor: true, smoothScroll: true, fontSize: 14 };

        function setToggleVisual(button, enabled) {
            button.setAttribute('data-enabled', String(enabled));
            button.setAttribute('aria-pressed', String(enabled));
            button.classList.toggle('on', enabled);
        }

        const mainBackground = document.querySelector('.main-background');
        const settingsBackground = document.querySelector('.settings-background');
        const hubBackground = document.querySelector('.hub-background');
        let activeNavigationView = 0;
        const autocompleteData = {};
        const handles = ['top-left', 'top-right', 'bottom-left', 'bottom-right', 'left', 'right', 'top', 'bottom'];

        const orgDuration = {};
        let editors = {};
        const editorFiles = {};
        const editorKeys = {};
        const editorViews = {};
        const editorSubscriptions = {};
        const editorSaveStates = {};
        const closingTabs = new Set();
        const tabElements = {};
        let currentEditorId = 0;
        let activeEditorId = null;
        let activeTabElement = null;
        let sharedEditor = null;
        let editorWidth = 0;
        let editorHeight = 0;
        let resolveEditorReady;
        const editorReady = new Promise(resolve => { resolveEditorReady = resolve; });
        let injectionState = false;
        let resizeState = false;
        let tabsDirty = false;
        let tabsRevision = 0;
        let tabsSaving = false;
        let statusRequestPending = false;
        let workspaceFetching = false;
        let workspaceRefreshQueued = false;
        let scriptsFetching = false;
        let scriptsRefreshQueued = false;
        let windowResizeFrame = null;
        let sidebarResizeFrame = null;
        let sidebarResizeX = 0;
        let sidebarLeft = 0;
        let reduceMotion = false;

        // Only known color roles reach CSS or Monaco. Store overrides so future defaults still apply.
        const themeGroups = {
            Interface: {
                shell: ['Window', '#303030'], surface: ['Background', '#242424'],
                card: ['Cards', '#2b2b2b'], sidebar: ['File panel', '#282828'],
                text: ['Text', '#e2e2e2'], muted: ['Secondary text', '#b6b6b6'],
                popup: ['Menus & popups', '#303030'], line: ['Borders', '#454545']
            },
            Controls: {
                button: ['Buttons', '#383838'], hover: ['Hover', '#454545'],
                accent: ['Primary button', '#e2e2e2'], accentText: ['Button text', '#242424'],
                active: ['Active tabs', '#454545'], selection: ['Selection', '#264f78']
            },
            Editor: {
                editor: ['Editor background', '#242424'], code: ['Code text', '#b0c4de'],
                numbers: ['Line numbers', '#858585'], cursor: ['Cursor', '#aeafad'],
                currentLine: ['Current line', '#292929'], console: ['Console', '#242424']
            },
            Syntax: {
                keyword: ['Keywords', '#c586c0'], string: ['Strings', '#ce9178'],
                comment: ['Comments', '#608b4e'], number: ['Numbers', '#b5cea8'],
                functionName: ['Functions', '#dcdcaa'], global: ['Globals', '#569cd6'],
                types: ['Types', '#4ec9b0'], parameter: ['Parameters', '#9cdcfe'],
                constants: ['Constants', '#4fc1ff'], operators: ['Operators', '#b0c4de']
            },
            Alerts: {
                success: ['Success', '#7dffa8'], warning: ['Warning', '#ffc251'], error: ['Error', '#ff7777']
            }
        };
        const editorColors = {
            'editor.background':'editor', 'editor.foreground':'code', 'editor.lineHighlightBackground':'currentLine',
            'editor.selectionBackground':'selection', 'editorCursor.foreground':'cursor',
            'editorLineNumber.foreground':'numbers', 'editorLineNumber.activeForeground':'text',
            'editorWidget.background':'popup', 'editorWidget.border':'line', 'editorWidget.foreground':'text',
            'editorSuggestWidget.background':'popup', 'editorSuggestWidget.border':'line',
            'editorSuggestWidget.foreground':'text', 'editorSuggestWidget.selectedBackground':'active',
            'editorHoverWidget.background':'popup', 'editorHoverWidget.foreground':'text',
            'menu.background':'popup', 'menu.foreground':'text', 'menu.selectionBackground':'hover',
            'menu.selectionForeground':'text', 'menu.separatorBackground':'line', 'menu.border':'line',
            'input.background':'surface', 'input.foreground':'text', 'focusBorder':'muted'
        };
        const syntaxColors = {
            C586C0:'keyword', CE9178:'string', '608B4E':'comment', B5CEA8:'number', DCDCAA:'functionName',
            '569CD6':'global', '4EC9B0':'types', '9CDCFE':'parameter', '4FC1FF':'constants', B0C4DE:'operators'
        };
        const palette = {};
        const defaults = {};
        const colorFields = new Map();
        const themeFields = document.getElementById('themeFields');
        const themeSave = document.getElementById('themeSave');
        const themeUndo = document.getElementById('themeUndo');
        let updateEditorTheme = () => {};
        let themeFrame = 0;
        function scheduleEditorTheme() {
            if (themeFrame) return;
            themeFrame = requestAnimationFrame(() => {
                themeFrame = 0;
                updateEditorTheme();
            });
        }
        let appliedTheme = {name: 'Dark', colors: initialColors, image: '', dim: 70};
        let imageData = '';
        let dimming = 70;
        let libraryNames = [];
        let loadingLibrary = true;
        let selectedCopy = null;
        let savingColors = false;
        const validColor = value => /^#[0-9a-f]{6}$/i.test(value);

        document.querySelectorAll('.settings-rail nav button').forEach(button => {
            const panel = document.getElementById(button.getAttribute('aria-controls'));
            button.prepend(panel.querySelector('h3 svg').cloneNode(true));
            button.addEventListener('click', () => {
                document.querySelectorAll('.settings-rail nav button').forEach(item =>
                    item.setAttribute('aria-pressed', String(item === button)));
                document.querySelectorAll('.settings-section').forEach(item => item.hidden = item !== panel);
                resetEditorSettingsButton.hidden = panel.id === 'themePanel';
                if (panel === effectsPanel) selectSeason(editorSeason || previewSeason);
                else refreshSeason();
            });
        });

        const themeName = document.getElementById('themeName');
        const themeCopy = document.getElementById('themeCopy');
        const themeExport = document.getElementById('themeExport');
        const imageDim = document.getElementById('imageDim');
        const removeImage = document.getElementById('removeImage');
        const themeFile = document.getElementById('themeFile');
        const imageFile = document.getElementById('imageFile');
        const themePanel = document.getElementById('themePanel');

        function updateThemeActions() {
            const changed = imageData !== appliedTheme.image || dimming !== appliedTheme.dim ||
                Object.keys(palette).some(key => palette[key] !== (appliedTheme.colors[key] || defaults[key]));
            const busy = savingColors || loadingLibrary;
            const invalid = !!themeFields.querySelector('[aria-invalid=true]');
            themeUndo.disabled = busy || (!changed && themeName.value === appliedTheme.name);
            themeSave.disabled = busy || invalid || !changed;
            themeCopy.disabled = busy || invalid || !themeName.value.trim();
            themeExport.disabled = busy || invalid;
            imageDim.disabled = removeImage.disabled = !imageData;
            const matches = colors => Object.keys(palette).every(key =>
                palette[key] === (colors[key] || defaults[key]).toLowerCase());
            const selected = selectedCopy && selectedCopy.image === imageData &&
                selectedCopy.dim === dimming && matches(selectedCopy.colors);
            for (const item of themePanel.querySelectorAll('[data-preset], [data-copy]')) {
                const isCurrent = item.dataset.preset
                    ? !selected && !imageData && matches(presets[item.dataset.preset])
                    : !!selected && item.dataset.copy === selectedCopy.name;
                item.dataset.selected = String(isCurrent);
                item.setAttribute('aria-pressed', String(isCurrent));
            }
        }

        function isLight(hex) {
            const [r, g, b] = hex.slice(1).match(/../g).map(channel => parseInt(channel, 16));
            return (r * 299 + g * 587 + b * 114) >= 150000;
        }
        function setColor(key, value) {
            if (key === 'shell') document.documentElement.style.setProperty('--scheme', isLight(value) ? 'light' : 'dark');
            palette[key] = value;
            document.documentElement.style.setProperty('--' + key, value);
        }

        function applyColors(colors) {
            for (const [key, {picker, hex}] of colorFields) {
                const value = validColor(colors[key]) ? colors[key].toLowerCase() : defaults[key];
                setColor(key, value);
                picker.value = hex.value = value;
                hex.removeAttribute('aria-invalid');
            }
            updateEditorTheme();
            updateThemeActions();
        }

        for (const [group, entries] of Object.entries(themeGroups)) {
            const heading = document.createElement('h4');
            heading.textContent = group;
            const grid = document.createElement('div');
            grid.className = 'swatches';
            themeFields.append(heading, grid);
            for (const [key, [label, fallback]] of Object.entries(entries)) {
                defaults[key] = fallback;
                const field = document.createElement('div');
                field.className = 'swatch';
                const picker = document.createElement('input');
                picker.type = 'color';
                picker.setAttribute('aria-label', label);
                const hex = document.createElement('input');
                hex.type = 'text';
                hex.maxLength = 7;
                hex.spellcheck = false;
                hex.setAttribute('aria-label', label + ' hex');
                hex.title = 'Six-digit hex color, e.g. #303030';
                colorFields.set(key, { picker, hex });
                function preview(value) {
                    if (!validColor(value)) {
                        hex.setAttribute('aria-invalid', 'true');
                    } else {
                        hex.removeAttribute('aria-invalid');
                        picker.value = value;
                        setColor(key, value.toLowerCase());
                        if (Object.values(editorColors).includes(key) || Object.values(syntaxColors).includes(key)) {
                            scheduleEditorTheme();
                        }
                    }
                    updateThemeActions();
                }
                picker.addEventListener('input', () => preview(hex.value = picker.value));
                hex.addEventListener('input', () => preview(hex.value));
                hex.addEventListener('blur', () => {
                    hex.value = palette[key];
                    hex.removeAttribute('aria-invalid');
                    updateThemeActions();
                });
                field.append(picker, label, hex);
                grid.appendChild(field);
            }
        }
        function makePreset(colors) {
            return {
                sidebar: colors.surface, popup: colors.card, line: colors.button, console: colors.editor,
                currentLine: colors.shell, selection: colors.active, cursor: colors.accent,
                numbers: colors.muted, code: colors.text, comment: colors.muted,
                functionName: colors.accent, operators: colors.text, ...colors
            };
        }
        const presets = {
            Dark: {},
            Christmas: makePreset({
                shell:'#12372e', surface:'#0c281f', card:'#1b4237', editor:'#0b211c',
                text:'#fff9ec', muted:'#c6dccf', button:'#31574b', active:'#9b263f', hover:'#426859',
                accent:'#ffda81', accentText:'#361b10', keyword:'#ff8894', string:'#96e7ae',
                number:'#ffd49b', global:'#8cdce1', types:'#a3efc1', parameter:'#ffcacc',
                constants:'#ffe3a1', comment:'#93bca6', success:'#88edaa', warning:'#ffcf6a', error:'#ff9297'
            }),
            Light: makePreset({
                shell:'#eef0f4', surface:'#ffffff', card:'#f3f5f8', editor:'#ffffff',
                text:'#202531', muted:'#535e70', button:'#dfe4ec', active:'#cdd9ed', hover:'#d8dfeb',
                accent:'#274fa8', accentText:'#ffffff', keyword:'#87349b', string:'#9c4218',
                number:'#006852', global:'#1453a3', types:'#076659', parameter:'#305b87',
                constants:'#1057a2', comment:'#526d56', success:'#116a42', warning:'#854900', error:'#b3273d'
            }),
            Halloween: makePreset({
                shell:'#281e32', surface:'#17121e', card:'#34253f', editor:'#120f17',
                text:'#fff1dc', muted:'#d4bfdc', button:'#493653', active:'#633b80', hover:'#573f67',
                accent:'#ff9a38', accentText:'#241307', keyword:'#cf99ff', string:'#b4ed78',
                number:'#ffcf68', global:'#ffab59', types:'#95dfbc', parameter:'#efcaff',
                constants:'#ff9676', comment:'#a493b5', success:'#b4ed78', warning:'#ffcd60', error:'#ff8484'
            }),
            Easter: makePreset({
                shell:'#eee6fb', surface:'#fffdf6', card:'#faf6ff', editor:'#fffef9',
                text:'#392e4b', muted:'#635376', button:'#e6daf7', active:'#bce9d5', hover:'#ffe5a8',
                accent:'#7341a1', accentText:'#ffffff', keyword:'#a03269', string:'#237053',
                number:'#86501a', global:'#455aa4', types:'#156861', parameter:'#714091',
                constants:'#944827', comment:'#586858', success:'#176945', warning:'#874c00', error:'#ad264b'
            }),
            Terminal: makePreset({
                shell:'#0d160f', surface:'#070c08', card:'#142119', editor:'#050906',
                text:'#d5fada', muted:'#98cba3', button:'#203c28', active:'#255634', hover:'#294931',
                accent:'#77fb87', accentText:'#06120a', keyword:'#7dff93', string:'#d2f79a',
                number:'#e4e990', global:'#67e2ab', types:'#90e8bf', parameter:'#bcf7ca',
                constants:'#d3ffa0', comment:'#81ae89', success:'#71ff82', warning:'#f2d370', error:'#ff9283'
            })
        };

        const seasons = {Christmas: 'Snow', Halloween: 'Bats', Easter: 'Petals'};
        const seasonPrefs = /*season-settings*/{};
        const effectsPanel = document.getElementById('effectsPanel');
        const seasonPreview = document.getElementById('seasonPreview');
        const seasonEnabled = document.getElementById('seasonEnabled');
        const seasonSpeed = document.getElementById('seasonSpeed');
        const seasonDensity = document.getElementById('seasonDensity');
        const motionPreference = matchMedia('(prefers-reduced-motion: reduce)');
        let editorSeason = null;
        let previewSeason = 'Christmas';
        let seasonSave = Promise.resolve();

        function saveSeasonSettings() {
            const data = JSON.parse(JSON.stringify(seasonPrefs));
            seasonSave = seasonSave.then(() => window.pywebview.api.SaveSeasonSettings(data))
                .catch(() => notify('error', 'Could not save seasonal effects.'));
        }

        // One canvas moves between the editor and the settings preview.
        const seasonLayer = document.createElement('canvas');
        seasonLayer.className = 'season-layer';
        seasonLayer.setAttribute('aria-hidden','true');
        const brush = seasonLayer.getContext('2d');
        let seasonFrame = 0;
        let lastDraw = 0;
        let seasonTime = 0;
        let runningSeason = null;
        const particles = Array.from({length: 180}, () => ({
            x: Math.random(), y: Math.random(), depth: Math.random(),
            phase: Math.random() * Math.PI * 2
        }));

        function drawParticle(kind, t, phase) {
            if (kind === 'Christmas') {
                brush.fillStyle = '#fffdf3';
                brush.beginPath();
                brush.arc(0, 0, 2.1, 0, Math.PI * 2);
                brush.fill();
                if (phase > 4.5) {
                    brush.strokeStyle = '#fffdf3';
                    brush.lineWidth = 1;
                    brush.beginPath();
                    for (let i = 0; i < 3; i++) {
                        brush.moveTo(-5, 0);
                        brush.lineTo(5, 0);
                        brush.rotate(Math.PI / 3);
                    }
                    brush.stroke();
                }
            } else if (kind === 'Halloween') {
                const lift = Math.sin(t * 9 + phase) * 7;
                brush.fillStyle = phase > 3 ? '#b88ad6' : '#f49a49';
                brush.beginPath();
                brush.moveTo(0, 5);
                for (const side of [-1, 1]) {
                    brush.moveTo(0, 5);
                    brush.quadraticCurveTo(4 * side, -1, 8 * side, 3);
                    brush.quadraticCurveTo(10 * side, -2, 15 * side, lift - 5);
                    brush.quadraticCurveTo(9 * side, lift - 7, 3 * side, -2);
                    brush.lineTo(2 * side, -6);
                    brush.lineTo(0, -3);
                    brush.closePath();
                }
                brush.fill();
            } else {
                brush.rotate(phase + t * .85);
                brush.scale(.65 + .35 * Math.sin(t * 2 + phase), 1);
                brush.fillStyle = ['#df6899', '#a57ad6', '#ecac4f'][Math.floor(phase) % 3];
                brush.beginPath();
                brush.moveTo(0, 8);
                brush.bezierCurveTo(-10, 1, -4, -11, 0, -5);
                brush.bezierCurveTo(4, -11, 10, 1, 0, 8);
                brush.fill();
            }
        }

        function drawSeason(now) {
            seasonFrame = requestAnimationFrame(drawSeason);
            if (now - lastDraw < 32) return;
            const prefs = seasonPrefs[runningSeason];
            seasonTime += Math.min(now - lastDraw, 100) * prefs.speed / 100000;
            lastDraw = now;
            const w = seasonLayer.clientWidth, h = seasonLayer.clientHeight;
            const ratio = Math.min(devicePixelRatio, 1.5);
            const width = Math.round(w * ratio), height = Math.round(h * ratio);
            if (seasonLayer.width !== width || seasonLayer.height !== height) {
                seasonLayer.width = width;
                seasonLayer.height = height;
                brush.setTransform(ratio, 0, 0, ratio, 0, 0);
            }
            brush.clearRect(0, 0, w, h);
            const bats = runningSeason === 'Halloween';
            const area = Math.max(90000, w * h);
            const spacing = bats ? 14000 : runningSeason === 'Easter' ? 5000 : 2200;
            const count = Math.min(particles.length, Math.ceil(area * prefs.density / (100 * spacing)));
            for (let i = 0; i < count; i++) {
                const p = particles[i];
                const t = seasonTime * (.55 + p.depth * .75);
                const drift = Math.sin(t * 1.1 + p.phase) * 19;
                const x = bats ? (p.x * (w + 56) + t * 72) % (w + 56) - 28 : p.x * w + drift;
                const y = bats ? 15 + p.y * (h - 30) + drift * .7 : (p.y * (h + 32) + t * 30) % (h + 32) - 16;
                const size = .5 + p.depth * .7;
                brush.save();
                brush.translate(x, y);
                brush.scale(size, size);
                brush.globalAlpha = .42 + p.depth * .52;
                drawParticle(runningSeason, t, p.phase);
                brush.restore();
            }
        }

        function refreshSeason() {
            const preview = activeNavigationView === 2 && !effectsPanel.hidden;
            const kind = preview ? previewSeason : activeNavigationView === 0 ? editorSeason : null;
            const paused = reduceMotion || motionPreference.matches;
            const allowed = kind && !originalUI && !document.hidden && layoutPicker.hidden &&
                !document.body.classList.contains('starting') && !paused && seasonPrefs[kind].enabled;
            if (preview) {
                document.getElementById('seasonDescription').textContent = paused
                    ? 'Paused while reduced motion is on.'
                    : 'Appears behind your code with the ' + previewSeason + ' theme.';
            }
            cancelAnimationFrame(seasonFrame);
            editorContainer.classList.toggle('has-season', !!allowed && !preview);
            runningSeason = allowed ? kind : null;
            if (!allowed) {
                seasonLayer.remove();
                return;
            }
            (preview ? seasonPreview : editorContainer).prepend(seasonLayer);
            lastDraw = 0;
            seasonFrame = requestAnimationFrame(drawSeason);
        }

        function selectSeason(name) {
            previewSeason = name;
            const prefs = seasonPrefs[name];
            for (const button of effectsPanel.querySelectorAll('.season-picker button')) {
                button.setAttribute('aria-pressed', String(button.textContent === name));
            }
            document.getElementById('seasonLabel').textContent = seasons[name];
            seasonPreview.style.backgroundColor = presets[name].editor;
            setToggleVisual(seasonEnabled, prefs.enabled);
            for (const [slider, key] of [[seasonSpeed,'speed'], [seasonDensity,'density']]) {
                slider.value = prefs[key];
                slider.nextElementSibling.value = prefs[key] + '%';
                slider.disabled = !prefs.enabled;
            }
            refreshSeason();
        }
        function resetSeasonSettings() {
            for (const name of Object.keys(seasons)) {
                seasonPrefs[name] = {enabled:true, speed:100, density:45};
            }
        }
        if (!seasonPrefs.Christmas) resetSeasonSettings();
        effectsPanel.querySelectorAll('.season-picker button').forEach(button =>
            button.addEventListener('click', () => selectSeason(button.textContent)));
        seasonEnabled.addEventListener('click', () => {
            const prefs = seasonPrefs[previewSeason];
            prefs.enabled = !prefs.enabled;
            selectSeason(previewSeason);
            saveSeasonSettings();
        });
        for (const [slider, key] of [[seasonSpeed,'speed'], [seasonDensity,'density']]) {
            slider.addEventListener('input', () => {
                seasonPrefs[previewSeason][key] = Number(slider.value);
                slider.nextElementSibling.value = slider.value + '%';
            });
            slider.addEventListener('change', saveSeasonSettings);
        }
        document.addEventListener('visibilitychange', refreshSeason);
        motionPreference.addEventListener('change', refreshSeason);
        document.addEventListener('startupfinished', refreshSeason);

        function pickThemePage(id) {
            for (const button of themePanel.querySelectorAll('.theme-tabs [aria-controls]')) {
                const target = button.getAttribute('aria-controls');
                button.setAttribute('aria-pressed', String(target === id));
                document.getElementById(target).hidden = target !== id;
            }
            themePanel.querySelector('.theme-preview').hidden = id === 'themeLibrary';
        }
        for (const tab of themePanel.querySelectorAll('.theme-tabs [aria-controls]')) {
            tab.addEventListener('click', () => pickThemePage(tab.getAttribute('aria-controls')));
        }
        pickThemePage('themeLibrary');

        function displayImage(image, dim) {
            imageData = image;
            dimming = dim;
            imageDim.value = dim;
            document.getElementById('dimValue').value = dim + '%';
            const root = document.documentElement;
            root.classList.toggle('with-wallpaper', !!image);
            if (image) root.style.setProperty('--wallpaper', 'url("' + image + '")');
            else root.style.removeProperty('--wallpaper');
            root.style.setProperty('--image-opacity', String(1 - dim / 100));
        }
        function previewEntry(entry, fromLibrary = false) {
            selectedCopy = fromLibrary ? entry : null;
            editorSeason = Object.keys(seasons).find(name => name === entry.name ||
                Object.entries(presets[name]).every(([key, color]) => entry.colors[key] === color)) || null;
            refreshSeason();
            themeName.value = entry.name;
            displayImage(entry.image || '', entry.dim ?? 70);
            applyColors(entry.colors);
        }
        function currentEntry() {
            return { version: 1, name: themeName.value.trim() || 'My theme',
                colors: {...palette}, image: imageData, dim: dimming };
        }
        function presetButton(name, colors) {
            const button = document.createElement('button');
            const dots = document.createElement('span');
            dots.className = 'preset-dots';
            for (const key of ['shell','active','accent']) {
                const dot = document.createElement('i');
                dot.style.background = colors[key] || defaults[key];
                dots.appendChild(dot);
            }
            button.dataset.preset = name;
            button.append(dots, name);
            button.addEventListener('click', () => previewEntry({name, colors}));
            return button;
        }
        for (const [name, colors] of Object.entries(presets)) {
            document.getElementById('presetList').appendChild(presetButton(name, colors));
        }

        async function themeTask(action, message) {
            if (savingColors || loadingLibrary) return;
            savingColors = true;
            themePanel.inert = true;
            updateThemeActions();
            try {
                await action();
            } catch (error) {
                console.error('Theme action failed', error);
                notify('error', message);
            } finally {
                savingColors = false;
                themePanel.inert = false;
                updateThemeActions();
            }
        }
        function drawLibrary() {
            const list = document.getElementById('savedList');
            list.textContent = libraryNames.length ? '' : 'Name your theme below and choose Save as to keep a copy.';
            for (const name of libraryNames) {
                const row = document.createElement('div');
                row.className = 'library-row';
                const load = document.createElement('button');
                load.textContent = name;
                load.dataset.copy = name;
                load.addEventListener('click', () => themeTask(async () => {
                    previewEntry(await window.pywebview.api.GetTheme(name), true);
                }, 'Could not open this theme.'));
                const remove = document.createElement('button');
                remove.textContent = 'Delete';
                remove.setAttribute('aria-label', 'Delete ' + name);
                remove.addEventListener('click', async () => {
                    const choice = await showFileConfirmation('Delete “' + name + '”?',
                        'This removes the saved copy. Your applied theme will stay in place.',
                        [{value:'cancel',label:'Cancel'}, {value:'delete',label:'Delete'}]);
                    if (choice !== 'delete') return;
                    themeTask(async () => {
                        await window.pywebview.api.DeleteTheme(name);
                        if (selectedCopy?.name === name) selectedCopy = null;
                        libraryNames = libraryNames.filter(item => item !== name);
                        drawLibrary();
                    }, 'Could not delete the saved theme.');
                });
                row.append(load, remove);
                list.appendChild(row);
            }
        }
        themeName.addEventListener('input', updateThemeActions);
        themeUndo.addEventListener('click', () => previewEntry(appliedTheme));
        themeSave.addEventListener('click', () => themeTask(async () => {
            const entry = currentEntry();
            await window.pywebview.api.SaveTheme(entry);
            appliedTheme = entry;
            themeName.value = entry.name;
            notify('success', 'Theme applied.');
        }, 'Could not apply the theme. Your preview is still available.'));
        themeCopy.addEventListener('click', () => themeTask(async () => {
            const entry = currentEntry();
            const result = await window.pywebview.api.SaveTheme(entry, true);
            if (result === 'exists') {
                const choice = await showFileConfirmation('Replace “' + entry.name + '”?',
                    'The previous colors and background in this saved copy will be replaced.',
                    [{value:'cancel',label:'Cancel'}, {value:'overwrite',label:'Replace'}]);
                if (choice !== 'overwrite') return;
                await window.pywebview.api.SaveTheme(entry, true, true);
            }
            selectedCopy = entry;
            libraryNames = (await window.pywebview.api.GetTheme()).names;
            drawLibrary();
            notify('success', 'Saved to My themes. Choose Apply to use this theme on startup.');
        }, 'Could not save this copy. Check the theme name and try again.'));
        themeExport.addEventListener('click', () => themeTask(async () => {
            const result = await window.pywebview.api.ExportTheme(currentEntry());
            if (result === 'exists') notify('warning', 'That file already exists. Choose a new filename.');
            if (result === 'saved') notify('success', 'Theme exported.');
        }, 'Could not export the theme. Try another folder.'));

        async function checkImage(url) {
            const image = new Image();
            image.src = url;
            await image.decode();
            if (!image.naturalWidth || image.naturalWidth * image.naturalHeight > 40000000) throw Error('Image dimensions');
            return image;
        }
        async function readBackground(file) {
            if (file.size > 10 * 1024 * 1024 || !['image/png','image/jpeg','image/webp'].includes(file.type)) {
                throw Error('Image format or size');
            }
            const url = URL.createObjectURL(file);
            try {
                const image = await checkImage(url);
                const canvas = document.createElement('canvas');
                const scale = Math.min(1, 1920 / image.naturalWidth, 1080 / image.naturalHeight);
                canvas.width = Math.max(1, Math.round(image.naturalWidth * scale));
                canvas.height = Math.max(1, Math.round(image.naturalHeight * scale));
                canvas.getContext('2d').drawImage(image, 0, 0, canvas.width, canvas.height);
                const data = canvas.toDataURL('image/webp', .88);
                return data.length <= 4194304 ? data : canvas.toDataURL('image/jpeg', .82);
            } finally {
                URL.revokeObjectURL(url);
            }
        }
        async function importEntry(file) {
            if (file.size > 5 * 1024 * 1024) throw Error('File too large');
            const data = JSON.parse(await file.text());
            if (!data || typeof data !== 'object' || Array.isArray(data)) throw Error('Invalid theme');
            const entry = 'colors' in data ? data : {colors:data};
            const name = entry.name ?? file.name.replace(/\.json$/i, '').slice(0, 40);
            if (typeof name !== 'string' || !name.trim() || name.length > 40 || (entry.version ?? 1) !== 1 ||
                !entry.colors || typeof entry.colors !== 'object' || Array.isArray(entry.colors)) throw Error('Invalid theme fields');
            for (const [key, value] of Object.entries(entry.colors)) {
                if (!colorFields.has(key) || typeof value !== 'string' || !validColor(value)) throw Error('Invalid theme color');
            }
            const dim = entry.dim ?? 70;
            const image = entry.image ?? '';
            if (!Number.isInteger(dim) || dim < 0 || dim > 100 || typeof image !== 'string') throw Error('Invalid background');
            if (image) {
                if (image.length > 4194304 || !/^data:image\/(png|jpeg|webp);base64,[a-zA-Z0-9+/]+={0,2}$/.test(image)) {
                    throw Error('Expected embedded image');
                }
                const bytes = atob(image.slice(image.indexOf(',') + 1, image.indexOf(',') + 17));
                const format = image.slice(11, image.indexOf(';'));
                const signatures = {png:'\x89PNG\r\n\x1a\n', jpeg:'\xff\xd8\xff', webp:'RIFF'};
                if (!bytes.startsWith(signatures[format]) || (format === 'webp' && bytes.slice(8) !== 'WEBP')) {
                    throw Error('Image format mismatch');
                }
                await checkImage(image);
            }
            return {name:name.trim(), colors:entry.colors, image, dim};
        }
        document.getElementById('themeImport').addEventListener('click', () => themeFile.click());
        themeFile.addEventListener('change', () => {
            const file = themeFile.files[0];
            themeFile.value = '';
            if (file) themeTask(async () => {
                previewEntry(await importEntry(file));
                pickThemePage('themeLibrary');
                notify('success', 'Imported for preview. Choose Save as to keep a copy.');
            }, 'Choose a valid theme JSON file under 5 MB.');
        });
        document.getElementById('chooseImage').addEventListener('click', () => imageFile.click());
        imageFile.addEventListener('change', () => {
            const file = imageFile.files[0];
            imageFile.value = '';
            if (file) themeTask(async () => {
                displayImage(await readBackground(file), dimming);
                updateEditorTheme();
            }, 'Choose a PNG, JPEG or WebP image up to 10 MB and 40 megapixels.');
        });
        imageDim.addEventListener('input', () => {
            dimming = Number(imageDim.value);
            document.getElementById('dimValue').value = dimming + '%';
            document.documentElement.style.setProperty('--image-opacity', String(1 - dimming / 100));
            updateThemeActions();
        });
        removeImage.addEventListener('click', () => {
            displayImage('', 70);
            updateEditorTheme();
            updateThemeActions();
        });

        previewEntry(appliedTheme);
        drawLibrary();
        themePanel.inert = true;
        window.addEventListener('pywebviewready', async () => {
            try {
                const library = await window.pywebview.api.GetTheme();
                appliedTheme = library.active;
                // Only migrate the former built-in palette, leaving library copies untouched.
                if (appliedTheme.name === 'Capsule' && !appliedTheme.image &&
                    Object.keys(defaults).every(key => (appliedTheme.colors[key] ?? defaults[key]) === defaults[key])) {
                    appliedTheme.name = 'Dark';
                }
                libraryNames = library.names;
                previewEntry(appliedTheme);
                drawLibrary();
            } catch (error) {
                notify('error', 'Could not load saved themes.');
            } finally {
                loadingLibrary = false;
                themePanel.inert = false;
                updateThemeActions();
            }
        });

        require.config({ paths: { 'vs': 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.33.0/min/vs' }});

        require(['vs/editor/editor.main'], function() {
            const baseTheme = {
                base: 'vs-dark',
                inherit: true,
                rules: [
                    { "token": "keyword", "foreground": "C586C0" },
                    { "token": "constants", "foreground": "4FC1FF" },
                    { "token": "global", "foreground": "569CD6" },
                    { "token": "operator", "foreground": "B0C4DE" },
                    { "token": "variable.language.self", "foreground": "4EC9B0" },
                    { "token": "comment", "foreground": "608B4E" },
                    { "token": "string", "foreground": "CE9178" },
                    { "token": "number", "foreground": "B5CEA8" },
                    { "token": "number.float", "foreground": "B5CEA8" },
                    { "token": "number.hex", "foreground": "B5CEA8" },
                    { "token": "number.binary", "foreground": "B5CEA8" },
                    { "token": "delimiter", "foreground": "569CD6" },
                    { "token": "delimiter.bracket", "foreground": "569CD6" },
                    { "token": "delimiter.array", "foreground": "569CD6" },
                    { "token": "delimiter.parenthesis", "foreground": "569CD6" },
                    { "token": "operator.special", "foreground": "007ACC" },
                    { "token": "variable.parameter.function", "foreground": "9CDCFE" },
                    { "token": "entity.name.function", "foreground": "DCDCAA" },
                    { "token": "support.function", "foreground": "569CD6" },
                    { "token": "support.type", "foreground": "4EC9B0" },
                    { "token": "function.call", "foreground": "DCDCAA" },
                    { "token": "class.name", "foreground": "4EC9B0" },
                    { "token": "type.annotation", "foreground": "569CD6" },
                    { "token": "template.literal", "foreground": "CE9178" },
                    { "token": "modifier", "foreground": "B0C4DE" },
                    { "token": "annotation", "foreground": "FFA500" },
                    { "token": "variable.other.constant", "foreground": "B0C4DE" },
                    { "token": "variable.property", "foreground": "9CDCFE" },
                    { "token": "variable.other.enummember.lua", "foreground": "4EC9B0" },
                    { "token": "support.function.library", "foreground": "569CD6" },
                    { "token": "keyword.control.export", "foreground": "C586C0" },
                    { "token": "storage.type", "foreground": "C586C0" },
                    { "token": "entity.name.type.alias", "foreground": "4EC9B0" },
                    { "token": "punctuation.definition.typeparameters", "foreground": "569CD6" },
                    { "token": "punctuation.definition.block", "foreground": "569CD6" },
                    { "token": "punctuation.separator.table", "foreground": "569CD6" },
                    { "token": "punctuation.definition.parameters", "foreground": "569CD6" },
                    { "token": "variable.parameter.variadic", "foreground": "B0C4DE" },
                    { "token": "keyword.operator.type.annotation", "foreground": "B0C4DE" },
                    { "token": "operator.type", "foreground": "FF0000" },
                    { "token": "punctuation", "foreground": "569CD6" },
                    { "token": "error", "foreground": "FF0000" },
                    { "token": "", "foreground": "B0C4DE" }
                ],
                colors: {
                    'editor.background': '#242424',
                    'editor.lineHighlightBackground': '#292929',
                }
            };
            updateEditorTheme = () => {
                if (originalUI) {
                    monaco.editor.defineTheme('pysploit', {...baseTheme, colors: {'editor.background':'#292929'}});
                    return;
                }
                const colors = {...baseTheme.colors};
                for (const [key, name] of Object.entries(editorColors)) colors[key] = palette[name];
                if (imageData) {
                    colors['minimap.background'] = palette.editor;
                    colors['editorGutter.background'] = '#00000000';
                    colors['editor.lineHighlightBackground'] = palette.currentLine + '88';
                }
                const rules = baseTheme.rules.map(rule => {
                    const name = rule.token === "" ? "code" : syntaxColors[rule.foreground];
                    return name ? {...rule, foreground: palette[name].slice(1)} : rule;
                });
                monaco.editor.defineTheme('pysploit', {...baseTheme, base: isLight(palette.editor) ? 'vs' : 'vs-dark', colors, rules});
            };
            updateEditorTheme();
            monaco.languages.register({
                id: 'lua',
                extensions: ['.lua'],
                aliases: ['Lua', 'lua'],
            });

            monaco.languages.registerCompletionItemProvider('lua', {
                provideCompletionItems: function(model, position) {
                    const word = model.getWordUntilPosition(position);
                    const range = {
                        startLineNumber: position.lineNumber,
                        endLineNumber: position.lineNumber,
                        startColumn: word.startColumn,
                        endColumn: word.endColumn
                    };

                    const suggestions = [
                        {
                            label: 'function',
                            kind: monaco.languages.CompletionItemKind.Function,
                            insertText: 'function ${1:name}()\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'do',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'do\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'local function',
                            kind: monaco.languages.CompletionItemKind.Function,
                            insertText: 'local function ${1:name}()\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'if',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'if ${1:condition} then\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'while',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'while ${1:condition} do\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'repeat',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'repeat\n\t$0\nuntil ${1:condition}',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'for',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'for ${1:var} = ${2:start}, ${3:end}, ${4:step} do\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        },
                        {
                            label: 'for in',
                            kind: monaco.languages.CompletionItemKind.Keyword,
                            insertText: 'for ${1:key}, ${2:value} in pairs(${3:table}) do\n\t$0\nend',
                            insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                            range: range
                        }
                    ];

                    const lineTextUntilPosition = model.getValueInRange({
                        startLineNumber: position.lineNumber,
                        startColumn: 1,
                        endLineNumber: position.lineNumber,
                        endColumn: position.column
                    });

                    const match = lineTextUntilPosition.match(/(\w+)\.(\w*)$/);
                    if (match) {
                        const className = match[1];
                        const memberPrefix = match[2].toLowerCase();
                        const members = autocompleteData[className] || [];

                        members.filter(member => memberPrefix === "" || member.toLowerCase().startsWith(memberPrefix))
                            .forEach(member => {
                                suggestions.push({
                                    label: member,
                                    kind: monaco.languages.CompletionItemKind.Method,
                                    insertText: member,
                                    range: range
                                });
                            });
                    } else {
                        const classPrefix = word.word.toLowerCase();
                        Object.keys(autocompleteData).filter(name => name.toLowerCase().startsWith(classPrefix))
                            .forEach(name => {
                                suggestions.push({
                                    label: name,
                                    kind: monaco.languages.CompletionItemKind.Class,
                                    insertText: name,
                                    range: range
                                });
                            });
                    }

                    return { suggestions: suggestions };
                }
            });
            monaco.languages.setMonarchTokensProvider('lua', {
                keywords: 'and break continue do else elseif end for function if in local not or repeat return then until while next'.split(' '),
                constants: 'true false nil'.split(' '),
                brackets: [
                    { token: 'delimiter.bracket', open: '{', close: '}' },
                    { token: 'delimiter.array', open: '[', close: ']' },
                    { token: 'delimiter.parenthesis', open: '(', close: ')' },
                ],
                globals: [
                    'print', 'error', 'warn', 'require', 'game', 'assert',

                    'rawset', 'rawget', 'rawequal',

                    'getupvalue', 'debug.getupvalue',
                    'getconstant', 'debug.getconstant',
                    'setstack', 'debug.setstack',
                    'getproto', 'debug.getproto',
                    'getstack', 'debug.getstack',
                    'getfunctionname', 'debug.getfunctionname',
                    'profilebegin', 'debug.profilebegin',
                    'getprotos', 'debug.getprotos',
                    'traceback', 'debug.traceback',
                    'getconstants', 'debug.getconstants',
                    'getinfo', 'debug.getinfo',
                    'setupvalue', 'debug.setupvalue',
                    'setconstant', 'debug.setconstant',
                    'profileend', 'debug.profileend',
                    'getupvalues', 'debug.getupvalues',

                    'table',
                    'pack', 'table.pack',
                    'move', 'table.move',
                    'insert', 'table.insert',
                    'getn', 'table.getn',
                    'foreachi', 'table.foreachi',
                    'maxn', 'table.maxn',
                    'foreach', 'table.foreach',
                    'concat', 'table.concat',
                    'unpack', 'table.unpack',
                    'find', 'table.find',
                    'create', 'table.create',
                    'sort', 'table.sort',
                    'remove', 'table.remove',

                    'bit32',
                    'bit32.band',
                    'bit32.extract',
                    'bit32.bor',
                    'bit32.bnot',
                    'bit32.arshift',
                    'bit32.rshift',
                    'bit32.rrotate',
                    'bit32.replace',
                    'bit32.lshift',
                    'bit32.lrotate',
                    'bit32.btest',
                    'bit32.bxor',

                    'math',
                    'math.log',
                    'math.ldexp',
                    'math.rad',
                    'math.cosh',
                    'math.random',
                    'math.frexp',
                    'math.tanh',
                    'math.floor',
                    'math.max',
                    'math.sqrt',
                    'math.modf',
                    'math.huge',
                    'math.pow',
                    'math.atan',
                    'math.tan',
                    'math.cos',
                    'math.sign',
                    'math.clamp',
                    'math.log10',
                    'math.noise',
                    'math.acos',
                    'math.abs',
                    'math.pi',
                    'math.sinh',
                    'math.asin',
                    'math.min',
                    'math.deg',
                    'math.fmod',
                    'math.randomseed',
                    'math.atan2',
                    'math.ceil',
                    'math.sin',
                    'math.exp',

                    'string',
                    'string.sub',
                    'string.split',
                    'string.upper',
                    'string.len',
                    'string.find',
                    'string.match',
                    'string.char',
                    'string.rep',
                    'string.gmatch',
                    'string.reverse',
                    'string.byte',
                    'string.format',
                    'string.gsub',
                    'string.lower',

                ],
                operators: [
                    '+', '-', '*', '/', '%', '^', '#', '=',
                    '..', '...', '+=', '-=', '*=', '/=', '..='
                ],
                special_operators: [
                    '==', '~=', '<=', '>=', '<', '>', '->'
                ],

                symbols: /[=><!~?:&|+\-*\/\^%\#\.]+/,
                escapes: /\\(?:[abfnrtv\\"']|x[0-9A-Fa-f]{1,4}|u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8})/,
                tokenizer: {
                    root: [
                        [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*[\.:][a-zA-Z_][a-zA-Z0-9_]*)(\<.+\>)(\())/, '', '@function_decl'],
                        [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*[\.:][a-zA-Z_][a-zA-Z0-9_]*\s*)(\())/, '', '@function_decl'],
                        [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*)(\<.+\>)(\())/, '', '@function_decl'],
                        [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*\s*)(\())/, '', '@function_decl'],
                        [/(?=(function)(\s+[a-zA-Z_][a-zA-Z0-9_]*\s*)(\())/, '', '@function_decl'],
                        [/(?=(function)(\())/, '', '@function_decl'],

                        [/(?<![^.]\.|:)\b(self)\b/, 'variable.language.self'],
                        [/(?<![^.]\.|:)\b(workspace|game|script|plugin|shared|_G|_VERSION|math\.(pi|huge))\b|(?<![.])\.{3}(?!\.)/, 'constant.language'],
                        [/(?<![^.]\.|:)\b(assert|collectgarbage|error|getfenv|getmetatable|ipairs|loadstring|next|pairs|pcall|print|rawequal|rawget|rawset|require|select|setfenv|setmetatable|tonumber|tostring|type|unpack|xpcall|typeof|wait|delay|settings|elapsedTime|tick|time|warn|spawn|newproxy|UserSettings)\b(?=\s*(?:[({\"']|\[\[))/, 'support.function'],
                        [/(?<![^.]\.|:)\b(coroutine\.(create|resume|running|status|wrap|yield|isyieldable)|string\.(byte|char|dump|find|format|gmatch|gsub|len|lower|match|rep|reverse|sub|upper|split|packsize|pack|unpack)|table\.(concat|insert|maxn|remove|sort|create|find|foreach|foreachi|getn|move|pack|unpack|clear)|math\.(abs|acos|asin|atan2?|ceil|cosh?|deg|exp|floor|fmod|frexp|ldexp|log|log10|max|min|modf|pow|rad|random|randomseed|tointeger|type|ult|noise|clamp|sign|sinh?|sqrt|tanh?|round)|io\.(close|flush|input|lines|open|output|popen|read|tmpfile|type|write)|os\.(clock|date|difftime|execute|exit|getenv|remove|rename|setlocale|time|tmpname)|package\.(cpath|loaded|loadlib|path|preload|seeall)|debug\.(debug|[gs]etfenv|[gs]ethook|getinfo|[gs]etlocal|[gs]etmetatable|getregistry|[gs]etupvalue|traceback|profileend|profilebegin)|utf8\.(char|codes|codepoint|len|offset|graphemes|charpattern|nfcnormalize|nfdnormalize)|bit32\.(arshift|band|bnot|bor|btest|bxor|extract|lrotate|lshift|replace|rrotate|rshift))\b(?=\s*(?:[({\"']|\[\[))/, 'support.function.library'],
                        [/\b(Axes|BrickColor|CFrame|Color3|ColorSequence|ColorSequenceKeypoint|DateTime|DockWidgetPluginGuiInfo|Faces|Instance|NumberRange|NumberSequence|NumberSequenceKeypoint|PathWaypoint|PhysicalProperties|Random|Ray|RaycastParams|Rect|Region3|Region3int16|TweenInfo|UDim|UDim2|Vector2|Vector2int16|Vector3|Vector3int16|Drawing|PD|task)\b/, 'support.type'],
                        [/\b(local)\b/, 'keyword.local'],
                        [/\b(and|break|continue|do|else|elseif|end|for|function|if|in|local|not|or|repeat|return|then|until|while|next)\b/, 'keyword'],

                        [/\b([a-zA-Z_][a-zA-Z0-9_]*)\b(?=\s*(?:[({\"']|\[\[))/, 'entity.name.function'],
                        [/\b([A-Z_][A-Z0-9_]*)\b/, 'variable.other.constant'],

                        [/(Enum)(\.)(\w*)(\.)(\w*)/, ['variable.other.enummember.lua', '', 'variable.other.enummember.lua', '', 'variable.other.enummember.lua']],
                        [/(Enum)(\.)(\w*)/, ['variable.other.enummember.lua', '', 'variable.other.enummember.lua']],

                        [/(?=\b(export|type)\b\s*[a-zA-Z_])/, '', '@type_decl'],

                        [/[a-zA-Z_]\w*/, {
                            cases: {
                                '@keywords': { token: 'keyword.$0' },
                                '@constants': { token: 'constants.$0' },
                                '@globals': { token: 'global' },
                                '@default': 'identifier'
                            }
                        }],

                        { include: '@whitespace' },

                        [/(?=(\.+[a-zA-Z_][a-zA-Z0-9_]*))(?!(\.+[a-zA-Z_][a-zA-Z0-9_]*)\()/, '', '@index'],


                        [/\[([=]*)\[/, 'delimiter.longstring', '@longstring.$1'],
                        [/[{}()\[\]]/, '@brackets'],
                        [/@symbols/, {
                            cases: {
                                '@operators': 'operator',
                                '@special_operators': 'operator.special',
                                '@default': ''
                            }
                        }],
                        [/\d*\.\d+([eE][\-+]?\d+)?/, 'number.float'],
                        [/0[xX][0-9a-fA-F_]*[0-9a-fA-F]/, 'number.hex'],
                        [/0[bB][0-9a-fA-F_]*[0-9a-fA-F]/, 'number.binary'],
                        [/\d+?/, 'number'],

                        [/[;,.]/, 'delimiter'],

                        [/"([^"\\]|\\.)*$/, 'string.invalid'],
                        [/'([^'\\]|\\.)*$/, 'string.invalid'],
                        [/"/, 'string.delimeter', '@string."'],
                        [/'/, 'string.delimeter', '@string.\''],
                    ],


                    index: [
                        [/\.[^a-zA-Z_]/, '', '@pop'],
                        [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.property', '@pop'],
                    ],

                    type_decl: [
                        [/\s*export\s+/, 'keyword.control.export'],
                        [/\s*type\s+/, 'storage.type'],
                        [/\b[a-zA-Z_][a-zA-Z0-9_]*\b\s*/, 'entity.name.type.alias'],
                        [/\</, 'punctuation.definition.typeparameters', '@type_group'],
                        [/\s*=\s*{/, '@rematch', '@table_type_elements_popall'],
                        [/./, '', '@pop'],
                    ],
                    table_type_elements_popall: [
                        [/(\s*=\s*)({)/, ['keyword.operator', 'punctuation.definition.block']],

                        [/"([^"\\]|\\.)*$/, 'string.invalid'],
                        [/'([^'\\]|\\.)*$/, 'string.invalid'],
                        [/"/, 'string.delimeter', '@string."'],
                        [/'/, 'string.delimeter', '@string.\''],

                        [/[\[\]]/, 'punctuation.definition.block'],
                        [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.object.property'],
                        [/{/, 'punctuation.definition.block', '@table_type_elements'],

                        [/: |\?: /, 'keyword.operator.typedef.annotation', '@type_name'],
                        [/[,\;]/, 'punctuation.separator.table'],

                        [/}/, 'punctuation.definition.block', '@popall'],
                        { include: '@whitespace' },
                    ],
                    table_type_elements: [
                        [/"([^"\\]|\\.)*$/, 'string.invalid'],
                        [/'([^'\\]|\\.)*$/, 'string.invalid'],
                        [/"/, 'string.delimeter', '@string."'],
                        [/'/, 'string.delimeter', '@string.\''],

                        [/[\[\]]/, 'punctuation.definition.block'],
                        [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.object.property'],
                        [/[\<\>]/, 'punctuation.definition.typeparameters'],
                        [/{/, 'punctuation.definition.block', '@table_type_elements'],

                        [/: |\?: /, 'keyword.operator.typedef.annotation', '@type_name'],
                        [/[,\;]/, 'punctuation.separator.table'],

                        [/}/, 'punctuation.definition.block', '@pop'],
                        { include: '@whitespace' },
                    ],


                    function_decl: [
                        [/function/, 'keyword.control'],
                        [/(\s+[a-zA-Z_][a-zA-Z0-9_]*)([\.:])([a-zA-Z_][a-zA-Z0-9_]*\s*)/, ['entity.name.function', 'punctuation.separator.parameter', 'entity.name.function']],
                        [/\s+[a-zA-Z_][a-zA-Z0-9_]*\s*/, 'entity.name.function'],
                        [/\</, 'punctuation.definition.typeparameters', '@type_group'],
                        [/\(/, 'punctuation.definition.parameters', '@function_params'],
                        [/\)/, 'punctuation.definition.parameters', '@pop'],
                    ],
                    type_operators: [
                        [/(\~|\-\>)/, 'operator.type'],
                        [/[&|?]/, 'punctuation.definition.parameters'],
                        [/\.\.\./, 'variable.parameter.variadic'],
                    ],
                    type_group: [
                        [/[([]/, 'punctuation.definition.parameters', '@type_group'],
                        [/[{]/, 'punctuation.definition.block', '@table_type_elements'],
                        [/[\<]/, 'punctuation.definition.typeparameters', '@type_group'],
                        [/[a-zA-Z_][a-zA-Z0-9_]*/, 'support.type'],
                        { include: '@type_operators' },
                        [/,/, 'punctuation'],
                        [/[>]/, 'punctuation.definition.typeparameters', '@pop'],
                        [/[)\]}]/, 'punctuation.definition.parameters', '@pop'],
                    ],
                    type_name: [
                        [/\[,/, 'punctuation.definition.parameters', '@pop'],
                        [/(\(|\[[^\,])/, 'punctuation.definition.parameters', '@type_group'],
                        [/[{]/, 'punctuation.definition.block', '@table_type_elements'],
                        [/[a-zA-Z_][a-zA-Z0-9_]*/, 'support.type'],
                        [/[\<\>]/, 'punctuation.definition.typeparameters'],
                        { include: '@type_operators' },
                        [/(?=[)\]},;])/, 'punctuation.definition.parameters', '@pop'],
                    ],
                    function_params: [
                        [/[([\]]/, 'punctuation.definition.parameters'],
                        [/\.\.\./, 'variable.parameter.variadic'],
                        [/[a-zA-Z_][a-zA-Z0-9_]*/, 'variable.parameter.function'],
                        [/: |\?: /, 'keyword.operator.type.annotation', '@type_name'],
                        [/,/, 'punctuation.separator.arguments'],
                        [/(?=\))/, '', '@pop'],
                    ],

                    whitespace: [
                        [/[ \t\r\n]+/, ''],
                        [/--\[([=]*)\[/, 'comment', '@comment.$1'],
                        [/--.*$/, 'comment'],
                    ],
                    comment: [
                        [/(?=(\@\w+)((\[\w+\])?\s*)[\{])/, '', '@comment_highlight'],
                        [/(\@)(\w+\s*)/, ['operator', 'comment.highlight.descriptor']],
                        [/\t+\# \w.+/, 'comment.highlight.title'],
                        [/\]([=]*)\]/, {
                            cases: {
                                '$1==$S2': { token: 'comment', next: '@pop' },
                                '@default': 'comment'
                            }
                        }],
                        [/./, 'comment'],
                    ],
                    comment_highlight: [
                        [/(\@)(\w+\s*)/, ['operator', 'comment.highlight.descriptor']],
                        [/(\[)(\w+)(\]\s*)/, ['comment.delimiter.modifier', 'comment.highlight.modifier', 'comment.delimiter.modifier']],
                        [/\{/, 'punctuation.definition.parameters', '@type_group'],
                        [/(([^\t]| )[a-z][a-zA-Z0-9_]*)/, 'comment.highlight.name', '@pop'],
                        [/./, '@rematch', '@pop'],
                    ],
                    longstring: [
                        [/[^\]]+/, 'longstring'],
                        [/\]([=]*)\]/, {
                            cases: {
                                '$1==$S2': { token: 'delimiter.longstring', next: '@pop' },
                                '@default': 'delimiter.longstring'
                            }
                        }],
                        [/./, 'longstring']
                    ],
                    string: [
                        [/[^\\"']+/, 'string'],
                        [/@escapes/, 'string.escape'],
                        [/\\./, 'string.escape.invalid'],
                        [/["']/, {
                            cases: {
                                '$#==$S2': { token: 'string.delimeter', next: '@pop' },
                                '@default': 'string'
                            }
                        }]
                    ],
                }
            });

            monaco.languages.setLanguageConfiguration('lua', {
                comments: {
                    lineComment: '--',
                    blockComment: ['--[[', ']]']
                },
                brackets: [
                    ['{', '}'],
                    ['[', ']'],
                    ['(', ')']
                ],
                autoClosingPairs: [
                    { open: '(', close: ')' },
                    { open: '[', close: ']' },
                    { open: '{', close: '}' },
                    { open: '"', close: '"', notIn: ['string'] },
                    { open: "'", close: "'", notIn: ['string'] },
                    { open: 'function', close: 'end' },
                    { open: 'do', close: 'end' },
                    { open: 'if', close: 'end' },
                    { open: 'repeat', close: 'until' }
                ],
                surroundingPairs: [
                    { open: '{', close: '}' },
                    { open: '[', close: ']' },
                    { open: '(', close: ')' },
                    { open: '"', close: '"' },
                    { open: '\'', close: '\'' }
                ],
                folding: {
                    markers: {
                        start: new RegExp("^\\s*//\\s*(?:(?:#?region\\b)|(?:<editor-fold\\b))"),
                        end: new RegExp("^\\s*//\\s*(?:(?:#?endregion\\b)|(?:</editor-fold>))")
                    }
                }
            });
            newTabButton.addEventListener('click', () => createTab());
            resolveEditorReady();
        });


        function markTabsDirty() {
            tabsDirty = true;
            tabsRevision++;
        }

        function revealTab(tab) {
            if (!tab) return;
            const left = tab.offsetLeft;
            const right = left + tab.offsetWidth;
            const viewportLeft = tabsContainer.scrollLeft;
            const viewportWidth = tabsContainer.clientWidth;
            if (left - 4 < viewportLeft) {
                tabsContainer.scrollLeft = Math.max(0, left - 4);
            } else if (right + 4 > viewportLeft + viewportWidth) {
                tabsContainer.scrollLeft = right + 4 - viewportWidth;
            }
        }

        function isTabUnsaved(editorId) {
            const model = editors[editorId];
            const state = editorSaveStates[editorId];
            return !!model && (!state || state.version === null || model.getAlternativeVersionId() !== state.version);
        }

        function updateTabUnsaved(editorId) {
            const tab = tabElements[editorId];
            const state = editorSaveStates[editorId];
            if (!tab || !state) return;
            const dirty = isTabUnsaved(editorId);
            state.dirty = dirty;
            tab.classList.toggle('unsaved', dirty);
            const name = tab.querySelector('span').textContent;
            tab.title = name + (dirty ? ' — Unsaved changes' : '');
            tab.setAttribute('aria-label', name + (dirty ? ', unsaved changes' : ''));
        }

        function tabFileName(root, name) {
            return root === 'scripts' ? name.replace(/\.lua$/, '') : name;
        }

        function associatedTabIds(root, name) {
            const normalized = tabFileName(root, name);
            return Object.keys(editorFiles).filter(id => {
                const info = editorFiles[id];
                return info.associated && info.root === root && info.name === normalized;
            });
        }

        function createTab(fileName, fileContent, source, saved = !!fileName, restoreDuplicate = false) {
            if (typeof monaco === 'undefined') {
                return editorReady.then(() => createTab(fileName, fileContent, source, saved, restoreDuplicate));
            }
            const root = source === 'workspace' ? 'workspace' : 'scripts';
            const associated = typeof fileName === 'string' && fileName.length > 0;
            const displayName = associated ? tabFileName(root, fileName) : 'Untitled Tab';
            if (associated && !restoreDuplicate) {
                const existingId = editorKeys[root + ':' + displayName];
                if (existingId && editors.hasOwnProperty(existingId)) {
                    switchTab(existingId);
                    return existingId;
                }
            }
            const editorId = 'editor-' + (++currentEditorId);

            const tab = document.createElement('div');
            tab.setAttribute('data-editor-id', editorId);
            tab.className = 'tab';
            tab.innerHTML = `
                <svg draggable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6"/></svg>
                <span></span>
                <svg draggable="false" class="close-tab" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>
            `;
            tab.querySelector('span').textContent = displayName;
            tabsContainer.appendChild(tab);
            tabElements[editorId] = tab;

            if (!sharedEditor) {
                sharedEditor = monaco.editor.create(editorContainer, {
                    model: null,
                    theme: 'pysploit',
                    useShadowDOM: false,
                    smoothScrolling: true,
                    cursorBlinking: "smooth",
                    cursorSmoothCaretAnimation: true,
                    padding: { top: 10, bottom: 10 },
                    minimap: { enabled: true }
                });
                registerEditorActions(sharedEditor);
            }
            const model = monaco.editor.createModel(
                typeof fileContent === 'string' ? fileContent : `print("BetterIncognito-V3 On Top!")`,
                'lua'
            );
            editors[editorId] = model;
            editorFiles[editorId] = { name: displayName, root: root, associated: associated };
            if (associated) editorKeys[root + ':' + displayName] = editorId;
            editorSaveStates[editorId] = { version: associated && saved ? model.getAlternativeVersionId() : null };
            editorSubscriptions[editorId] = model.onDidChangeContent(() => {
                markTabsDirty();
                updateTabUnsaved(editorId);
            });
            updateTabUnsaved(editorId);
            markTabsDirty();

            tab.addEventListener('click', () => switchTab(editorId));
            tab.querySelector('.close-tab').addEventListener('click', (e) => {
                e.stopPropagation();
                requestCloseTab(editorId, tab);
            });

            switchTab(editorId);
            return editorId;
        }

        function switchTab(editorId) {
            const nextModel = editors[editorId];
            if (!nextModel || !sharedEditor) {
                console.log(`Editor ID ${editorId} does not exist.`);
                return;
            }
            if (activeEditorId === editorId) return;
            if (activeEditorId !== null && editors[activeEditorId]) {
                editorViews[activeEditorId] = sharedEditor.saveViewState();
            }
            if (activeTabElement !== tabElements[editorId]) {
                if (activeTabElement) activeTabElement.classList.remove('active');
                const nextTab = tabElements[editorId];
                if (nextTab) {
                    nextTab.classList.add('active');
                    activeTabElement = nextTab;
                }
            }

            sharedEditor.setModel(nextModel);
            if (editorViews[editorId]) sharedEditor.restoreViewState(editorViews[editorId]);
            activeEditorId = editorId;
            revealTab(tabElements[editorId]);
            layoutActiveEditor();
        }

        function deleteTab(editorId, tab) {
            const editorInstance = editors[editorId];
            if (!editorInstance) {
                tab.remove();
                return;
            }
            const fileInfo = editorFiles[editorId];
            if (fileInfo) {
                const key = fileInfo.root + ':' + fileInfo.name;
                const ownedKey = fileInfo.associated && editorKeys[key] === editorId;
                if (ownedKey) {
                    delete editorKeys[key];
                }
                delete editorFiles[editorId];
                if (ownedKey) {
                    const replacement = associatedTabIds(fileInfo.root, fileInfo.name)[0];
                    if (replacement) editorKeys[key] = replacement;
                }
            }

            const wasActive = activeEditorId === editorId;
            const nextTab = tab.nextElementSibling || tab.previousElementSibling;
            if (wasActive) sharedEditor.setModel(null);
            if (editorSubscriptions[editorId]) editorSubscriptions[editorId].dispose();
            editorInstance.dispose();
            delete editors[editorId];
            delete editorViews[editorId];
            delete editorSubscriptions[editorId];
            delete editorSaveStates[editorId];
            delete tabElements[editorId];
            tab.remove();
            if (activeEditorId === editorId) activeEditorId = null;
            if (activeTabElement === tab) activeTabElement = null;
            markTabsDirty();

            if (Object.keys(editors).length === 0) {
                createTab();
                sharedEditor.focus();
            } else if (wasActive) {
                switchTab(nextTab ? nextTab.getAttribute('data-editor-id') : Object.keys(editors)[0]);
            }
        }

        function toggleWindowResize(arg) {
            resizeState = arg;
        }

        async function requestCloseTab(editorId, tab = tabElements[editorId]) {
            const model = editors[editorId];
            if (!model || !tab || closingTabs.has(editorId)) return false;
            closingTabs.add(editorId);
            try {
                if (isTabUnsaved(editorId)) {
                    switchTab(editorId);
                    const name = tab.querySelector('span').textContent;
                    const choice = await confirmUnsavedTab(name);
                    if (choice === 'cancel') return false;
                    if (choice === 'save') {
                        if (!await saveTab(editorId)) return false;
                        if (editors[editorId] !== model) return false;
                        if (isTabUnsaved(editorId)) {
                            notify('info', 'There are newer unsaved changes. The tab was kept open.');
                            return false;
                        }
                    } else if (choice !== 'discard') {
                        return false;
                    }
                }
                if (editors[editorId] !== model) return false;
                deleteTab(editorId, tab);
                return true;
            } finally {
                closingTabs.delete(editorId);
            }
        }

        let closingOthers = false;

        async function closeOtherTabs(editorId) {
            if (closingOthers || !editors[editorId]) return false;
            closingOthers = true;
            try {
                for (const id of Object.keys(editors)) {
                    if (id === editorId || !editors[id]) continue;
                    if (!await requestCloseTab(id, tabElements[id])) return false;
                }
                switchTab(editorId);
                return true;
            } finally {
                closingOthers = false;
            }
        }

        function cycleTabs(direction) {
            const ids = Object.keys(editors);
            if (ids.length < 2) return;
            const current = ids.indexOf(activeEditorId);
            const next = ((current < 0 ? 0 : current) + direction + ids.length) % ids.length;
            switchTab(ids[next]);
        }

        const fileSaveQueues = new Map();
        let fileSavePipeline = Promise.resolve();
        const deletingFiles = new Set();
        const pendingFileRoots = new Set();
        let activeFileInput = null;
        let fileContextMenu = null;
        let fileContextOrigin = null;
        let activeFileConfirmation = null;

        function refreshFileSource(root, force = false) {
            pendingFileRoots.delete(root);
            if (root === 'workspace') {
                if (force) workspaceSignature = null;
                return fetchWorkspace();
            }
            if (force) scriptsSignature = '';
            return fetchScripts();
        }

        function bindSavedTab(editorId, model, root, diskName, content, version) {
            if (editors[editorId] !== model) return;
            const previous = editorFiles[editorId];
            const name = tabFileName(root, diskName);
            const oldKey = previous.root + ':' + previous.name;
            if (previous.associated && editorKeys[oldKey] === editorId) delete editorKeys[oldKey];
            editorFiles[editorId] = { name: name, root: root, associated: true };
            if (previous.associated && (previous.name !== name || previous.root !== root)) {
                const replacement = associatedTabIds(previous.root, previous.name)[0];
                if (replacement) editorKeys[oldKey] = replacement;
            }
            editorKeys[root + ':' + name] = editorId;
            const tab = tabElements[editorId];
            tab.querySelector('span').textContent = name;
            editorSaveStates[editorId].version = version;
            editorSaveStates[editorId].dirty = undefined;
            updateTabUnsaved(editorId);
            for (const otherId of associatedTabIds(root, name)) {
                if (otherId === editorId) continue;
                const other = editors[otherId];
                editorSaveStates[otherId].version = other.getValue() === content ? other.getAlternativeVersionId() : null;
                updateTabUnsaved(otherId);
            }
            markTabsDirty();
        }

        async function saveTab(editorId = activeEditorId, quiet = false) {
            const model = editors[editorId];
            if (!model) return false;
            model.pushStackElement();
            const content = model.getValue();
            const version = model.getAlternativeVersionId();
            const task = fileSavePipeline.catch(() => {}).then(async () => {
                if (editors[editorId] !== model) return null;
                const info = editorFiles[editorId];
                const diskName = info.root === 'scripts' && !/\.(lua|luau|txt)$/.test(info.name) ? info.name + '.lua' : info.name;
                if (deletingFiles.has(info.root + ':' + diskName)) return null;
                const sharedTarget = associatedTabIds(info.root, info.name).some(id => id !== editorId);
                const mode = info.associated && !sharedTarget ? 'update' : 'create';
                let result = JSON.parse(await pywebview.api.SaveTabFile(info.name, content, info.root, mode));
                if (result.status === 'conflict') {
                    const choice = await confirmSaveConflict(result.name);
                    if (choice === 'cancel') return null;
                    if (deletingFiles.has(info.root + ':' + diskName)) return null;
                    result = JSON.parse(await pywebview.api.SaveTabFile(info.name, content, info.root, choice));
                }
                if (result.status !== 'saved') throw new Error('The file was not saved');
                bindSavedTab(editorId, model, info.root, result.name, content, version);
                return { name: result.name, root: info.root };
            });
            fileSavePipeline = task;
            fileSaveQueues.set(editorId, task);
            try {
                const result = await task;
                if (!result) return false;
                if (!quiet) {
                    notify('success', `Saved ${result.name}.`);
                    refreshFileSource(result.root);
                }
                return true;
            } catch (error) {
                console.error('Error saving file:', error);
                notify('error', "Couldn't save your file. Please try again.");
                return false;
            } finally {
                if (fileSaveQueues.get(editorId) === task) fileSaveQueues.delete(editorId);
            }
        }

        async function saveAllTabs() {
            const ids = Object.keys(editors);
            if (!ids.length) return false;
            try {
                for (const id of ids) {
                    if (!await saveTab(id, true)) return false;
                }
                if (Object.keys(editors).some(isTabUnsaved)) {
                    notify('info', 'Some tabs still have unsaved changes.');
                    return false;
                }
                notify('success', 'Saved all open files.');
                return true;
            } finally {
                fetchScripts();
                fetchWorkspace();
            }
        }

        function showFileConfirmation(titleText, descriptionText, choices) {
            if (activeFileConfirmation) return Promise.resolve('cancel');
            closeFileContextMenu();
            return new Promise(resolve => {
                const origin = document.activeElement;
                const dialog = document.createElement('dialog');
                dialog.className = 'file-confirm-dialog';
                dialog.setAttribute('role', 'alertdialog');
                dialog.setAttribute('aria-labelledby', 'file-confirm-title');
                dialog.setAttribute('aria-describedby', 'file-confirm-description');
                const body = document.createElement('div');
                body.className = 'file-confirm-body';
                const title = document.createElement('h2');
                title.id = 'file-confirm-title';
                title.className = 'file-confirm-title';
                title.textContent = titleText;
                const description = document.createElement('p');
                description.id = 'file-confirm-description';
                description.className = 'file-confirm-description';
                description.textContent = descriptionText;
                body.appendChild(menuIcon(choices.some(choice => choice.value === "delete") ? "Delete" : "Save"));
                body.appendChild(title);
                body.appendChild(description);
                const actions = document.createElement('div');
                actions.className = 'file-confirm-actions';
                const buttons = choices.map(choice => {
                    const button = document.createElement('button');
                    button.type = 'button';
                    button.className = 'file-confirm-' + choice.value;
                    button.textContent = choice.label;
                    actions.appendChild(button);
                    return button;
                });
                dialog.appendChild(body);
                dialog.appendChild(actions);
                let settled = false;
                const finish = accepted => {
                    if (settled) return;
                    settled = true;
                    activeFileConfirmation = null;
                    if (dialog.open) dialog.close();
                    dialog.remove();
                    if (origin && origin.isConnected) origin.focus({ preventScroll: true });
                    resolve(accepted);
                };
                activeFileConfirmation = { cancel: () => finish('cancel') };
                buttons.forEach((button, index) => {
                    button.addEventListener('click', () => finish(choices[index].value));
                });
                dialog.addEventListener('cancel', event => {
                    event.preventDefault();
                    finish('cancel');
                });
                dialog.addEventListener('close', () => finish('cancel'));
                dialog.addEventListener('click', event => {
                    if (event.target !== dialog) return;
                    const bounds = dialog.getBoundingClientRect();
                    if (event.clientX < bounds.left || event.clientX > bounds.right ||
                        event.clientY < bounds.top || event.clientY > bounds.bottom) finish('cancel');
                });
                document.body.appendChild(dialog);
                try {
                    dialog.showModal();
                    buttons[0].focus({ preventScroll: true });
                } catch (error) {
                    console.error('Error opening confirmation:', error);
                    finish('cancel');
                    notify('error', "Couldn't open the confirmation. No action was taken.");
                }
            });
        }

        function confirmDeleteFile(name) {
            return showFileConfirmation(
                `Delete "${name}"?`,
                'This permanently removes the file and closes its open tab.',
                [{ value: 'cancel', label: 'Cancel' }, { value: 'delete', label: 'Delete' }]
            ).then(choice => choice === 'delete');
        }

        function confirmSaveConflict(name) {
            return showFileConfirmation(
                `"${name}" already exists`,
                'Overwrite the existing file, or keep both using a numbered filename?',
                [{ value: 'cancel', label: 'Cancel' }, { value: 'unique', label: 'Keep Both' }, { value: 'overwrite', label: 'Overwrite' }]
            );
        }

        function confirmUnsavedTab(name) {
            return showFileConfirmation(
                `Save changes to "${name}"?`,
                'This tab has unsaved changes. Save them before closing, or discard them.',
                [{ value: 'cancel', label: 'Cancel' }, { value: 'discard', label: 'Discard' }, { value: 'save', label: 'Save' }]
            );
        }

        async function deleteStoredFile(file, root) {
            const key = root + ':' + file.name;
            if (deletingFiles.has(key)) return false;
            deletingFiles.add(key);
            const name = root === 'scripts' ? file.name.replace(/\.lua$/, '') : file.name;
            try {
                if (!await confirmDeleteFile(file.name)) return false;
                await fileSavePipeline.catch(() => {});
                await pywebview.api.DeleteStoredFile(file.name, root);
                for (const currentId of associatedTabIds(root, name)) {
                    if (tabElements[currentId]) deleteTab(currentId, tabElements[currentId]);
                }
                refreshFileSource(root, true);
                notify('success', `Deleted ${file.name}.`);
                return true;
            } catch (error) {
                console.error('Error deleting file:', error);
                refreshFileSource(root, true);
                notify('error', "Couldn't delete that file. It may be in use or already removed.");
                return false;
            } finally {
                deletingFiles.delete(key);
            }
        }

        function renameAssociatedTabs(root, oldDiskName, newDiskName) {
            const oldName = tabFileName(root, oldDiskName);
            const newName = tabFileName(root, newDiskName);
            const oldKey = root + ':' + oldName;
            const newKey = root + ':' + newName;
            const matches = Object.keys(editorFiles).filter(id => {
                const info = editorFiles[id];
                return info.associated && info.root === root && info.name === oldName;
            });
            if (matches.includes(editorKeys[oldKey])) delete editorKeys[oldKey];
            for (const id of matches) {
                editorFiles[id].name = newName;
                const tab = tabElements[id];
                if (tab) tab.querySelector('span').textContent = newName;
                updateTabUnsaved(id);
            }
            const others = associatedTabIds(root, newName);
            const preferred = matches.includes(activeEditorId) ? activeEditorId : (others[0] || null);
            if (preferred) editorKeys[newKey] = preferred;
            else delete editorKeys[newKey];
            markTabsDirty();
        }

        async function duplicateStoredFile(file, root) {
            try {
                const createdName = await pywebview.api.DuplicateStoredFile(file.name, root);
                refreshFileSource(root, true);
                notify('success', `Created ${createdName}.`);
                return true;
            } catch (error) {
                console.error('Error duplicating file:', error);
                notify('error', "Couldn't duplicate that file. Please try again.");
                return false;
            }
        }

        async function revealStoredFile(fileName, root) {
            try {
                await pywebview.api.RevealStoredFile(fileName || '', root);
            } catch (error) {
                console.error('Error opening Explorer:', error);
                notify('error', "Couldn't open that location in Explorer.");
            }
        }

        function beginRenameFile(file, root) {
            if (activeFileInput && activeFileInput.isConnected) {
                activeFileInput.focus();
                return;
            }
            const container = document.querySelector(root === 'workspace' ? '.workspace-files' : '.scripts-files');
            if (!container) return;
            const fileDiv = Array.from(container.querySelectorAll('.file')).find(row =>
                row.title === file.name || (row.querySelector('.file-name') && row.querySelector('.file-name').textContent === file.name)
            );
            const labelSpan = fileDiv && fileDiv.querySelector('.file-name');
            if (!fileDiv || !labelSpan) {
                notify('info', 'That file is no longer in the list.');
                return;
            }
            const input = document.createElement('input');
            input.type = 'text';
            input.className = 'file-name-input';
            input.value = file.name;
            input.setAttribute('aria-label', 'Rename file; Enter to confirm, Escape to cancel');
            labelSpan.replaceWith(input);
            activeFileInput = input;

            const slash = Math.max(input.value.lastIndexOf('/'), input.value.lastIndexOf('\\'));
            const dot = input.value.lastIndexOf('.');
            let mode = 'editing';

            const restore = () => {
                if (input.parentNode) input.replaceWith(labelSpan);
                if (activeFileInput === input) activeFileInput = null;
            };
            const cancel = () => {
                if (mode !== 'editing') return;
                mode = 'closed';
                restore();
                refreshFileSource(root, true);
            };
            const commit = async () => {
                if (mode !== 'editing') return;
                const nextName = input.value.trim();
                if (!nextName || nextName === file.name) {
                    cancel();
                    return;
                }
                mode = 'committing';
                input.disabled = true;
                try {
                    const renamed = await pywebview.api.RenameStoredFile(file.name, nextName, root);
                    mode = 'closed';
                    renameAssociatedTabs(root, file.name, renamed);
                    restore();
                    labelSpan.textContent = renamed;
                    fileDiv.title = renamed;
                    refreshFileSource(root, true);
                    notify('success', `Renamed to ${renamed}.`);
                } catch (error) {
                    console.error('Error renaming file:', error);
                    if (mode !== 'committing') return;
                    mode = 'editing';
                    input.disabled = false;
                    input.focus();
                    if (input.select) input.select();
                    notify('error', "Couldn't rename that file. Check the name and make sure it doesn't already exist.");
                }
            };

            input.addEventListener('blur', () => {
                if (mode === 'editing') commit();
            });
            input.addEventListener('keydown', event => {
                if (event.isComposing || event.repeat) return;
                if (event.key === 'Escape') {
                    event.preventDefault();
                    event.stopPropagation();
                    cancel();
                    if (sharedEditor) sharedEditor.focus();
                } else if (event.key === 'Enter') {
                    event.preventDefault();
                    event.stopPropagation();
                    commit();
                }
            });
            input.focus();
            const selectStart = slash >= 0 ? slash + 1 : 0;
            const rangeEnd = dot > selectStart ? dot : input.value.length;
            if (input.setSelectionRange) input.setSelectionRange(selectStart, rangeEnd);
        }

        function onFilesChanged(root) {
            if (root !== 'scripts' && root !== 'workspace') return;
            pendingFileRoots.add(root);
            flushFileChanges();
        }

        function flushFileChanges() {
            if (document.hidden || activeNavigationView !== 0) return;
            for (const root of Array.from(pendingFileRoots)) {
                if (!document.querySelector(`.${root}-files .file-name-input`)) refreshFileSource(root);
            }
        }

        function registerEditorActions(editor) {
            editor.addAction({
                id: 'betterincognito.save',
                label: 'Save File',
                keybindings: [monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS],
                contextMenuGroupId: '9_file',
                contextMenuOrder: 1,
                run: () => saveTab()
            });
            editor.addAction({
                id: 'betterincognito.saveAll',
                label: 'Save All Files',
                keybindings: [monaco.KeyMod.CtrlCmd | monaco.KeyMod.Shift | monaco.KeyCode.KeyS],
                contextMenuGroupId: '9_file',
                contextMenuOrder: 2,
                run: () => saveAllTabs()
            });
        }

        function beginNewFile(root = 'scripts') {
            if (activeFileInput && activeFileInput.isConnected) {
                activeFileInput.focus();
                return;
            }
            const header = document.querySelector(`.folder-header[data-folder="${root}"]`);
            const container = document.querySelector(root === 'workspace' ? '.workspace-files' : '.scripts-files');
            if (!header || !container) return;
            const wrapper = header.parentElement.querySelector('.files-container-wrapper');
            if (wrapper.classList.contains('collapsed')) toggleFolder(header);
            const empty = container.querySelector('.files-empty');
            if (empty) empty.remove();
            const row = document.createElement('div');
            row.className = 'file-wrapper';
            const file = document.createElement('div');
            file.className = 'file';
            const input = document.createElement('input');
            input.className = 'file-name-input';
            input.placeholder = root === 'workspace' ? 'Filename or folder/file.lua' : 'New script.lua';
            input.setAttribute('aria-label', 'New filename; Enter to create, Escape to cancel');
            activeFileInput = input;
            file.appendChild(input);
            row.appendChild(file);
            container.prepend(row);
            let creating = false;
            const cancel = () => {
                if (creating) return;
                row.remove();
                if (activeFileInput === input) activeFileInput = null;
                refreshFileSource(root, true);
            };
            input.addEventListener('blur', cancel);
            input.addEventListener('keydown', async event => {
                if (event.isComposing) return;
                if (event.key === 'Escape') {
                    event.preventDefault();
                    event.stopPropagation();
                    cancel();
                    return;
                }
                if (event.key !== 'Enter' || creating) return;
                event.preventDefault();
                event.stopPropagation();
                let name = input.value.trim();
                if (!name) return;
                if (!/\.[^/\\]+$/.test(name)) name += '.lua';
                creating = true;
                input.disabled = true;
                try {
                    const content = root === 'workspace'
                        ? await pywebview.api.CreateWorkspaceFile(name)
                        : await pywebview.api.CreateScriptFile(name);
                    row.remove();
                    activeFileInput = null;
                    await editorReady;
                    createTab(root === 'scripts' ? name.replace(/\.lua$/, '') : name, content, root);
                    refreshFileSource(root, true);
                    sharedEditor.focus();
                } catch (error) {
                    console.error('Error creating file:', error);
                    creating = false;
                    input.disabled = false;
                    input.setAttribute('aria-invalid', 'true');
                    input.focus();
                    notify('error', "Couldn't create that file. Check the name and make sure it doesn't already exist.");
                }
            });
            input.focus();
        }

        function closeFileContextMenu(restoreFocus = false) {
            if (!fileContextMenu) return;
            fileContextMenu.remove();
            fileContextMenu = null;
            const origin = fileContextOrigin;
            fileContextOrigin = null;
            if (restoreFocus && origin && origin.isConnected) origin.focus({ preventScroll: true });
        }

        const menuPaths = {
            Save: 'M4 3h12l5 5v13H4zM8 3v6h8V3M8 21v-8h9v8',
            'Save All': 'M8 3h10l3 3v11H8zM3 7v14h14M12 17v-6h5v6',
            Rename: 'M4 16 16 4l4 4L8 20H4zM14 6l4 4M13 20h8',
            Duplicate: 'M8 8h13v13H8zM4 16H3V3h13v1',
            Delete: 'M3 6h18M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7M14 10v7',
            'Close Tab': 'M6 6l12 12M6 18 18 6',
            'Close Other Tabs': 'M3 5h18v14H3zM9 5v14M13 10l4 4m0-4-4 4',
            'New Tab': 'M3 4h18v16H3zM8 12h8M12 8v8',
            Open: 'M3 4h7l3 3h7v3M3 4v16h16l3-9H6l-3 9',
            success: 'M4 12l5 5L20 6',
            warning: 'M12 3 2 21h20zM12 10v4m0 3v.1',
            error: 'M6 6l12 12M6 18 18 6',
            info: 'M12 7v.1M10 11h2v6m-2 0h4'
        };
        function menuIcon(label) {
            const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
            const path = document.createElementNS(svg.namespaceURI, 'path');
            for (const [key, value] of Object.entries({viewBox:'0 0 24 24', fill:'none', stroke:'currentColor',
                'stroke-width':1.8, 'stroke-linejoin':'round', 'stroke-linecap':'round', 'aria-hidden':true})) {
                svg.setAttribute(key, value);
            }
            path.setAttribute('d', menuPaths[label] || (label.startsWith('New') ?
                'M5 3h10l4 4v14H5zM9 13h6m-3-3v6' : menuPaths.Open));
            svg.appendChild(path);
            return svg;
        }

        function showFileContextMenu(event, items) {
            event.preventDefault();
            event.stopPropagation();
            closeFileContextMenu();
            fileContextOrigin = document.activeElement;
            const menu = document.createElement('div');
            menu.className = 'file-context-menu';
            menu.setAttribute('role', 'menu');
            menu.setAttribute('aria-label', 'File actions');
            for (const item of items) {
                const button = document.createElement(item.separator ? 'div' : 'button');
                if (item.separator) {
                    button.className = 'context-separator';
                    button.setAttribute('role', 'separator');
                } else {
                    button.type = 'button';
                    button.className = 'context-item' + (item.danger ? ' danger' : '');
                    button.setAttribute('role', 'menuitem');
                    button.disabled = item.disabled === true;
                    const label = document.createElement('span');
                    label.textContent = item.label;
                    button.append(menuIcon(item.label), label);
                    if (item.shortcut) {
                        const shortcut = document.createElement('span');
                        shortcut.className = 'context-shortcut';
                        shortcut.textContent = item.shortcut;
                        button.appendChild(shortcut);
                    }
                    button.addEventListener('click', () => {
                        closeFileContextMenu(true);
                        return Promise.resolve().then(item.run).catch(error => {
                            console.error('File action failed:', error);
                            notify('error', "Couldn't complete that action. Please try again.");
                        });
                    });
                }
                menu.appendChild(button);
            }
            fileContextMenu = menu;
            document.body.appendChild(menu);
            const x = event.clientX || 8;
            const y = event.clientY || 38;
            const bounds = menu.getBoundingClientRect();
            menu.style.left = `${Math.max(8, Math.min(x, window.innerWidth - bounds.width - 8))}px`;
            menu.style.top = `${Math.max(8, Math.min(y, window.innerHeight - bounds.height - 8))}px`;
            const buttons = Array.from(menu.querySelectorAll('button:not(:disabled)'));
            if (buttons[0]) buttons[0].focus({ preventScroll: true });
            menu.addEventListener('contextmenu', e => e.preventDefault());
            menu.addEventListener('keydown', e => {
                const index = buttons.indexOf(document.activeElement);
                let next = null;
                if (e.key === 'ArrowDown') next = (index + 1) % buttons.length;
                if (e.key === 'ArrowUp') next = (index - 1 + buttons.length) % buttons.length;
                if (e.key === 'Home') next = 0;
                if (e.key === 'End') next = buttons.length - 1;
                if (e.key === 'Escape') closeFileContextMenu(true);
                if (next !== null && buttons[next]) buttons[next].focus();
                if (next !== null || e.key === 'Escape') {
                    e.preventDefault();
                    e.stopPropagation();
                }
                if (e.key === 'Tab') closeFileContextMenu(true);
            });
        }

        function handleFileShortcut(event) {
            if (!layoutPicker.hidden) return false;
            if (activeNavigationView !== 0 || !(event.ctrlKey || event.metaKey) || event.altKey) return false;
            const key = event.key.toLowerCase();
            const cycling = key === 'tab' || key === 'pagedown' || key === 'pageup';
            if (!cycling && key !== 's' && key !== 'n' && key !== 'w') return false;
            if ((key === 'w' || key === 'pagedown') && event.shiftKey) return false;
            if (key === 'pageup' && !event.shiftKey) return false;
            event.preventDefault();
            event.stopPropagation();
            if (activeFileConfirmation || (activeFileInput && event.target === activeFileInput)) return true;
            if (event.repeat && !cycling) return true;
            closeFileContextMenu();
            if (cycling) {
                cycleTabs((key === 'pageup' || (key === 'tab' && event.shiftKey)) ? -1 : 1);
            } else if (key === 's') {
                if (event.shiftKey) saveAllTabs();
                else saveTab();
            } else if (key === 'w') {
                requestCloseTab(activeEditorId);
            } else {
                createTab();
            }
            return true;
        }

        document.addEventListener('keydown', handleFileShortcut, true);
        document.addEventListener('pointerdown', event => {
            if (fileContextMenu && !fileContextMenu.contains(event.target)) closeFileContextMenu();
        }, true);
        window.addEventListener('blur', () => closeFileContextMenu());
        window.addEventListener('resize', () => closeFileContextMenu());
        document.addEventListener('scroll', event => {
            if (fileContextMenu && !fileContextMenu.contains(event.target)) closeFileContextMenu();
        }, true);

        tabsContainer.addEventListener('contextmenu', event => {
            const tab = event.target.closest('.tab');
            const id = tab ? tab.getAttribute('data-editor-id') : activeEditorId;
            const items = [
                { label: 'New Tab', shortcut: 'Ctrl+N', run: () => createTab() },
                { separator: true },
                { label: 'Save', shortcut: 'Ctrl+S', disabled: !editors[id], run: () => saveTab(id) },
                { label: 'Save All', shortcut: 'Ctrl+Shift+S', disabled: !Object.keys(editors).length, run: () => saveAllTabs() }
            ];
            if (tab) {
                items.push(
                    { separator: true },
                    { label: 'Close Tab', shortcut: 'Ctrl+W', run: () => requestCloseTab(id, tab) },
                    { label: 'Close Other Tabs', disabled: Object.keys(editors).length < 2, run: () => closeOtherTabs(id) }
                );
            }
            showFileContextMenu(event, items);
        });

        tabsContainer.addEventListener('mousedown', event => {
            if (event.button === 1 && event.target.closest('.tab')) event.preventDefault();
        });

        tabsContainer.addEventListener('auxclick', event => {
            if (event.button !== 1) return;
            const tab = event.target.closest('.tab');
            if (!tab) return;
            event.preventDefault();
            const id = tab.getAttribute('data-editor-id');
            requestCloseTab(id, tab);
        });

        tabsContainer.addEventListener('wheel', event => {
            if (event.ctrlKey || tabsContainer.scrollWidth <= tabsContainer.clientWidth) return;
            const delta = Math.abs(event.deltaX) > Math.abs(event.deltaY) ? event.deltaX : event.deltaY;
            if (!delta) return;
            event.preventDefault();
            tabsContainer.scrollLeft += delta;
        }, { passive: false });

        function explorerRootAt(event) {
            const section = event.target.closest('.folder-section');
            if (section) return section.querySelector('.folder-header').dataset.folder;
            let root = 'scripts';
            folderHeaders.forEach(header => {
                const bounds = header.getBoundingClientRect();
                if (bounds.height > 0 && event.clientY >= bounds.top) root = header.dataset.folder;
            });
            return root;
        }

        leftContainer.addEventListener('contextmenu', event => {
            const root = explorerRootAt(event);
            const container = event.target.closest('.files-container');
            const row = event.target.closest('.file');
            const data = container && fileContainers.get(container);
            const file = data && row && data.get(row);
            const name = file && tabFileName(root, file.name);
            const id = file && editorKeys[root + ':' + name];
            const items = [];
            if (file) {
                items.push(
                    { label: 'Open', disabled: !!file.binary, run: () => openStoredFile(file, root) },
                    { label: 'Save', shortcut: 'Ctrl+S', disabled: !editors[id], run: () => saveTab(id) },
                    { separator: true },
                    { label: 'Rename', run: () => beginRenameFile(file, root) },
                    { label: 'Duplicate', run: () => duplicateStoredFile(file, root) },
                    { label: 'Reveal in Explorer', run: () => revealStoredFile(file.name, root) },
                    { separator: true },
                    { label: 'Delete', danger: true, run: () => deleteStoredFile(file, root) },
                    { separator: true }
                );
            }
            items.push({ label: root === 'workspace' ? 'New File' : 'New Script', run: () => beginNewFile(root) });
            if (root !== 'workspace') {
                items.push({ label: 'New Tab', shortcut: 'Ctrl+N', run: () => createTab() });
            }
            items.push({ label: 'Open Folder in Explorer', run: () => revealStoredFile('', root) });
            items.push(
                { separator: true },
                { label: 'Save All', shortcut: 'Ctrl+Shift+S', disabled: !Object.keys(editors).length, run: () => saveAllTabs() }
            );
            showFileContextMenu(event, items);
        });

        const fileContainers = new WeakMap();

        function openStoredFile(file, source) {
            if (source === 'workspace' && file.binary) {
                notify('info', "This file can't be opened in the editor.");
                return;
            }
            const name = source === 'scripts' ? file.name.replace(/\.lua$/, '') : file.name;
            createTab(name, file.content, source);
        }

        function bindFileContainer(container, source) {
            let fileData = fileContainers.get(container);
            if (fileData) return fileData;
            fileData = new WeakMap();
            fileContainers.set(container, fileData);
            container.addEventListener('click', function(event) {
                const target = event.target;
                const fileDiv = target && target.closest ? target.closest('.file') : null;
                if (!fileDiv || !container.contains(fileDiv)) return;
                const fileObj = fileData.get(fileDiv);
                if (!fileObj) return;
                openStoredFile(fileObj, source);
            });
            return fileData;
        }

        function renderFiles(filesArray, container, source) {
            if (!container || container.querySelector('.file-name-input')) return false;
            const fileData = bindFileContainer(container, source);
            container.innerHTML = '';
            if (filesArray.length === 0) {
                const empty = document.createElement('div');
                empty.className = 'files-empty';
                empty.textContent = source === 'workspace' ? 'No workspace files' : 'No scripts yet';
                container.appendChild(empty);
                return true;
            }
            const fragment = document.createDocumentFragment();
            filesArray.forEach(fileObj => {
                const fileWrapper = document.createElement('div');
                fileWrapper.className = 'file-wrapper';

                const fileDiv = document.createElement('div');
                fileDiv.className = 'file';
                fileDiv.title = fileObj.name;
                fileData.set(fileDiv, fileObj);

                const icon = document.createElement('span');
                icon.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6"/></svg>';
                fileDiv.appendChild(icon);

                const textNode = document.createElement('span');
                textNode.className = 'file-name';
                textNode.textContent = fileObj.name;
                fileDiv.appendChild(textNode);

                fileWrapper.appendChild(fileDiv);
                fragment.appendChild(fileWrapper);
            });
            container.appendChild(fragment);
            return true;
        }

        let scriptsSignature = '';

        function fetchScripts() {
            if (document.querySelector('.scripts-files .file-name-input')) return Promise.resolve();
            if (scriptsFetching) {
                scriptsRefreshQueued = true;
                return Promise.resolve();
            }
            scriptsFetching = true;
            return pywebview.api.FetchStoredScripts().then(files => {
                if (files === scriptsSignature) return;
                if (renderFiles(JSON.parse(files), document.querySelector('.scripts-files'), 'scripts') !== false) {
                    scriptsSignature = files;
                }
            }).catch(error => {
                console.error('Error fetching scripts:', error);
            }).finally(() => {
                scriptsFetching = false;
                if (scriptsRefreshQueued) {
                    scriptsRefreshQueued = false;
                    fetchScripts();
                }
            });
        }

        let workspaceSignature = null;

        function fetchWorkspace() {
            if (document.querySelector('.workspace-files .file-name-input')) return Promise.resolve();
            if (workspaceFetching) {
                workspaceRefreshQueued = true;
                return Promise.resolve();
            }
            workspaceFetching = true;
            return pywebview.api.FetchWorkspaceFiles(workspaceSignature).then(response => {
                const result = JSON.parse(response);
                if (result.files === null) return;
                if (renderFiles(result.files, document.querySelector('.workspace-files'), 'workspace') !== false) {
                    workspaceSignature = result.signature;
                }
            }).catch(error => {
                console.error('Error fetching workspace files:', error);
            }).finally(() => {
                workspaceFetching = false;
                if (workspaceRefreshQueued) {
                    workspaceRefreshQueued = false;
                    fetchWorkspace();
                }
            });
        }

        function setActiveNavigation(activeDiv) {
            topIsland.forEach(div => {
                div.classList.toggle('active', div === activeDiv);
                div.setAttribute('aria-pressed', String(div === activeDiv));
            });
        }

        function setNavigationView(index) {
            const views = [mainBackground, hubBackground, settingsBackground];
            if (index < 0 || index >= views.length || index === activeNavigationView) return;
            activeNavigationView = index;
            refreshSeason();
            setActiveNavigation(topIsland[index]);
            customDropdownInstances.forEach(instance => instance.close(false));
            views.forEach((view, i) => {
                const active = i === index;
                view.classList.toggle('view-inactive', !active);
                view.inert = !active;
                view.setAttribute('aria-hidden', String(!active));
            });
            if (index === 0) {
                layoutActiveEditor();
                flushFileChanges();
            } else if (index === 1) {
                onHubViewShown();
            }
        }

        const firstIcon = topIsland[0];
        setActiveNavigation(firstIcon);

        topIsland.forEach((div, index) => {
            div.addEventListener('click', () => setNavigationView(index));
        });

        const customDropdownInstances = new Set();

        function createCustomDropdown(root, config) {
            const options = config.options || [];
            let currentValue = config.value;
            let isOpen = false;
            let highlightIndex = Math.max(0, options.findIndex(o => o.value === currentValue));

            root.classList.add('ui-dropdown');

            const trigger = document.createElement('button');
            trigger.type = 'button';
            trigger.className = 'ui-dropdown-trigger';
            trigger.setAttribute('aria-haspopup', 'listbox');
            trigger.setAttribute('aria-expanded', 'false');
            if (config.ariaLabel) trigger.setAttribute('aria-label', config.ariaLabel);

            const label = document.createElement('span');
            label.className = 'ui-dropdown-label';
            const chevron = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
            chevron.setAttribute('class', 'ui-dropdown-chevron');
            chevron.setAttribute('viewBox', '0 0 24 24');
            chevron.setAttribute('fill', 'none');
            chevron.setAttribute('stroke', 'currentColor');
            chevron.setAttribute('stroke-width', '2');
            chevron.setAttribute('stroke-linecap', 'round');
            chevron.setAttribute('stroke-linejoin', 'round');
            chevron.setAttribute('aria-hidden', 'true');
            const chevronPath = document.createElementNS('http://www.w3.org/2000/svg', 'path');
            chevronPath.setAttribute('d', 'm9 18 6-6-6-6');
            chevron.appendChild(chevronPath);

            trigger.appendChild(label);
            trigger.appendChild(chevron);

            const menu = document.createElement('div');
            menu.className = 'ui-dropdown-menu';
            menu.setAttribute('role', 'listbox');
            if (config.ariaLabel) menu.setAttribute('aria-label', config.ariaLabel);

            const optionButtons = options.map((option, index) => {
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'ui-dropdown-option';
                btn.id = `${root.id || 'dropdown'}-option-${index}`;
                btn.setAttribute('role', 'option');
                btn.textContent = option.label;
                btn.tabIndex = -1;
                btn.addEventListener('click', event => {
                    event.stopPropagation();
                    chooseOption(index);
                });
                btn.addEventListener('mouseenter', () => {
                    if (isOpen) setHighlight(index);
                });
                menu.appendChild(btn);
                return btn;
            });

            root.appendChild(trigger);
            root.appendChild(menu);

            function renderSelection() {
                const selected = options.find(o => o.value === currentValue) || options[0];
                label.textContent = selected ? selected.label : '';
                optionButtons.forEach((btn, index) => {
                    const active = options[index].value === currentValue;
                    btn.classList.toggle('selected', active);
                    btn.setAttribute('aria-selected', String(active));
                });
            }

            function setHighlight(index) {
                if (!options.length) return;
                highlightIndex = ((index % options.length) + options.length) % options.length;
                optionButtons.forEach((btn, i) => btn.classList.toggle('highlighted', i === highlightIndex));
                trigger.setAttribute('aria-activedescendant', optionButtons[highlightIndex].id);
            }

            function onDocPointerDown(event) {
                if (!root.contains(event.target)) closeMenu(false);
            }

            function openMenu(index) {
                if (isOpen) return;
                customDropdownInstances.forEach(instance => {
                    if (instance !== api) instance.close(false);
                });
                isOpen = true;
                root.classList.add('open');
                trigger.setAttribute('aria-expanded', 'true');
                const selectedIndex = typeof index === 'number' ? index : options.findIndex(o => o.value === currentValue);
                setHighlight(selectedIndex >= 0 ? selectedIndex : 0);
                document.addEventListener('pointerdown', onDocPointerDown, true);
            }

            function closeMenu(returnFocus = false) {
                if (!isOpen) return;
                isOpen = false;
                root.classList.remove('open');
                trigger.setAttribute('aria-expanded', 'false');
                trigger.removeAttribute('aria-activedescendant');
                optionButtons.forEach(btn => btn.classList.remove('highlighted'));
                document.removeEventListener('pointerdown', onDocPointerDown, true);
                if (returnFocus) trigger.focus({ preventScroll: true });
            }

            function chooseOption(index) {
                const option = options[index];
                if (!option) return;
                const changed = option.value !== currentValue;
                currentValue = option.value;
                renderSelection();
                closeMenu(true);
                if (changed && typeof config.onChange === 'function') config.onChange(currentValue);
            }

            trigger.addEventListener('click', () => {
                if (isOpen) closeMenu(false);
                else openMenu();
            });

            trigger.addEventListener('keydown', event => {
                if (!isOpen) {
                    if (event.key === 'ArrowDown' || event.key === 'ArrowUp' || event.key === 'Enter' || event.key === ' ') {
                        event.preventDefault();
                        event.stopPropagation();
                        openMenu();
                    }
                    return;
                }
                if (event.key === 'ArrowDown' || event.key === 'ArrowUp' || event.key === 'Home' || event.key === 'End' ||
                    event.key === 'Enter' || event.key === ' ' || event.key === 'Escape' || event.key === 'Tab') {
                    event.stopPropagation();
                }
                switch (event.key) {
                    case 'ArrowDown':
                        event.preventDefault();
                        setHighlight(highlightIndex + 1);
                        break;
                    case 'ArrowUp':
                        event.preventDefault();
                        setHighlight(highlightIndex - 1);
                        break;
                    case 'Home':
                        event.preventDefault();
                        setHighlight(0);
                        break;
                    case 'End':
                        event.preventDefault();
                        setHighlight(options.length - 1);
                        break;
                    case 'Enter':
                    case ' ':
                        event.preventDefault();
                        chooseOption(highlightIndex);
                        break;
                    case 'Escape':
                        event.preventDefault();
                        closeMenu(true);
                        break;
                    case 'Tab':
                        closeMenu(false);
                        break;
                }
            });

            renderSelection();
            const api = {
                open: openMenu,
                close: closeMenu,
                get value() { return currentValue; },
                set(value) {
                    if (options.some(o => o.value === value)) {
                        currentValue = value;
                        renderSelection();
                    }
                }
            };
            customDropdownInstances.add(api);
            return api;
        }

        const hubGrid = document.getElementById('hubGrid');
        const hubSearchInput = document.getElementById('hubSearch');
        const hubPagination = document.getElementById('hubPagination');
        const hubPageNumbers = document.getElementById('hubPageNumbers');
        const hubPrevPage = document.getElementById('hubPrevPage');
        const hubNextPage = document.getElementById('hubNextPage');

        const hubState = {
            provider: 'scriptblox',
            query: '',
            sort: 'recent',
            page: 1,
            totalPages: 1,
            items: [],
            hasMore: false,
            loading: false,
            loadedOnce: false,
            error: '',
            requestId: 0,
            pageCache: new Map(),
            viewCache: new Map()
        };

        const hubProviderDropdown = createCustomDropdown(document.getElementById('hubProviderDropdown'), {
            ariaLabel: 'Provider',
            value: hubState.provider,
            options: [
                { value: 'scriptblox', label: 'Script Blox' },
                { value: 'robloxscripts', label: 'Roblox Scripts' }
            ],
            onChange: nextProvider => selectHubProvider(nextProvider)
        });
        const hubSortDropdown = createCustomDropdown(document.getElementById('hubSortDropdown'), {
            ariaLabel: 'Sort scripts',
            value: hubState.sort,
            options: [
                { value: 'recent', label: 'Recent' },
                { value: 'popular', label: 'Popular' }
            ],
            onChange: nextSort => {
                if (hubSearchTimer) {
                    clearTimeout(hubSearchTimer);
                    hubSearchTimer = null;
                }
                hubState.sort = nextSort;
                hubState.query = hubSearchInput.value.trim().slice(0, 80);
                loadHubScripts(1);
            }
        });

        function hubCacheGet(map, key) {
            const entry = map.get(key);
            if (!entry) return null;
            if (Date.now() - entry.time > 45000) {
                map.delete(key);
                return null;
            }
            return entry.data;
        }

        function hubCacheSet(map, key, data) {
            if (map.size >= 40) map.delete(map.keys().next().value);
            map.set(key, { time: Date.now(), data });
        }

        function hubViewKey() {
            return `${hubState.provider}|${hubState.query.toLowerCase()}|${hubState.sort}`;
        }

        function saveHubView() {
            if (!hubState.items.length) return;
            hubCacheSet(hubState.viewCache, hubViewKey(), {
                items: hubState.items,
                page: hubState.page,
                totalPages: hubState.totalPages,
                hasMore: hubState.hasMore
            });
        }

        function hubPageTokens() {
            const page = hubState.page;
            const last = Math.max(1, hubState.totalPages);
            const set = new Set([1, last]);
            for (let i = page - 2; i <= page + 2; i++) {
                if (i >= 1 && i <= last) set.add(i);
            }
            const nums = [...set].sort((a, b) => a - b);
            const tokens = [];
            for (let i = 0; i < nums.length; i++) {
                if (i > 0 && nums[i] - nums[i - 1] > 1) tokens.push('ellipsis');
                tokens.push(nums[i]);
            }
            return tokens;
        }

        function updateHubChrome() {
            const hasNext = hubState.hasMore || hubState.page < hubState.totalPages;
            hubPagination.hidden = hubState.items.length === 0 && !hubState.loading;
            hubPrevPage.disabled = hubState.loading || hubState.page <= 1;
            hubNextPage.disabled = hubState.loading || !hasNext;
            hubPageNumbers.textContent = '';
            for (const token of hubPageTokens()) {
                if (token === 'ellipsis') {
                    const span = document.createElement('span');
                    span.className = 'hub-page-ellipsis';
                    span.textContent = '\u2026';
                    hubPageNumbers.appendChild(span);
                } else {
                    const btn = document.createElement('button');
                    btn.type = 'button';
                    btn.className = 'hub-page-btn hub-page-num' + (token === hubState.page ? ' active' : '');
                    btn.textContent = String(token);
                    if (token === hubState.page) btn.setAttribute('aria-current', 'page');
                    btn.disabled = hubState.loading;
                    btn.addEventListener('click', () => {
                        if (!hubState.loading && token !== hubState.page) loadHubScripts(token);
                    });
                    hubPageNumbers.appendChild(btn);
                }
            }
        }

        function showHubMessage(text, withRetry) {
            hubGrid.textContent = '';
            const box = document.createElement('div');
            box.className = 'hub-status-box';
            const label = document.createElement('span');
            label.textContent = text;
            box.appendChild(label);
            if (withRetry) {
                const retry = document.createElement('button');
                retry.type = 'button';
                retry.className = 'hub-action-btn';
                retry.textContent = 'Try again';
                retry.addEventListener('click', () => loadHubScripts(hubState.page || 1, true));
                box.appendChild(retry);
            }
            hubGrid.appendChild(box);
        }

        function buildHubCard(item) {
            const card = document.createElement('div');
            card.className = 'hub-card';

            const media = document.createElement('div');
            media.className = 'hub-card-media';
            const fallback = document.createElement('div');
            fallback.className = 'hub-card-fallback';
            fallback.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/></svg>';
            media.appendChild(fallback);
            if (typeof item.image === 'string' && /^https?:\/\//i.test(item.image)) {
                const img = document.createElement('img');
                img.loading = 'lazy';
                img.decoding = 'async';
                img.referrerPolicy = 'no-referrer';
                img.alt = '';
                img.addEventListener('error', () => img.remove());
                img.src = item.image;
                media.appendChild(img);
            }
            card.appendChild(media);

            const body = document.createElement('div');
            body.className = 'hub-card-body';
            const title = document.createElement('div');
            title.className = 'hub-card-title';
            title.textContent = item.title;
            body.appendChild(title);

            const tags = document.createElement('div');
            tags.className = 'hub-card-tags';
            const addTag = (text, extraClass) => {
                if (!text) return;
                const tag = document.createElement('span');
                tag.className = 'hub-tag' + (extraClass ? ' ' + extraClass : '');
                tag.textContent = text;
                tag.title = text;
                tags.appendChild(tag);
            };
            addTag(item.gameName);
            addTag(item.badge, (item.badge === 'Key' || item.badge === 'Paid') ? 'key' : '');
            addTag(item.viewsText);
            if (tags.children.length) body.appendChild(tags);

            const desc = document.createElement('div');
            desc.className = 'hub-card-desc';
            desc.textContent = item.description || item.gameName || 'Community script';
            body.appendChild(desc);

            const actions = document.createElement('div');
            actions.className = 'hub-card-actions';
            const openBtn = document.createElement('button');
            openBtn.type = 'button';
            openBtn.className = 'hub-card-btn';
            openBtn.textContent = 'Open';
            const execBtn = document.createElement('button');
            execBtn.type = 'button';
            execBtn.className = 'hub-card-btn primary';
            execBtn.textContent = 'Execute';
            openBtn.addEventListener('click', () => handleHubOpen(item, openBtn, execBtn));
            execBtn.addEventListener('click', () => handleHubExecute(item, openBtn, execBtn));
            actions.appendChild(openBtn);
            actions.appendChild(execBtn);
            body.appendChild(actions);

            card.appendChild(body);
            return card;
        }

        function renderHubList() {
            hubGrid.classList.toggle('loading', hubState.loading && hubState.items.length > 0);
            if (!hubState.items.length) {
                if (hubState.loading) showHubMessage('Loading scripts...', false);
                else if (hubState.error) showHubMessage(hubState.error, true);
                else showHubMessage('No scripts found. Try a different search or provider.', false);
                return;
            }
            if (hubState.loading) return;
            hubGrid.textContent = '';
            const fragment = document.createDocumentFragment();
            for (const item of hubState.items) fragment.appendChild(buildHubCard(item));
            hubGrid.appendChild(fragment);
        }

        async function loadHubScripts(page = 1, force = false) {
            if (typeof pywebview === 'undefined' || !pywebview.api) return;
            page = Math.max(1, Math.floor(Number(page) || 1));
            const viewKey = hubViewKey();
            const cached = !force ? hubCacheGet(hubState.pageCache, `${viewKey}|${page}`) : null;
            const reqId = ++hubState.requestId;
            if (cached) {
                hubState.loading = false;
                hubState.error = '';
                hubState.page = cached.page || page;
                hubState.items = cached.items;
                hubState.hasMore = cached.hasMore;
                hubState.totalPages = cached.totalPages || hubState.page;
                hubState.loadedOnce = true;
                updateHubChrome();
                renderHubList();
                hubGrid.scrollTop = 0;
                saveHubView();
                return;
            }
            hubState.loading = true;
            hubState.error = '';
            if (!hubState.items.length) hubState.page = page;
            updateHubChrome();
            renderHubList();
            try {
                const raw = await pywebview.api.FetchHubScripts(hubState.provider, hubState.query, page, hubState.sort);
                const result = typeof raw === 'string' ? JSON.parse(raw) : raw;
                if (reqId !== hubState.requestId) return;
                if (!result || !result.success) throw new Error((result && result.message) || "Couldn't load scripts.");
                const items = Array.isArray(result.items) ? result.items : [];
                const totalPages = Math.max(1, Number(result.totalPages) || (result.hasMore ? page + 1 : page));
                hubCacheSet(hubState.pageCache, `${viewKey}|${page}`, { items, hasMore: !!result.hasMore, totalPages, page: result.page || page });
                hubState.items = items;
                hubState.hasMore = !!result.hasMore;
                hubState.totalPages = totalPages;
                hubState.page = result.page || page;
                hubState.loadedOnce = true;
                hubGrid.scrollTop = 0;
            } catch (error) {
                if (reqId !== hubState.requestId) return;
                hubState.error = String((error && error.message) || "Couldn't load scripts. Check your connection and try again.");
                hubState.items = [];
            } finally {
                if (reqId === hubState.requestId) {
                    hubState.loading = false;
                    updateHubChrome();
                    renderHubList();
                    if (!hubState.error) saveHubView();
                }
            }
        }

        function onHubViewShown() {
            updateHubChrome();
            if (!hubState.loadedOnce && !hubState.loading) loadHubScripts(1);
        }

        function selectHubProvider(nextProvider) {
            if (!nextProvider || nextProvider === hubState.provider) return;
            if (hubSearchTimer) {
                clearTimeout(hubSearchTimer);
                hubSearchTimer = null;
            }
            saveHubView();
            hubState.provider = nextProvider;
            hubState.query = hubSearchInput.value.trim().slice(0, 80);
            hubState.page = 1;
            hubState.totalPages = 1;
            hubState.error = '';
            hubState.items = [];
            hubState.hasMore = false;
            const saved = hubCacheGet(hubState.viewCache, hubViewKey());
            if (saved) {
                hubState.requestId++;
                hubState.loading = false;
                hubState.items = saved.items;
                hubState.page = saved.page;
                hubState.totalPages = saved.totalPages || saved.page;
                hubState.hasMore = saved.hasMore;
                hubState.loadedOnce = true;
                updateHubChrome();
                renderHubList();
            } else {
                hubState.loadedOnce = false;
                loadHubScripts(1);
            }
        }

        let hubSearchTimer = null;

        function submitHubSearch(force = false) {
            const nextQuery = hubSearchInput.value.trim().slice(0, 80);
            if (!force && nextQuery === hubState.query) return;
            hubState.query = nextQuery;
            loadHubScripts(1, force);
        }

        hubPrevPage.addEventListener('click', () => {
            if (!hubState.loading && hubState.page > 1) loadHubScripts(hubState.page - 1);
        });
        hubNextPage.addEventListener('click', () => {
            if (!hubState.loading && (hubState.hasMore || hubState.page < hubState.totalPages)) loadHubScripts(hubState.page + 1);
        });
        hubSearchInput.addEventListener('input', () => {
            if (hubSearchTimer) clearTimeout(hubSearchTimer);
            hubSearchTimer = setTimeout(() => {
                hubSearchTimer = null;
                submitHubSearch(false);
            }, 350);
        });
        hubSearchInput.addEventListener('keydown', event => {
            if (event.key === 'Enter' && !event.isComposing) {
                event.preventDefault();
                if (hubSearchTimer) {
                    clearTimeout(hubSearchTimer);
                    hubSearchTimer = null;
                }
                submitHubSearch(true);
            } else if (event.key === 'Escape') {
                if (hubSearchTimer) {
                    clearTimeout(hubSearchTimer);
                    hubSearchTimer = null;
                }
                hubSearchInput.value = '';
                submitHubSearch(true);
            }
        });

        function getHubScriptContent(item) {
            if (item._content) return Promise.resolve(item._content);
            if (!item._contentPromise) {
                item._contentPromise = pywebview.api.FetchHubScriptSource(item.provider, item.slug, item.loader || '')
                    .then(raw => {
                        const result = typeof raw === 'string' ? JSON.parse(raw) : raw;
                        if (!result || !result.success || !result.content) throw new Error((result && result.message) || "Couldn't load this script.");
                        item._content = String(result.content);
                        return item._content;
                    })
                    .catch(error => {
                        item._contentPromise = null;
                        throw error;
                    });
            }
            return item._contentPromise;
        }

        function hubTabLabel(title) {
            const clean = String(title || '').replace(/[<>:"/\\|?*\x00-\x1f]/g, ' ').replace(/\s+/g, ' ').replace(/^[. ]+|[. ]+$/g, '').slice(0, 34).trim();
            return clean || 'Script';
        }

        async function handleHubOpen(item, openBtn, execBtn) {
            if (openBtn.disabled) return;
            openBtn.disabled = true;
            execBtn.disabled = true;
            openBtn.textContent = 'Opening...';
            try {
                const content = await getHubScriptContent(item);
                setNavigationView(0);
                await editorReady;
                let editorId = createTab(undefined, content, 'scripts', false);
                if (editorId && typeof editorId.then === 'function') editorId = await editorId;
                if (editorId && editorFiles[editorId] && tabElements[editorId]) {
                    const tab = tabElements[editorId];
                    const span = tab.querySelector('span');
                    if (span) {
                        const label = hubTabLabel(item.title);
                        editorFiles[editorId].name = label;
                        span.textContent = label;
                        updateTabUnsaved(editorId);
                    }
                    switchTab(editorId);
                }
            } catch (error) {
                console.error('Error opening hub script:', error);
                notify('error', (error && error.message) || "Couldn't open this script.");
            } finally {
                openBtn.disabled = false;
                execBtn.disabled = false;
                openBtn.textContent = 'Open';
            }
        }

        async function handleHubExecute(item, openBtn, execBtn) {
            if (execBtn.disabled) return;
            openBtn.disabled = true;
            execBtn.disabled = true;
            execBtn.textContent = 'Running...';
            try {
                const content = await getHubScriptContent(item);
                const raw = await pywebview.api.ExecuteScript(content);
                const result = typeof raw === 'string' ? JSON.parse(raw) : raw;
                refreshStatus();
                if (result && result.success) {
                    notify('success', 'Script executed.');
                    fetchWorkspace();
                } else if (!result || typeof result.success === 'undefined') {
                    notify('error', "Couldn't run this script. Check that you're attached and try again.");
                }
            } catch (error) {
                refreshStatus();
                console.error('Error executing hub script:', error);
                notify('error', (error && error.message) || "Couldn't run this script. Check your connection and try again.");
            } finally {
                openBtn.disabled = false;
                execBtn.disabled = false;
                execBtn.textContent = 'Execute';
            }
        }

        updateHubChrome();

        window.addEventListener('pywebviewready', function () {
            pywebview.api.FetchAppVersion().then((version) => {
                versionLabel.textContent = `v${version}`
            })

            pywebview.api.WatchFiles().catch(error => {
                console.error('Error starting file watcher:', error);
                notify('error', "Couldn't watch your files. Restart the app to try again.");
            }).finally(() => {
                fetchScripts();
                fetchWorkspace();
            });
            
            setTimeout(() => pywebview.api.FetchIDEData().then((data) => {
                const apiData = JSON.parse(data);

                Object.keys(apiData).forEach(key => {
                    const match = key.match(/@roblox\/(globaltype|global)\/([^\.]+)/);
                    if (match) {
                        const type = match[1];
                        const className = match[2];
                        if (!autocompleteData[className]) {
                            autocompleteData[className] = [];
                        }
                        if (type === 'global') {

                            const members = apiData[key].keys || {};
                            autocompleteData[className].push(...Object.keys(members));
                        }
                    }
                });
            }), 1500);

            
            setInterval(() => {
                if (document.hidden || !tabsDirty || tabsSaving) return;
                const tabsData = Object.keys(editors).map(editorId => {
                    const editor = editors[editorId];
                    const tab = tabElements[editorId];
                    const tabName = tab ? tab.querySelector('span').textContent : editorId;
                    const fileInfo = editorFiles[editorId] || { name: tabName, root: 'scripts' };
                    return { name: tabName, content: editor.getValue(), root: fileInfo.root,
                        fileName: fileInfo.associated ? fileInfo.name : null };
                });
                tabsSaving = true;
                const revision = tabsRevision;
                pywebview.api.SaveTabs(JSON.stringify(tabsData)).then(() => {
                    if (tabsRevision === revision) tabsDirty = false;
                }).catch(error => {
                    console.error('Error saving tabs:', error);
                }).finally(() => {
                    tabsSaving = false;
                });
            }, 5000);

            Promise.all([pywebview.api.LoadTabs(), editorReady]).then(([tabsJson]) => {
                const response = JSON.parse(tabsJson);
                const tabs = response.tabs;

                if (response.count > 0) {
                    tabs.forEach(tab => {
                        createTab(typeof tab.fileName === 'string' ? tab.fileName : undefined, tab.content, tab.root, tab.saved === true, true);
                    });
                    tabsDirty = false;
                    tabsRevision = 0;
                } else {
                    console.log('No saved tabs to load');
                    createTab();
                }
            }).catch(error => {
                console.log('Error loading tabs:', error);
            }).finally(finishStartup);
            
        });


        document.addEventListener('DOMContentLoaded', function() {
            const clearButton = document.getElementById('clear');
            clearButton.addEventListener('click', function() {
                if (activeEditorId !== null && editors.hasOwnProperty(activeEditorId)) {
                    const activeEditor = editors[activeEditorId];
                    console.log(activeEditor)
                    activeEditor.setValue('');
                }
            });

            if (attachButton) {
                attachButton.addEventListener('click', function() {
                    if (injectionState) {
                        notify("info", "Already attached to Roblox.");
                        return;
                    }

                    injecting = true;
                    setStatus('busy');

                    pywebview.api.InitInject().then(response => {
                        const result = JSON.parse(response);
                        injecting = false;
                        if (result.success) {
                            injectionState = true;
                            setStatus(result.waiting ? 'waiting' : 'on');
                        } else {
                            injectionState = false;
                            setStatus('');
                        }
                        notify(result.success ? "success" : "error", result.message);
                    }).catch(error => {
                        injecting = false;
                        injectionState = false;
                        setStatus('');
                        notify("error", "Couldn't attach to Roblox. Restart Roblox and try again.");
                    });
                });
            }
                    
            if (executeButton) {
                executeButton.addEventListener('click', function() {
                    const activeEditor = editors[activeEditorId];
                    pywebview.api.ExecuteScript(activeEditor.getValue()).then(() => {
                        refreshStatus();
                        fetchWorkspace();
                    }).catch(() => {
                        refreshStatus();
                        notify("error", "Couldn't run your script. Restart Roblox and try again.");
                    });
                });
            }

        });

        if (minimize) {
            minimize.addEventListener('click', function() {
                pywebview.api.MinimizeWindow()
            });
        }

        if (closeButton) {
            closeButton.addEventListener('click', function() {
                pywebview.api.CloseWindow()
            });
        }

        if (consoleButton) {
            consoleButton.addEventListener('click', function() {
                pywebview.api.ConsoleWindow().then(() => {
                    if (consoleButton.style.border === '1px solid white') {
                        consoleButton.style.border = 'none';
                    } else {
                        consoleButton.style.border = '1px solid white';
                    }
                });
            });
        }

        const folderAnimations = new WeakMap();

        function toggleFolder(header) {
            const section = header.parentElement;
            const wrapper = section.querySelector('.files-container-wrapper');
            if (!wrapper) return;
            const sections = Array.from(section.parentElement.children);
            const positions = sections.map(item => item.getBoundingClientRect().top);
            sections.forEach(item => {
                const animation = folderAnimations.get(item);
                if (animation) animation.cancel();
            });
            const reveal = folderAnimations.get(wrapper);
            if (reveal) reveal.cancel();

            const collapsed = wrapper.classList.toggle('collapsed');
            wrapper.inert = collapsed;
            header.setAttribute('aria-expanded', String(!collapsed));
            const arrow = header.querySelector('.folder-arrow');
            if (arrow) arrow.classList.toggle('rotated', !collapsed);
            if (reduceMotion || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

            const offsets = sections.map((item, index) => positions[index] - item.getBoundingClientRect().top);
            sections.forEach((item, index) => {
                if (Math.abs(offsets[index]) < 0.5) return;
                folderAnimations.set(item, item.animate([
                    { transform: `translateY(${offsets[index]}px)` },
                    { transform: 'translateY(0)' }
                ], { duration: 180, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' }));
            });
            if (!collapsed) {
                folderAnimations.set(wrapper, wrapper.animate([
                    { opacity: 0, transform: 'translateY(-4px)', clipPath: 'inset(0 0 100% 0)' },
                    { opacity: 1, transform: 'translateY(0)', clipPath: 'inset(0)' }
                ], { duration: 180, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' }));
            }
        }

        folderHeaders.forEach(header => {
            header.setAttribute('aria-expanded', 'true');
            header.addEventListener('click', () => toggleFolder(header));
        });

        let activeNotification = null;
        let notificationDismissTimer = null;
        let notificationRemoveTimer = null;
        const notificationKinds = {
            error: true,
            success: true,
            warning: true,
            info: true
        };

        function notify(type, message) {
            const requested = String(type || 'info').toLowerCase();
            const kind = requested === 'warn' ? 'warning' : (notificationKinds[requested] ? requested : 'info');
            const text = String(message ?? '').trim();
            if (!text) return;
            if (text.includes('detached!')) {
                injectionState = false;
            }

            if (notificationDismissTimer) {
                clearTimeout(notificationDismissTimer);
                notificationDismissTimer = null;
            }
            if (notificationRemoveTimer) {
                clearTimeout(notificationRemoveTimer);
                notificationRemoveTimer = null;
            }
            let notification = activeNotification;
            const entering = !notification || !notification.isConnected || notification.classList.contains('hide');
            if (!notification || !notification.isConnected) {
                notification = document.createElement('div');
                notification.className = 'notification';
                notification.setAttribute('role', 'status');
                notification.setAttribute('aria-live', 'polite');
                notification.setAttribute('aria-atomic', 'true');
                const messageElement = document.createElement('div');
                messageElement.className = 'notification-message';
                const symbol = document.createElement('span');
                symbol.className = 'notice-symbol';
                symbol.setAttribute('aria-hidden', 'true');
                notification.append(symbol, messageElement);
                document.body.appendChild(notification);
                activeNotification = notification;
            }
            const messageElement = notification.querySelector('.notification-message');
            if (messageElement.textContent !== text) messageElement.textContent = text;
            Object.keys(notificationKinds).forEach(value => notification.classList.remove(value));
            notification.classList.add(kind);
            notification.querySelector('.notice-symbol').replaceChildren(menuIcon(kind));
            notification.setAttribute('aria-label', kind);
            if (entering) {
                notification.classList.remove('hide');
                notification.classList.add('show');
            }
            const hold = Math.min(7000, Math.max({ success: 2200, info: 3400, warning: 4200, error: 4800 }[kind], text.length * 40));
            notificationDismissTimer = setTimeout(() => {
                notificationDismissTimer = null;
                if (activeNotification !== notification) return;
                notification.classList.remove('show');
                notification.classList.add('hide');
                notificationRemoveTimer = setTimeout(() => {
                    notificationRemoveTimer = null;
                    if (activeNotification !== notification) return;
                    notification.remove();
                    activeNotification = null;
                }, 140);
            }, hold);
        }

        function setAnimDuration(speed) {
            reduceMotion = speed !== 'restore';
            settingsBackground.classList.toggle('reduce-motion', reduceMotion);
            refreshSeason();
            const skipUrls = [
                'https://fonts.googleapis.com/css',
                'https://cdnjs.cloudflare.com'
            ];

            for (let i = 0; i < document.styleSheets.length; i++) {
                const sheet = document.styleSheets[i];

                if (skipUrls.some(url => sheet.href && sheet.href.startsWith(url))) {
                    console.log("Skipping:", sheet.href);
                    continue;
                }

                try {
                    const rules = sheet.cssRules || sheet.rules;
                    for (let j = 0; j < rules.length; j++) {
                        const rule = rules[j];
                        if (rule.type === CSSRule.STYLE_RULE) {
                            const ruleSelector = rule.selectorText;

                            if (rule.style.animationName !== '') {
                                if (!orgDuration[ruleSelector]) {
                                    orgDuration[ruleSelector] = {
                                        animation: rule.style.animationDuration,
                                        transition: rule.style.transitionDuration
                                    };
                                }
                                rule.style.animationDuration = speed === "restore" ? orgDuration[ruleSelector].animation : speed;
                            }

                            if (rule.style.transitionDuration !== '') {
                                if (!orgDuration[ruleSelector]) {
                                    orgDuration[ruleSelector] = {
                                        animation: rule.style.animationDuration,
                                        transition: rule.style.transitionDuration
                                    };
                                }
                                rule.style.transitionDuration = speed === "restore" ? orgDuration[ruleSelector].transition : speed;
                            }
                        }
                    }
                } catch (e) {
                    console.error(sheet.href);
                    continue;
                }
            }
        }

        function applyEditorSetting(key, enabled) {
            if (!sharedEditor) return;
            switch (key) {
                case 'luaSuggestions':
                    sharedEditor.updateOptions({ quickSuggestions: enabled, suggestOnTriggerCharacters: enabled });
                    break;
                case 'minimap':
                    sharedEditor.updateOptions({ minimap: { enabled } });
                    break;
                case 'smoothCursor':
                    sharedEditor.updateOptions({ cursorSmoothCaretAnimation: enabled });
                    break;
                case 'smoothScroll':
                    sharedEditor.updateOptions({ smoothScrolling: enabled });
                    break;
            }
        }

        settingsType2Buttons.forEach(button => {
            button.type = 'button';
            const settingKey = button.getAttribute('data-setting');
            setToggleVisual(button, settingKey ? editorSettingDefaults[settingKey] : false);
            button.addEventListener('click', function() {
                const nextState = button.getAttribute('data-enabled') !== 'true';
                setToggleVisual(button, nextState);
                if (settingKey) {
                    applyEditorSetting(settingKey, nextState);
                    return;
                }
                switch (button.getAttribute('data-action')) {
                    case 'topMost':
                        pywebview.api.topMost(nextState ? 'enable' : 'disable');
                        break;
                    case 'lockSize':
                        toggleWindowResize(nextState);
                        break;
                    case 'reduceAnimations':
                        setAnimDuration(nextState ? '0.001s' : 'restore');
                        break;
                }
            });
        });

        if (fontSizeSlider) {
            fontSizeSlider.addEventListener('input', () => {
                const size = Math.min(28, Math.max(10, Number(fontSizeSlider.value) || editorSettingDefaults.fontSize));
                const valueLabel = fontSizeSlider.parentElement.querySelector('.slider-value');
                if (valueLabel) valueLabel.textContent = `${size}px`;
                if (sharedEditor) sharedEditor.updateOptions({ fontSize: size });
            });
        }

        if (resetEditorSettingsButton) {
            resetEditorSettingsButton.addEventListener('click', () => {
                settingsType2Buttons.forEach(button => {
                    const settingKey = button.getAttribute('data-setting');
                    setToggleVisual(button, settingKey ? editorSettingDefaults[settingKey] : false);
                    if (settingKey) applyEditorSetting(settingKey, editorSettingDefaults[settingKey]);
                });
                if (!originalUI) {
                    resetSeasonSettings();
                    selectSeason(previewSeason);
                    saveSeasonSettings();
                }
                pywebview.api.topMost('disable');
                toggleWindowResize(false);
                setAnimDuration('restore');
                if (fontSizeSlider) {
                    fontSizeSlider.value = String(editorSettingDefaults.fontSize);
                    const valueLabel = fontSizeSlider.parentElement.querySelector('.slider-value');
                    if (valueLabel) valueLabel.textContent = `${editorSettingDefaults.fontSize}px`;
                    if (sharedEditor) sharedEditor.updateOptions({ fontSize: editorSettingDefaults.fontSize });
                }
                notify('info', 'Window and editor preferences reset.');
            });
        }

        function layoutActiveEditor() {
            if (!sharedEditor || document.hidden || activeNavigationView !== 0) return;
            const width = editorContainer.clientWidth;
            const height = editorContainer.clientHeight;
            if (!width || !height || (width === editorWidth && height === editorHeight)) return;
            editorWidth = width;
            editorHeight = height;
            sharedEditor.layout({ width, height });
        }

        const editorResizeObserver = new ResizeObserver(() => {
            if (windowResizeFrame) return;
            windowResizeFrame = requestAnimationFrame(() => {
                windowResizeFrame = null;
                layoutActiveEditor();
            });
        });
        editorResizeObserver.observe(editorContainer);
        window.addEventListener('beforeunload', () => {
            if (activeFileConfirmation) activeFileConfirmation.cancel();
            if (notificationDismissTimer) clearTimeout(notificationDismissTimer);
            if (notificationRemoveTimer) clearTimeout(notificationRemoveTimer);
            editorResizeObserver.disconnect();
            if (windowResizeFrame) cancelAnimationFrame(windowResizeFrame);
            if (sharedEditor) {
                sharedEditor.setModel(null);
                sharedEditor.dispose();
            }
            Object.keys(editors).forEach(id => {
                if (editorSubscriptions[id]) editorSubscriptions[id].dispose();
                editors[id].dispose();
            });
        });
        document.addEventListener('visibilitychange', () => {
            if (!document.hidden) {
                layoutActiveEditor();
                flushFileChanges();
            }
        });

        window.addEventListener('resize', function() {
            if (windowResizeFrame) return;
            windowResizeFrame = requestAnimationFrame(() => {
                windowResizeFrame = null;
                layoutActiveEditor();
            });
        });

        let dragRequestPending = false;

        function beginWindowDrag(event) {
            if (event.button !== 0 || activeFileConfirmation || dragRequestPending) return;
            if (event.target.closest('#minimize, #close, .top-navigation, button, input, textarea, select, a, [role="button"]')) return;
            if (!window.pywebview || !window.pywebview.api) return;
            event.preventDefault();
            event.stopPropagation();
            dragRequestPending = true;
            Promise.resolve().then(() => window.pywebview.api.startDrag()).catch(error => {
                console.error('Error starting window drag:', error);
            }).finally(() => {
                dragRequestPending = false;
            });
        }

        dragRegion.addEventListener('mousedown', beginWindowDrag);
        dragRegion.addEventListener('dragstart', event => event.preventDefault());

        handles.forEach(handle => {
            document.getElementById(`${handle}-handle`).addEventListener('mousedown', function(event) {
                if (event.which === 1 && !resizeState) {
                    event.preventDefault();
                    event.stopPropagation();
                    window.pywebview.api.startResize(handle);
                }
            });
        });

        const filesToggle = document.getElementById('filesToggle');
        const switchLayout = document.getElementById('switchLayout');
        const layoutWidths = new Map();
        let explorerAnimation = null;
        let explorerSavedWidth = '';
        function settleExplorer(open) {
            explorerAnimation?.cancel();
            explorerAnimation = null;
            leftContainer.style.width = explorerSavedWidth;
            leftContainer.hidden = !open;
            leftContainer.inert = !open;
            leftContainer.removeAttribute('aria-hidden');
            filesToggle.setAttribute('aria-expanded', String(open));
            filesToggle.title = open ? 'Hide files' : 'Show files';
            layoutActiveEditor();
        }
        function toggleExplorer() {
            if (originalUI) return;
            const open = filesToggle.getAttribute('aria-expanded') !== 'true';
            const start = leftContainer.hidden ? 0 : leftContainer.getBoundingClientRect().width;
            if (!explorerAnimation) explorerSavedWidth = leftContainer.style.width;
            explorerAnimation?.cancel();
            explorerAnimation = null;
            leftContainer.style.width = explorerSavedWidth;
            leftContainer.hidden = false;
            const expandedWidth = leftContainer.getBoundingClientRect().width;
            leftContainer.inert = !open;
            leftContainer.setAttribute('aria-hidden', String(!open));
            filesToggle.setAttribute('aria-expanded', String(open));
            filesToggle.title = open ? 'Hide files' : 'Show files';
            if (!open && leftContainer.contains(document.activeElement)) filesToggle.focus();
            if (reduceMotion || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
                settleExplorer(open);
                return;
            }
            const animation = leftContainer.animate([
                { width: start + 'px', opacity: start === 0 ? 0 : 1 },
                { width: (open ? expandedWidth : 0) + 'px', opacity: open ? 1 : 0 }
            ], { duration: 220, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'both' });
            explorerAnimation = animation;
            animation.finished.then(() => {
                if (explorerAnimation === animation) settleExplorer(open);
            }).catch(() => {});
        }
        function displayLayout(original) {
            if (explorerAnimation) settleExplorer(filesToggle.getAttribute('aria-expanded') === 'true');
            layoutWidths.set(originalUI, leftContainer.style.width);
            originalUI = original;
            selectStyles(original);
            leftContainer.style.width = layoutWidths.get(original) || '';
            leftContainer.hidden = !original && filesToggle.getAttribute('aria-expanded') !== 'true';
            leftContainer.inert = leftContainer.hidden;
            filesToggle.title = leftContainer.hidden ? 'Show files' : 'Hide files';
            const toolbar = document.querySelector(original ? '.action-buttons' : '.tabs-wrapper');
            if (original) toolbar.prepend(executeButton);
            else toolbar.append(executeButton);
            document.querySelector('.left-drag-bar h2').textContent = original ? 'BETTER INCOGNITO' : 'BetterIncognito';
            document.getElementById('windowPanel').hidden = false;
            document.getElementById('editorPanel').hidden = !original;
            themePanel.hidden = true;
            effectsPanel.hidden = true;
            refreshSeason();
            resetEditorSettingsButton.hidden = false;
            document.querySelectorAll('.settings-rail nav button').forEach((button, i) =>
                button.setAttribute('aria-pressed', String(i === 0)));
            switchLayout.textContent = original ? 'Use New UI' : 'Use Old UI';
            switchLayout.title = switchLayout.textContent;
            document.querySelector('.settings-page').scrollTop = 0;
            setStatus(statusDiv.classList.contains('on') ? 'on' : statusDiv.classList.contains('waiting') ? 'waiting' : statusDiv.classList.contains('busy') ? 'busy' : '');
            updateEditorTheme();
            layoutActiveEditor();
        }
        displayLayout(originalUI);
        layoutPicker.addEventListener('click', async event => {
            const choice = event.target.closest('button[data-layout]');
            if (!choice || layoutPicker.inert) return;
            const original = choice.dataset.layout === 'old';
            layoutPicker.inert = true;
            try {
                await window.pywebview.api.SetOriginalUI(original);
                displayLayout(original);
                layoutPicker.hidden = true;
                refreshSeason();
                document.body.classList.remove('choosing');
                mainBackground.inert = false;
                sharedEditor?.focus();
            } catch (error) {
                document.getElementById('layoutError').textContent = 'Could not save your choice. Please try again.';
            } finally {
                layoutPicker.inert = false;
            }
        });
        switchLayout.addEventListener('click', async () => {
            const next = !originalUI;
            switchLayout.disabled = true;
            try {
                await window.pywebview.api.SetOriginalUI(next);
                displayLayout(next);
                notify('success', next ? 'Old UI selected.' : 'New UI selected.');
            } catch (error) {
                notify('error', 'Could not switch the interface. Please try again.');
            } finally {
                switchLayout.disabled = false;
            }
        });
        filesToggle.addEventListener('click', toggleExplorer);

        function applySidebarResize() {
            sidebarResizeFrame = null;
            const width = Math.max(170, Math.min(sidebarResizeX - sidebarLeft, mainBackground.clientWidth * .4));
            leftContainer.style.width = width + 'px';
        }

        function initResize(e) {
            if (explorerAnimation) settleExplorer(true);
            sidebarLeft = leftContainer.getBoundingClientRect().left;
            sidebarResizeX = e.clientX;
            window.addEventListener('mousemove', startResizing, false);
            window.addEventListener('mouseup', stopResizing, false);
        }

        function startResizing(e) {
            sidebarResizeX = e.clientX;
            if (!sidebarResizeFrame) sidebarResizeFrame = requestAnimationFrame(applySidebarResize);
        }

        function stopResizing(e) {
            window.removeEventListener('mousemove', startResizing, false);
            window.removeEventListener('mouseup', stopResizing, false);
            if (sidebarResizeFrame) {
                cancelAnimationFrame(sidebarResizeFrame);
                sidebarResizeFrame = null;
                sidebarResizeX = e.clientX;
                applySidebarResize();
            }
        }

        resizeHandle.addEventListener('mousedown', initResize, false);
    </script>
</body>
</html>


"""


# pywebview loads an HTML string, so local previews need inline URLs.
def _embed_previews(html):
    from base64 import b64encode
    from pathlib import Path

    for layout in ("old", "new"):
        image = Path(__file__).with_name("previews") / f"{layout}-ui.png"
        data = b64encode(image.read_bytes()).decode("ascii")
        html = html.replace(f"__{layout.upper()}_PREVIEW__", "data:image/png;base64," + data)
    return html


content = _embed_previews(content)
