import React, { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';

const API_URL = 'http://127.0.0.1:8000';

function App() {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'System Online. Standing by for factory documentation queries.', sources: [] }
  ]);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('chat'); // 'chat', 'analytics'
  const [analytics, setAnalytics] = useState({ gaps: [] });
  const [activeApp, setActiveApp] = useState('General'); // This will now refer to the category ID
  const [showCapture, setShowCapture] = useState(false); // Keeping this for now, will be replaced by showKnowledgeForm
  const [captureTitle, setCaptureTitle] = useState('');
  const [captureContent, setCaptureContent] = useState('');
  const [showKnowledgeForm, setShowKnowledgeForm] = useState(false); // New state for knowledge form visibility
  const [newKnowledge, setNewKnowledge] = useState({ title: '', content: '', category: 'General' }); // New state for knowledge form data

  const appCategories = [
    { id: 'General', name: 'General Support', icon: '🛠️' },
    { id: 'AMR', name: 'RoboKart (AMR)', icon: '🤖' },
    { id: 'Camera', name: 'Y-Calibrate (Camera)', icon: '📸' },
    { id: 'Loader', name: 'Y-Loader (Tools)', icon: '📁' }
  ];
  const chatEndRef = useRef(null); // Original ref
  const chatWindowRef = useRef(null); // New ref for chat window scrolling

  // Original apps array is now replaced by appCategories for display purposes
  // const apps = ['General', 'Tool Management', 'Camera App', 'AMR App'];

  const scrollToBottom = () => {
    chatWindowRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, activeTab]); // Scroll when messages change or tab changes

  // Fetch analytics gaps when the analytics tab is active
  useEffect(() => {
    if (activeTab === 'analytics') {
      fetchAnalyticsGaps();
    }
  }, [activeTab]);

  const fetchAnalyticsGaps = async () => {
    try {
      const response = await fetch(`${API_URL}/gaps`);
      if (!response.ok) throw new Error('Failed to fetch analytics gaps');
      const data = await response.json();
      setAnalytics({ gaps: data.gaps });
    } catch (error) {
      console.error('Error fetching analytics gaps:', error);
      setAnalytics({ gaps: [] });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    // Add a placeholder message for the assistant
    const currentMessagesLength = messages.length;
    setMessages(prev => [...prev, { role: 'assistant', content: 'Thinking...', sources: [] }]);

    try {
      const response = await fetch(`${API_URL}/query`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          prompt: input,
          history: messages,
          category: activeApp // Use the new activeApp (category ID)
        })
      });

      if (!response.ok) throw new Error('API Error');

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let fullContent = '';
      let buffer = '';
      let isFirstToken = true;

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop(); // Keep the partial line for next chunk

        for (const line of lines) {
          const trimmedLine = line.trim();
          if (!trimmedLine || !trimmedLine.startsWith('data: ')) continue;
          
          try {
            const data = JSON.parse(trimmedLine.replace('data: ', ''));
            
            if (data.sources) {
              setMessages(prev => {
                const newMsgs = [...prev];
                const msgIndex = currentMessagesLength + 1;
                if (newMsgs[msgIndex]) {
                  newMsgs[msgIndex].sources = data.sources;
                }
                return newMsgs;
              });
            }
            
            if (data.answer) {
              if (isFirstToken) {
                fullContent = data.answer;
                isFirstToken = false;
              } else {
                fullContent += data.answer;
              }
              
              setMessages(prev => {
                const newMsgs = [...prev];
                const msgIndex = currentMessagesLength + 1;
                if (newMsgs[msgIndex]) {
                  newMsgs[msgIndex].content = fullContent;
                }
                return newMsgs;
              });
            }
          } catch (e) {
            console.error('Error parsing SSE line:', trimmedLine, e);
          }
        }
      }
    } catch (error) {
      setMessages(prev => {
        const newMsgs = [...prev];
        const msgIndex = currentMessagesLength + 1;
        if (newMsgs[msgIndex]) {
          newMsgs[msgIndex].content = `Error: ${error.message}. Is the backend running?`;
        }
        return newMsgs;
      });
    } finally {
      setLoading(false);
    }
  };

  const handleCapture = async (e) => {
    e.preventDefault();
    if (!captureTitle.trim() || !captureContent.trim()) return;

    try {
      const response = await fetch(`${API_URL}/capture`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: captureTitle,
          content: captureContent,
          category: activeApp
        })
      });

      if (!response.ok) throw new Error('Capture failed');
      
      alert('Knowledge Captured Successfully!');
      setCaptureTitle('');
      setCaptureContent('');
      setShowCapture(false);
    } catch (error) {
      alert(`Error: ${error.message}`);
    }
  };

  const handleAddKnowledge = async (e) => {
    e.preventDefault();
    if (!newKnowledge.title.trim() || !newKnowledge.content.trim()) return;

    try {
      const response = await fetch(`${API_URL}/capture`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: newKnowledge.title,
          content: newKnowledge.content,
          category: newKnowledge.category
        })
      });

      if (!response.ok) throw new Error('Capture failed');
      
      alert('Knowledge Captured Successfully!');
      setNewKnowledge({ title: '', content: '', category: 'General' });
      setShowKnowledgeForm(false);
      // Optionally re-fetch gaps if a gap was just fixed
      if (activeTab === 'analytics') {
        fetchAnalyticsGaps();
      }
    } catch (error) {
      alert(`Error: ${error.message}`);
    }
  };

  return (
    <div className="app-container">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>Factory Agent</h2>
          <div className="tab-switcher">
            <button 
              className={activeTab === 'chat' ? 'active' : ''} 
              onClick={() => setActiveTab('chat')}
            >Chat</button>
            <button 
              className={activeTab === 'analytics' ? 'active' : ''} 
              onClick={() => setActiveTab('analytics')}
            >Gaps</button>
          </div>
        </div>
        
        <nav className="category-list">
          <h3>Work Areas</h3>
          {appCategories.map(app => (
            <button
              key={app.id}
              className={`category-item ${activeApp === app.id ? 'active' : ''}`}
              onClick={() => setActiveApp(app.id)}
            >
              <span className="icon">{app.icon}</span>
              <span className="name">{app.name}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <button className="add-knowledge-btn" onClick={() => setShowKnowledgeForm(true)}>
            + Add Knowledge
          </button>
        </div>
      </aside>

      <main className="main-content">
        {activeTab === 'chat' ? (
          <>
            <div className="chat-window" ref={chatWindowRef}>
              {messages.map((msg, idx) => (
                <div key={idx} className={`message ${msg.role}`}>
                  <div className="message-header">
                    {msg.role === 'user' ? 'Operator' : 'AI Assistant'}
                  </div>
                  <div className="message-body">
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  </div>
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="sources">
                      <p>Sources: {msg.sources.join(', ')}</p>
                    </div>
                  )}
                </div>
              ))}
              {loading && !messages.find(m => m.role === 'assistant' && m.content !== 'Thinking...') && (
                <div className="typing-indicator">Typing...</div>
              )}
            </div>

            <form className="input-area" onSubmit={handleSubmit}>
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder={`Ask about ${appCategories.find(a => a.id === activeApp).name}...`}
                disabled={loading}
              />
              <button type="submit" disabled={loading || !input.trim()}>
                {loading ? '...' : 'Send'}
              </button>
            </form>
          </>
        ) : (
          <div className="analytics-view">
            <h2>Knowledge Gap Analytics</h2>
            <p>The following areas have no documentation or the AI couldn't find a confident answer:</p>
            <div className="gap-list">
              {analytics.gaps.length > 0 ? (
                analytics.gaps.map((gap, i) => (
                  <div key={i} className="gap-item">
                    <span className="gap-alert">⚠️ Gap Identified</span>
                    <p className="gap-query">"{gap.prompt}"</p>
                    <small>Category: {gap.category} | Detected at: {new Date(gap.timestamp * 1000).toLocaleTimeString()}</small>
                    <button className="fix-gap-btn" onClick={() => {
                       setShowKnowledgeForm(true);
                       setNewKnowledge(prev => ({ ...prev, title: gap.prompt, category: gap.category }));
                       setActiveTab('chat');
                    }}>Add fix</button>
                  </div>
                ))
              ) : (
                <p className="no-gaps">✅ No critical knowledge gaps detected yet.</p>
              )}
            </div>
          </div>
        )}

        {showKnowledgeForm && (
          <div className="modal-overlay">
            <form onSubmit={handleAddKnowledge} className="capture-form modal-content">
              <h3>Add New Knowledge</h3>
              <input 
                placeholder="Topic Title..." 
                value={newKnowledge.title}
                onChange={e => setNewKnowledge(prev => ({ ...prev, title: e.target.value }))}
                style={{ width: '100%', marginBottom: '10px', padding: '8px', fontSize: '0.9rem' }}
              />
              <textarea 
                placeholder="Enter new instructions or solution details..." 
                value={newKnowledge.content}
                onChange={e => setNewKnowledge(prev => ({ ...prev, content: e.target.value }))}
                style={{ width: '100%', marginBottom: '10px', padding: '8px', fontSize: '0.9rem', height: '120px', resize: 'vertical' }}
              />
              <select
                value={newKnowledge.category}
                onChange={e => setNewKnowledge(prev => ({ ...prev, category: e.target.value }))}
                style={{ width: '100%', marginBottom: '10px', padding: '8px', fontSize: '0.9rem' }}
              >
                {appCategories.map(cat => (
                  <option key={cat.id} value={cat.id}>{cat.name}</option>
                ))}
              </select>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
                <button type="button" onClick={() => setShowKnowledgeForm(false)} style={{ padding: '8px 15px', backgroundColor: '#555', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>Cancel</button>
                <button type="submit" style={{ padding: '8px 15px', backgroundColor: 'var(--accent-color)', color: 'black', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>Save to KB</button>
              </div>
            </form>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
