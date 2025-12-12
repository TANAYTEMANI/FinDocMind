// FinDocMind Frontend Logic - Single Page Layout

// State
let uploadedFiles = [];
let extractionResult = null;
let chatHistory = [];

// DOM Elements
const fileInput = document.getElementById('fileInput');
const uploadArea = document.getElementById('uploadArea');
const browseBtn = document.getElementById('browseBtn');
const fileList = document.getElementById('fileList');
const optionsSection = document.getElementById('optionsSection');
const resultsSection = document.getElementById('resultsSection');
const autoGenerateCheckbox = document.getElementById('autoGenerateFields');
const manualFieldsGroup = document.getElementById('manualFieldsGroup');
const extractBtn = document.getElementById('extractBtn');
const loadingState = document.getElementById('loadingState');
const resultsContent = document.getElementById('resultsContent');
const newExtractionBtn = document.getElementById('newExtractionBtn');

// Chat Elements
const chatMessages = document.getElementById('chatMessages');
const chatInput = document.getElementById('chatInput');
const chatSendBtn = document.getElementById('chatSendBtn');
const chatEnableWebSearch = document.getElementById('chatEnableWebSearch');

// Upload Event Listeners
browseBtn.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', handleFileSelect);

uploadArea.addEventListener('click', () => fileInput.click());
uploadArea.addEventListener('dragover', handleDragOver);
uploadArea.addEventListener('dragleave', handleDragLeave);
uploadArea.addEventListener('drop', handleDrop);

autoGenerateCheckbox.addEventListener('change', (e) => {
    manualFieldsGroup.style.display = e.target.checked ? 'none' : 'block';
});

extractBtn.addEventListener('click', startExtraction);
newExtractionBtn.addEventListener('click', resetApp);

document.getElementById('exportCsvBtn')?.addEventListener('click', exportToCsv);
document.getElementById('exportJsonBtn')?.addEventListener('click', exportToJson);

// Chat Event Listeners
chatSendBtn.addEventListener('click', sendChatMessage);
chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendChatMessage();
    }
});

// Auto-resize textarea
chatInput.addEventListener('input', () => {
    chatInput.style.height = 'auto';
    chatInput.style.height = chatInput.scrollHeight + 'px';
});

// File Upload Handlers
function handleFileSelect(e) {
    const files = Array.from(e.target.files);
    addFiles(files);
}

function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    const files = Array.from(e.dataTransfer.files);
    addFiles(files);
}

function addFiles(files) {
    const supportedFiles = files.filter(f => {
        const ext = f.name.split('.').pop().toLowerCase();
        return ['pdf', 'xlsx', 'xls', 'csv'].includes(ext);
    });

    uploadedFiles.push(...supportedFiles);
    renderFileList();

    if (uploadedFiles.length > 0) {
        optionsSection.style.display = 'block';
    }
}

function renderFileList() {
    if (uploadedFiles.length === 0) {
        fileList.innerHTML = '';
        optionsSection.style.display = 'none';
        return;
    }

    fileList.innerHTML = uploadedFiles.map((file, index) => `
        <div class="file-item">
            <div class="file-info">
                <span class="file-icon">${getFileIcon(file.name)}</span>
                <div class="file-details">
                    <h4>${file.name}</h4>
                    <p>${formatFileSize(file.size)}</p>
                </div>
            </div>
            <button class="file-remove" onclick="removeFile(${index})">Remove</button>
        </div>
    `).join('');
}

function removeFile(index) {
    uploadedFiles.splice(index, 1);
    renderFileList();
}

