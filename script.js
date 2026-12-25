const $ = id => document.getElementById(id);
const uploadForm = $('uploadForm');
const pdfFile = $('pdfFile');
const uploadStatus = $('uploadStatus');
const uploadButton = $('uploadButton');
const documentInfo = $('documentInfo');
const documentList = $('documentList');
const chatForm = $('chatForm');
const questionInput = $('questionInput');
const sendButton = $('sendButton');
const chatMessages = $('chatMessages');
const sourceArea = $('sourceArea');

function setStatus(text, kind='') { uploadStatus.textContent = text; uploadStatus.className = kind; }
async function readJson(response) {
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
  return data;
}
function addMessage(sender, content) {
  const node = document.createElement('div');
  node.className = 'message ' + sender;
  node.textContent = content;
  chatMessages.appendChild(node);
  chatMessages.scrollTop = chatMessages.scrollHeight;
  return node;
}
async function refreshDocuments() {
  const data = await readJson(await fetch('/documents'));
  documentList.replaceChildren();
  if (!data.documents.length) {
    const empty = document.createElement('p'); empty.className='muted'; empty.textContent='No PDFs uploaded yet.';
    documentList.appendChild(empty); return;
  }
  for (const doc of data.documents) {
    const row = document.createElement('div'); row.className='doc-item';
    const detail = document.createElement('div');
    const name = document.createElement('strong'); name.textContent = doc.filename;
    const meta = document.createElement('small'); meta.textContent = `${doc.pages} pages · ${doc.chunks} chunks`;
    detail.append(name,meta);
    const remove = document.createElement('button'); remove.className='remove'; remove.type='button'; remove.textContent='Remove';
    remove.addEventListener('click', async () => {
      if (!confirm(`Remove ${doc.filename}?`)) return;
      try { await readJson(await fetch(`/documents/${encodeURIComponent(doc.id)}`, {method:'DELETE'})); clearView(); await refreshDocuments(); setStatus('Document removed.', 'success'); }
      catch (e) { setStatus(e.message, 'error'); }
    });
    row.append(detail,remove); documentList.appendChild(row);
  }
}
uploadForm.addEventListener('submit', async event => {
  event.preventDefault();
  const file = pdfFile.files[0];
  if (!file) return setStatus('Please select a PDF file.', 'error');
  if (!file.name.toLowerCase().endsWith('.pdf')) return setStatus('Only PDF files are supported.', 'error');
  if (file.size > 10*1024*1024) return setStatus('PDF must be 10 MB or less.', 'error');
  const body = new FormData(); body.append('pdf',file,file.name);
  uploadButton.disabled = true; uploadButton.textContent = 'Processing...'; setStatus('Processing your PDF...');
  try {
    const data = await readJson(await fetch('/upload',{method:'POST',body}));
    setStatus(data.message,'success');
    await refreshDocuments(); addMessage('bot', `Ready to search.`);
    pdfFile.value = '';
  } catch(e) { setStatus(e.message,'error'); }
  finally { uploadButton.disabled=false; uploadButton.textContent='Upload & Process PDF'; }
});
function showSources(results) {
  sourceArea.replaceChildren();
  if (!results || !results.length) return;
  const heading = document.createElement('strong'); heading.textContent='Document sources'; sourceArea.appendChild(heading);
  for (const source of results) {
    const node=document.createElement('div'); node.className='source';
    node.textContent=`${source.filename} · page ${source.page}\n${source.text}`;
    sourceArea.appendChild(node);
  }
}
async function ask(question) {
  if (!question.trim()) return;
  addMessage('user',question); questionInput.value=''; sendButton.disabled=true;
  const waiting=addMessage('bot','Thinking...');
  try {
    const data=await readJson(await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question})}));
    waiting.textContent=data.answer; showSources(data.results);
  } catch(e) { waiting.textContent=e.message; showSources([]); }
  finally { sendButton.disabled=false; questionInput.focus(); }
}
chatForm.addEventListener('submit',e=>{e.preventDefault();ask(questionInput.value.trim());});
document.querySelectorAll('[data-question]').forEach(button=>button.addEventListener('click',()=>ask(button.dataset.question)));
$('clearChat').addEventListener('click',async()=>{
  try { await readJson(await fetch('/clear_chat',{method:'POST'})); chatMessages.replaceChildren(); sourceArea.replaceChildren(); addMessage('bot','Chat cleared. Your uploaded PDFs are still available.'); }
  catch(e) { addMessage('bot',e.message); }
});
refreshDocuments().catch(e=>setStatus(e.message,'error'));

function clearView() {
  chatMessages.replaceChildren();
  sourceArea.replaceChildren();
  documentInfo.textContent = '';
}
