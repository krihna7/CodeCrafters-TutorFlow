// State
let gradeLevel = 8;
let sessionTokensSaved = 0;
let sessionCostSaved = 0;

// DOM refs
const form = document.getElementById('chatForm');
const input = document.getElementById('queryInput');
const messagesContainer = document.getElementById('messagesContainer');
const sendBtn = document.getElementById('sendBtn');
const gradeSlider = document.getElementById('gradeSlider');
const gradeValue = document.getElementById('gradeValue');
const headerSubtext = document.getElementById('headerSubtext');
const modeLabel = document.getElementById('modeLabel');
const totalTokensSaved = document.getElementById('totalTokensSaved');
const totalCostSaved = document.getElementById('totalCostSaved');
const savingsBar = document.getElementById('savingsBar');
const savingsDesc = document.getElementById('savingsDesc');

// Grade slider
gradeSlider.addEventListener('input', () => {
    gradeLevel = parseInt(gradeSlider.value);
    gradeValue.textContent = gradeLevel;
    headerSubtext.textContent = `Powered by Context Pruning · Class ${gradeLevel} Mode`;
    const pct = ((gradeLevel - 6) / 6) * 100;
    gradeSlider.style.background = `linear-gradient(to right, var(--accent) 0%, var(--accent) ${pct}%, #334155 ${pct}%)`;
});

function setQuery(text) {
    input.value = text;
    form.dispatchEvent(new Event('submit'));
}

function appendUserMessage(text) {
    messagesContainer.insertAdjacentHTML('beforeend', `
        <div class="message user-message">
            <div class="avatar"><i class="ph ph-user"></i></div>
            <div class="message-content">${text}</div>
        </div>`);
    scrollToBottom();
}

function appendTypingIndicator() {
    const id = 'typing-' + Date.now();
    messagesContainer.insertAdjacentHTML('beforeend', `
        <div class="message ai-message" id="${id}">
            <div class="avatar"><i class="ph-fill ph-robot"></i></div>
            <div class="message-content">
                <div class="typing-indicator"><div class="dot"></div><div class="dot"></div><div class="dot"></div></div>
            </div>
        </div>`);
    scrollToBottom();
    return id;
}

function removeTypingIndicator(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function updateSessionSavings(tokensSaved, costSaved) {
    sessionTokensSaved += Math.max(0, tokensSaved);
    sessionCostSaved += Math.max(0, costSaved);
    totalTokensSaved.textContent = sessionTokensSaved.toLocaleString();
    totalCostSaved.textContent = `$${sessionCostSaved.toFixed(6)}`;
    const barPct = Math.min(100, (sessionTokensSaved / 500) * 100);
    savingsBar.style.width = barPct + '%';
    savingsDesc.textContent = `${sessionTokensSaved} tokens pruned this session.`;
}

function appendAiResponse(data) {
    const modeBadgeClass = data.mode === 'gemini' ? 'gemini' : 'offline';
    const modeBadgeLabel = data.mode === 'gemini' ? '✦ Gemini Flash' : '⚡ Offline Mode';
    const answerHtml = data.answer.replace(/\n/g, '<br>');

    messagesContainer.insertAdjacentHTML('beforeend', `
        <div class="message ai-message">
            <div class="avatar"><i class="ph-fill ph-robot"></i></div>
            <div class="message-content">
                <div class="meta-row">
                    <span class="pruned-badge"><i class="ph-fill ph-target"></i>${data.pruned_chapter}</span>
                    <span class="mode-badge ${modeBadgeClass}">${modeBadgeLabel}</span>
                </div>
                <div class="answer-body">${answerHtml}</div>
                <div class="cost-row">
                    <div class="cost-stat">
                        <span class="cost-label">Search Reduced</span>
                        <span class="cost-value savings">${data.search_reduction_percentage}%</span>
                    </div>
                    <div class="cost-stat">
                        <span class="cost-label">Tokens Pruned</span>
                        <span class="cost-value savings">${(data.baseline_tokens - data.pruned_tokens).toLocaleString()}</span>
                    </div>
                    <div class="cost-stat">
                        <span class="cost-label">Cost Saved</span>
                        <span class="cost-value savings">$${data.cost_saved_usd.toFixed(6)}</span>
                    </div>
                </div>
            </div>
        </div>`);

    scrollToBottom();
    updateSessionSavings(data.baseline_tokens - data.pruned_tokens, data.cost_saved_usd);
    modeLabel.textContent = data.mode === 'gemini' ? 'Gemini Flash' : 'Offline Mode';
}

function appendErrorResponse() {
    messagesContainer.insertAdjacentHTML('beforeend', `
        <div class="message ai-message">
            <div class="avatar"><i class="ph-fill ph-warning-circle" style="color:#ef4444;"></i></div>
            <div class="message-content" style="border-left: 3px solid #ef4444;">
                Backend connection failed. Please ensure the server is running at localhost:8000.
            </div>
        </div>`);
    scrollToBottom();
}

function scrollToBottom() {
    messagesContainer.scrollTo({ top: messagesContainer.scrollHeight, behavior: 'smooth' });
}

form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const query = input.value.trim();
    if (!query) return;
    input.value = '';
    sendBtn.disabled = true;
    appendUserMessage(query);
    const typingId = appendTypingIndicator();

    try {
        const response = await fetch('/api/query', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query, grade: gradeLevel })
        });
        if (!response.ok) throw new Error('API Error');
        const data = await response.json();
        removeTypingIndicator(typingId);
        appendAiResponse(data);
    } catch (err) {
        console.error(err);
        removeTypingIndicator(typingId);
        appendErrorResponse();
    } finally {
        sendBtn.disabled = false;
        input.focus();
    }
});