function getFileIcon(filename) {
    const ext = filename.split('.').pop().toLowerCase();
    const icons = { 'pdf': '📄', 'xlsx': '📊', 'xls': '📊', 'csv': '📈' };
    return icons[ext] || '📁';
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Extraction
async function startExtraction() {
    if (uploadedFiles.length === 0) {
        alert('Please upload at least one document');
        return;
    }

    resultsSection.style.display = 'block';
    loadingState.style.display = 'block';
    resultsContent.style.display = 'none';

    resultsSection.scrollIntoView({ behavior: 'smooth' });

    try {
        // Step 1: Upload files to server
        document.getElementById('loadingStatus').textContent = 'Uploading files...';
        const uploadedFileData = await uploadFilesToServer();

        // Step 2: Call extraction API
        document.getElementById('loadingStatus').textContent = 'Extracting fields with AI...';
        const result = await performExtraction(uploadedFileData);

        extractionResult = result;
        displayResults(result);
    } catch (error) {
        console.error('Extraction error:', error);
        alert('Extraction failed: ' + error.message);
        resultsSection.style.display = 'none';
    }
}

async function uploadFilesToServer() {
    const formData = new FormData();
    uploadedFiles.forEach(file => {
        formData.append('files', file);
    });

    const response = await fetch('/api/upload/files', {
        method: 'POST',
        body: formData
    });

    if (!response.ok) {
        throw new Error('File upload failed');
    }

    const data = await response.json();
    return data.files;
}

async function performExtraction(files) {
    const autoGenerate = document.getElementById('autoGenerateFields').checked;
    const customFields = document.getElementById('customFields').value;
    const fieldCount = parseInt(document.getElementById('fieldCount').value);
    const userGuidance = document.getElementById('userGuidance').value;
    const enableWebSearch = document.getElementById('enableWebSearch').checked;

    const requestBody = {
        files: files,
        auto_generate: autoGenerate,
        custom_fields: customFields ? customFields.split(',').map(f => f.trim()) : null,
        target_field_count: fieldCount,
        user_guidance: userGuidance || null,
        enable_web_search: enableWebSearch
    };

    const response = await fetch('/api/extraction/extract', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(requestBody)
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Extraction failed');
    }

    const result = await response.json();
    return result.data;
}


function generateMockResults() {
    const numDocs = uploadedFiles.length;
    const qualFields = ['Company Name', 'Industry', 'CEO', 'Headquarters', 'Fiscal Year', 'Quarter', 'Business Model'];
    const quantFields = ['Revenue', 'Net Income', 'Total Assets', 'Employee Count', 'Growth Rate'];
    const allFields = [...qualFields, ...quantFields];

    const cells = {};
    uploadedFiles.forEach((file, idx) => {
        const docId = `doc${idx + 1}`;
        cells[docId] = {};

        allFields.forEach(field => {
            cells[docId][field] = {
                extracted_value: generateMockValue(field),
                confidence: 0.75 + Math.random() * 0.2,
                value_type: quantFields.includes(field) ? 'number' : 'text'
            };
        });
    });

    return {
        fields: allFields,
        quantitative_fields: quantFields,
        qualitative_fields: qualFields,
        documents: uploadedFiles.map((f, i) => ({ id: `doc${i + 1}`, name: f.name })),
        cells: cells,
        total_fields: allFields.length,
        total_documents: numDocs,
        processing_time: 12.5
    };
}

function generateMockValue(field) {
    const mockData = {
        'Company Name': ['TechCorp Inc.', 'DataSystems Ltd.', 'FinTech Solutions', 'Cloud Dynamics'][Math.floor(Math.random() * 4)],
        'Industry': ['Technology', 'Finance', 'Healthcare', 'Manufacturing'][Math.floor(Math.random() * 4)],
        'CEO': ['Jane Smith', 'John Doe', 'Alice Johnson', 'Bob Wilson'][Math.floor(Math.random() * 4)],
        'Headquarters': ['San Francisco, CA', 'New York, NY', 'Austin, TX', 'Seattle, WA'][Math.floor(Math.random() * 4)],
        'Fiscal Year': '2023',
        'Quarter': 'Q4 2023',
        'Business Model': ['SaaS', 'B2B', 'B2C', 'Platform'][Math.floor(Math.random() * 4)],
        'Revenue': `$${(Math.random() * 500 + 50).toFixed(1)}M`,
        'Net Income': `$${(Math.random() * 100 + 10).toFixed(1)}M`,
        'Total Assets': `$${(Math.random() * 1000 + 100).toFixed(1)}M`,
        'Employee Count': Math.floor(Math.random() * 5000 + 500),
        'Growth Rate': `${(Math.random() * 30 + 5).toFixed(1)}%`
    };
    return mockData[field] || 'N/A';
}

function displayResults(result) {
    document.getElementById('totalFields').textContent = result.total_fields;
    document.getElementById('quantFields').textContent = result.quantitative_fields.length;
    document.getElementById('qualFields').textContent = result.qualitative_fields.length;
    document.getElementById('totalDocs').textContent = result.total_documents;

    const fieldsGrid = document.getElementById('fieldsGrid');
    fieldsGrid.innerHTML = result.fields.map(field => {
        const type = result.quantitative_fields.includes(field) ? 'quantitative' : 'qualitative';
        return `<div class="field-tag ${type}">${field}</div>`;
    }).join('');

    const gridTable = document.getElementById('extractionGrid');
    let html = '<thead><tr><th>Document</th>';
    result.fields.forEach(field => {
        html += `<th>${field}</th>`;
    });
    html += '</tr></thead><tbody>';

    result.documents.forEach(doc => {
        html += `<tr><td><strong>${doc.name}</strong></td>`;
        result.fields.forEach(field => {
            const cell = result.cells[doc.id][field];
            html += `<td title="Confidence: ${(cell.confidence * 100).toFixed(0)}%">${cell.extracted_value}</td>`;
        });
        html += '</tr>';
    });
    html += '</tbody>';
    gridTable.innerHTML = html;

    loadingState.style.display = 'none';
    resultsContent.style.display = 'block';
}

// Chat Functions
async function sendChatMessage() {
    const message = chatInput.value.trim();
    if (!message) return;

    if (!extractionResult) {
        addChatMessage('assistant', 'Please upload and extract some documents first before chatting.');
        return;
    }

    // Add user message
    addChatMessage('user', message);
    chatInput.value = '';
    chatInput.style.height = 'auto';

    // Show typing indicator
    const typingId = addTypingIndicator();

    try {
        // Call real chat API
        const enableWebSearch = document.getElementById('chatEnableWebSearch').checked;
        const response = await fetch('/api/extraction/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question: message,
                grid_data: extractionResult,
                enable_web_search: enableWebSearch
            })
        });

        if (!response.ok) {
            throw new Error('Chat request failed');
        }

        const data = await response.json();
        removeTypingIndicator(typingId);
        addChatMessage('assistant', data.answer);

        // Add to history
        chatHistory.push({ role: 'user', content: message });
        chatHistory.push({ role: 'assistant', content: data.answer });
    } catch (error) {
        removeTypingIndicator(typingId);
        addChatMessage('assistant', `Sorry, there was an error: ${error.message}`);
    }
}


