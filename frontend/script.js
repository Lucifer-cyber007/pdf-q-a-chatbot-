// DOM Elements
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const fileStatus = document.getElementById('fileStatus');
const removeFileBtn = document.getElementById('removeFile');
const messagesContainer = document.getElementById('messagesContainer');
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');
const sessionIdDisplay = document.getElementById('sessionId');
const newSessionBtn = document.getElementById('newSessionBtn');

// State
let currentCollection = null;
let conversationId = localStorage.getItem('conversationId') || generateUUID();
let isProcessing = false;

// Initialize
function init() {
    localStorage.setItem('conversationId', conversationId);
    sessionIdDisplay.textContent = conversationId.slice(0, 8) + '...';
    userInput.focus();
}

init();

// --- Session Management ---

function generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
        var r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}

newSessionBtn.addEventListener('click', () => {
    if (confirm('Start a new conversation? This will clear the chat history.')) {
        conversationId = generateUUID();
        localStorage.setItem('conversationId', conversationId);
        sessionIdDisplay.textContent = conversationId.slice(0, 8) + '...';
        messagesContainer.innerHTML = '';
        addMessage('ai', "New session started! Upload a PDF or ask me anything if a document is already loaded.");
    }
});

// --- File Upload Handling ---

dropZone.addEventListener('click', () => fileInput.click());

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    const files = e.dataTransfer.files;
    if (files.length) handleFile(files[0]);
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length) handleFile(e.target.files[0]);
});

async function handleFile(file) {
    if (file.type !== 'application/pdf') {
        alert('Please upload a PDF file.');
        return;
    }

    // UI Update
    dropZone.style.display = 'none';
    fileStatus.style.display = 'flex';
    fileStatus.querySelector('.filename').textContent = file.name;
    fileStatus.querySelector('.status').textContent = 'Uploading...';

    // Upload to Backend
    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error('Upload failed');

        const data = await response.json();
        currentCollection = data.collection_name;

        fileStatus.querySelector('.status').textContent = 'Processed';
        addMessage('ai', `I've processed **${file.name}**. You can now ask questions about it!`);

    } catch (error) {
        console.error(error);
        fileStatus.querySelector('.status').textContent = 'Error';
        fileStatus.querySelector('.status').style.color = '#ef4444';
        alert('Failed to upload PDF. Please try again.');
        resetFileUpload();
    }
}

removeFileBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    resetFileUpload();
});

function resetFileUpload() {
    fileInput.value = '';
    currentCollection = null;
    dropZone.style.display = 'block';
    fileStatus.style.display = 'none';
}

// --- Chat Handling ---

userInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

userInput.addEventListener('input', function () {
    this.style.height = 'auto';
    this.style.height = (this.scrollHeight) + 'px';
    if (this.value === '') this.style.height = 'auto';
});

sendBtn.addEventListener('click', sendMessage);

async function sendMessage() {
    const text = userInput.value.trim();
    if (!text || isProcessing) return;

    if (!currentCollection) {
        alert('Please upload a document first!');
        return;
    }

    // Add User Message
    addMessage('user', text);
    userInput.value = '';
    userInput.style.height = 'auto';
    isProcessing = true;

    // Add Loading State
    const loadingId = addLoadingMessage();

    try {
        const response = await fetch('/api/ask', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                collection_name: currentCollection,
                question: text,
                conversation_id: conversationId
            })
        });

        const data = await response.json();

        // Remove loading and add AI response
        removeMessage(loadingId);

        if (response.ok) {
            let content = data.answer;
            if (data.citations && data.citations.length > 0) {
                const sources = data.citations.join(', ');
                content += `\n\n<div class="citations"><i class="fa-solid fa-book-open"></i> Sources: ${sources}</div>`;
            }
            addMessage('ai', content);
        } else {
            addMessage('ai', `Error: ${data.detail || 'Something went wrong.'}`);
        }

    } catch (error) {
        removeMessage(loadingId);
        addMessage('ai', "Sorry, I couldn't connect to the server.");
        console.error(error);
    } finally {
        isProcessing = false;
    }
}

// --- UI Helpers ---

function addMessage(role, text) {
    const div = document.createElement('div');
    div.className = `message ${role}`;

    // Icon
    const icon = role === 'ai' ? 'fa-robot' : 'fa-user';

    div.innerHTML = `
        <div class="avatar"><i class="fa-solid ${icon}"></i></div>
        <div class="bubble">${marked.parse(text)}</div>
    `;

    messagesContainer.appendChild(div);
    scrollToBottom();
    return div.id = 'msg-' + Date.now();
}

function addLoadingMessage() {
    const div = document.createElement('div');
    div.className = 'message ai';
    div.id = 'loading-' + Date.now();
    div.innerHTML = `
        <div class="avatar"><i class="fa-solid fa-robot"></i></div>
        <div class="bubble">
            <div class="loading-dots">
                <span></span><span></span><span></span>
            </div>
        </div>
    `;
    messagesContainer.appendChild(div);
    scrollToBottom();
    return div.id;
}

function removeMessage(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}