// File Upload
const fileDropArea = document.getElementById('fileDropArea');
const fileInput = document.getElementById('fileInput');
const fileMsg = document.getElementById('fileMsg');
const archSubtext = document.getElementById('architectureSubtext');

['dragenter', 'dragover', 'dragleave', 'drop'].forEach(e => fileDropArea.addEventListener(e, ev => { ev.preventDefault(); ev.stopPropagation(); }));
['dragenter', 'dragover'].forEach(e => fileDropArea.addEventListener(e, () => fileDropArea.classList.add('dragover')));
['dragleave', 'drop'].forEach(e => fileDropArea.addEventListener(e, () => fileDropArea.classList.remove('dragover')));

fileDropArea.addEventListener('drop', e => handleFiles(e.dataTransfer.files));
fileInput.addEventListener('change', function () { handleFiles(this.files); });

async function handleFiles(files) {
    if (!files.length) return;
    const file = files[0];
    if (file.type !== 'application/pdf') { fileMsg.textContent = 'Please upload a PDF file.'; fileMsg.style.color = '#ef4444'; return; }
    fileMsg.textContent = 'Uploading & Indexing...';
    fileMsg.style.color = '#10b981';
    const formData = new FormData();
    formData.append('file', file);
    try {
        const resp = await fetch('/api/upload', { method: 'POST', body: formData });
        if (!resp.ok) throw new Error('Upload failed');
        const data = await resp.json();
        fileMsg.textContent = '✓ ' + file.name;
        archSubtext.textContent = `${data.chapters} sections · ${data.chunks} chunks indexed`;
        messagesContainer.insertAdjacentHTML('beforeend', `
            <div class="message ai-message welcome">
                <div class="avatar"><i class="ph-fill ph-check-circle" style="color:#10b981;"></i></div>
                <div class="message-content">
                    <b>${file.name}</b> ingested successfully!<br>
                    <span style="color:#64748b;font-size:0.85rem;">Indexed ${data.chunks} chunks across ${data.chapters} virtual sections. You can now ask questions.</span>
                </div>
            </div>`);
        scrollToBottom();
    } catch (err) {
        fileMsg.textContent = 'Upload Error!';
        fileMsg.style.color = '#ef4444';
    }
}