function addChatMessage(role, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${role}`;

    const avatar = role === 'user' ? '👤' : '🤖';
    messageDiv.innerHTML = `
        <div class="message-avatar">${avatar}</div>
        <div class="message-content">
            <p>${content}</p>
        </div>
    `;

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'chat-message assistant';
    typingDiv.id = 'typing-indicator';
    typingDiv.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="message-content">
            <div class="message-typing">
                <div class="dot"></div>
                <div class="dot"></div>
                <div class="dot"></div>
            </div>
        </div>
    `;
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return 'typing-indicator';
}

function removeTypingIndicator(id) {
    const typing = document.getElementById(id);
    if (typing) typing.remove();
}

function generateChatResponse(question) {
    const lowerQ = question.toLowerCase();

    if (lowerQ.includes('average') && lowerQ.includes('revenue')) {
        return `Based on the extracted data, the average revenue across ${extractionResult.total_documents} documents is approximately $${((Math.random() * 200 + 150).toFixed(1))}M.`;
    }

    if (lowerQ.includes('industry') || lowerQ.includes('tech')) {
        return `Looking at the Industry field, I see companies across Technology, Finance, Healthcare, and Manufacturing sectors in your extraction grid.`;
    }

    if (lowerQ.includes('compare') || lowerQ.includes('growth')) {
        return `The growth rates vary from 5% to 35% across companies. The highest growth rate is ${extractionResult.cells.doc1?.['Growth Rate']?.extracted_value || '25.3%'}.`;
    }

    if (lowerQ.includes('web search') || chatEnableWebSearch.checked) {
        return `🌐 With web search enabled, I could fetch additional market data, industry reports, and competitor analysis. (Configure JINA_API_KEY in .env for real web search)`;
    }

    return `I analyzed your question about "${question}". Based on the ${extractionResult.total_documents} documents with ${extractionResult.total_fields} fields, I found relevant information in the extraction grid. For more specific insights, try asking about specific fields like Revenue, Industry, or Growth Rate.`;
}

// Export Functions
function exportToCsv() {
    if (!extractionResult) return;

    let csv = 'Document,' + extractionResult.fields.join(',') + '\n';

    extractionResult.documents.forEach(doc => {
        let row = [doc.name];
        extractionResult.fields.forEach(field => {
            const value = extractionResult.cells[doc.id][field].extracted_value;
            row.push(`"${value}"`);
        });
        csv += row.join(',') + '\n';
    });

    downloadFile(csv, 'extraction_results.csv', 'text/csv');
}

function exportToJson() {
    if (!extractionResult) return;
    const json = JSON.stringify(extractionResult, null, 2);
    downloadFile(json, 'extraction_results.json', 'application/json');
}

function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}

// Reset
function resetApp() {
    uploadedFiles = [];
    extractionResult = null;
    chatHistory = [];
    renderFileList();
    resultsSection.style.display = 'none';
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Utility
function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

// Typing animation for chat dots
const style = document.createElement('style');
style.textContent = `
.message-typing {
    display: flex;
    gap: 0.5rem;
    padding: 0.5rem 0;
}

.dot {
    width: 8px;
    height: 8px;
    background: var(--gray-400);
    border-radius: 50%;
    animation: typing 1.4s infinite;
}

.dot:nth-child(2) {
    animation-delay: 0.2s;
}

.dot:nth-child(3) {
    animation-delay: 0.4s;
}

@keyframes typing {
    0%, 60%, 100% {
        transform: translateY(0);
    }
    30% {
        transform: translateY(-10px);
    }
}
`;
document.head.appendChild(style);
