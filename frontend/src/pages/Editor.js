import React, { useState, useEffect, useRef } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import api from '../api';
import Editor from '@monaco-editor/react';

function CodeEditorPage({ setIsAuthenticated }) {
  const [code, setCode] = useState('# Write your Python code here\nprint("Hello, World!")');
  const [output, setOutput] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const [user, setUser] = useState(null);
  const [testResults, setTestResults] = useState(null);
  
  const [searchParams] = useSearchParams();
  const taskId = searchParams.get('task');
  const [taskInfo, setTaskInfo] = useState(null);

  // Статистика
  const [stats, setStats] = useState(() => {
    const cached = localStorage.getItem('user_stats');
    return cached ? JSON.parse(cached) : { solved_tasks: 0, total_runs: 0 };
  });
  const [statsLoading, setStatsLoading] = useState(() => !localStorage.getItem('user_stats'));

  // Телеметрия и Keystroke Dynamics
  const [events, setEvents] = useState([]);
  const startTimeRef = useRef(Date.now());
  const lastKeyTimeRef = useRef(Date.now());
  const keyDownTimeRef = useRef({}); // Хранит время нажатия каждой клавиши

  const navigate = useNavigate();

  useEffect(() => {
    const userData = localStorage.getItem('user');
    if (userData) setUser(JSON.parse(userData));
    
    loadHistory();
    api.get('/auth/stats')
      .then(res => {
        setStats(res.data);
        localStorage.setItem('user_stats', JSON.stringify(res.data));
      })
      .catch(err => console.error('Failed to load stats', err))
      .finally(() => setStatsLoading(false));
  }, []);

  useEffect(() => {
    if (taskId) {
      api.get(`/tasks/${taskId}`)
        .then(res => {
          setTaskInfo(res.data);
          setCode(res.data.initial_code || '');
        })
        .catch(err => console.error("Ошибка загрузки задачи:", err));
    } else {
      setTaskInfo(null);
      setCode('# Write your Python code here\nprint("Hello, World!")');
      setTestResults(null);
      setError('');
      setOutput('');
    }
    
    // Сбрасываем сессию телеметрии при смене задачи
    startTimeRef.current = Date.now();
    setEvents([]);
    lastKeyTimeRef.current = Date.now();
    keyDownTimeRef.current = {};

    // --- ОТСЛЕЖИВАНИЕ ФОКУСА ОКНА ---
    const handleBlur = () => logEvent('window_blur');
    const handleFocus = () => logEvent('window_focus');

    window.addEventListener('blur', handleBlur);
    window.addEventListener('focus', handleFocus);

    return () => {
      window.removeEventListener('blur', handleBlur);
      window.removeEventListener('focus', handleFocus);
    };
  }, [taskId]);

  const loadHistory = async () => {
    try {
      const response = await api.get('/code/history');
      setHistory(response.data);
    } catch (err) {
      console.error('Failed to load history', err);
    }
  };

  // --- ТЕЛЕМЕТРИЯ ---
  const logEvent = (type, details = {}) => {
    const now = Date.now();
    const delay = now - lastKeyTimeRef.current;
    lastKeyTimeRef.current = now;

    setEvents(prev => [...prev, {
      timestamp: now - startTimeRef.current,
      type: type,
      // Для keyup и системных событий (blur/focus/copy) не считаем delay
      delay: (type === 'keydown' || type === 'paste') ? delay : 0,
      ...details
    }]);
  };

  const sendTelemetry = async () => {
    try {
      const timeSpent = (Date.now() - startTimeRef.current) / 1000;
      
      await api.post('/telemetry/save', {
        task_id: taskInfo?.id || null,
        final_code: code,
        time_spent_seconds: timeSpent,
        events: events 
      });
      
      setEvents([]);
      startTimeRef.current = Date.now(); 
      keyDownTimeRef.current = {};
    } catch (err) {
      console.error('Ошибка отправки телеметрии:', err);
    }
  };

  // --- ОБРАБОТЧИКИ ---
  const handleRunCode = async () => {
    await sendTelemetry();
    setLoading(true); setOutput(''); setError(''); setTestResults(null);

    try {
      const response = await api.post('/code/execute', { code });
      if (response.data.error) setError(response.data.error);
      else setOutput(response.data.output);
      loadHistory();
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to execute code');
    } finally { setLoading(false); }
  };

  const handleCheckCode = async () => {
    await sendTelemetry();
    setLoading(true); setOutput(''); setError(''); setTestResults(null);

    try {
      const response = await api.post('/code/execute', { code, task_id: taskInfo?.id });
      
      if (response.data.tests && response.data.tests.length > 0) {
        setTestResults(response.data.tests);
        if (response.data.tests.every(t => t.passed)) {
          api.get('/auth/stats').then(res => {
            setStats(res.data);
            localStorage.setItem('user_stats', JSON.stringify(res.data));
          });
        }
      } else {
        setError("Тесты для этой задачи не настроены или не были переданы.");
      }
      loadHistory();
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to execute code');
    } finally { setLoading(false); }
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    localStorage.removeItem('user_stats');
    delete api.defaults.headers.common['Authorization'];
    setIsAuthenticated(false);
    navigate('/login');
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h1 style={styles.title}>Python Code Editor</h1>
        <div style={styles.userInfo}>
          <span style={styles.username}>
            Welcome, {user?.username}! 
            {statsLoading ? (
              <span style={{ color: '#858585', marginLeft: '10px' }}>...</span>
            ) : (
              <span style={{ marginLeft: '10px' }}>
                (Решено: <strong style={{ color: '#89d185' }}>{stats.solved_tasks}</strong>)
              </span>
            )}
          </span>
          
          <button onClick={() => navigate('/editor')} style={{ ...styles.logoutButton, color: '#89d185', borderColor: '#89d185', marginRight: '10px' }}>Редактор кода</button>
          <button onClick={() => navigate('/tasks')} style={{ ...styles.logoutButton, color: '#9cdcfe', borderColor: '#9cdcfe', marginRight: '10px' }}>Задачи</button>
          <button onClick={handleLogout} style={styles.logoutButton}>Logout</button>
        </div>
      </div>

      <div style={styles.main}>
        <div style={styles.editorSection}>
          {taskInfo && (
            <div style={{ backgroundColor: '#2d2d2d', padding: '1rem', borderRadius: '6px', marginBottom: '1rem', borderLeft: '4px solid #0e639c' }}>
              <h3 style={{ margin: '0 0 0.5rem 0', color: '#9cdcfe' }}>{taskInfo.title}</h3>
              <p style={{ margin: 0, color: '#d4d4d4', fontSize: '0.9rem', whiteSpace: 'pre-wrap' }}>{taskInfo.description}</p>
            </div>
          )}

          <div style={{ border: '1px solid #3c3c3c', borderRadius: '6px', overflow: 'hidden', marginBottom: '1rem' }}>
            <Editor
              height="400px" 
              defaultLanguage="python" 
              theme="vs-dark" 
              value={code}
              onChange={(value) => setCode(value || '')}
              onMount={(editor) => {
                // 1. Перехват вставки
                editor.onDidPaste((e) => {
                  const model = editor.getModel();
                  const pastedText = model.getValueInRange(e.range);
                  logEvent('paste', { length: pastedText.length });
                });

                // 2. Перехват нажатия клавиши (KeyDown)
                editor.onKeyDown((e) => {
                  const key = e.browserEvent.key;
                  keyDownTimeRef.current[key] = Date.now();
                  if (key === 'Backspace' || key === 'Delete') {
                    logEvent('delete', { key: key });
                  } else if (key.length === 1 || key === 'Enter' || key === 'Tab') {
                    logEvent('keydown', { key: key });
                  }
                });

                // 3. Перехват отпускания клавиши (KeyUp) - Keystroke Dynamics
                editor.onKeyUp((e) => {
                  const key = e.browserEvent.key;
                  const downTime = keyDownTimeRef.current[key];
                  if (downTime) {
                    const dwellTime = Date.now() - downTime;
                    logEvent('keyup', { key: key, dwell_time: dwellTime });
                    delete keyDownTimeRef.current[key];
                  }
                });

                // 4. Перехват копирования и вырезания (через глобальные события)
                const handleCopy = () => logEvent('copy');
                const handleCut = () => logEvent('cut');

                window.addEventListener('copy', handleCopy);
                window.addEventListener('cut', handleCut);

                // Очистка при размонтировании
                editor.onDidDispose(() => {
                  window.removeEventListener('copy', handleCopy);
                  window.removeEventListener('cut', handleCut);
                });
              }}
              options={{
                minimap: { enabled: false }, 
                fontSize: 15, 
                fontFamily: "'JetBrains Mono', 'Consolas', monospace",
                lineNumbers: 'on', 
                scrollBeyondLastLine: false, 
                automaticLayout: true, 
                tabSize: 4,
                padding: { top: 10, bottom: 10 }, 
                autoClosingBrackets: 'never', 
                autoClosingQuotes: 'never', 
                autoSurround: 'never'
              }}
            />
          </div>

          <div style={{ display: 'flex', gap: '1rem' }}>
            <button onClick={handleRunCode} style={styles.runButton} disabled={loading}>
              {loading ? 'Running...' : 'Run Code'}
            </button>
            {taskInfo && (
              <button onClick={handleCheckCode} style={{ ...styles.runButton, backgroundColor: '#28a745' }} disabled={loading}>
                Проверить решение
              </button>
            )}
          </div>
        </div>

        <div style={styles.outputSection}>
          <h3>Output</h3>
          <div style={styles.outputBox}>
            {error && <pre style={styles.errorOutput}>{error}</pre>}
            {output && <pre style={styles.successOutput}>{output}</pre>}
            
            {testResults && (
              <div>
                <h4 style={{ marginTop: 0, color: 'white' }}>Результаты тестов:</h4>
                {testResults.map((test, idx) => (
                  <div key={idx} style={{ 
                    marginBottom: '10px', padding: '10px', borderRadius: '4px',
                    backgroundColor: test.passed ? 'rgba(40, 167, 69, 0.2)' : 'rgba(220, 53, 69, 0.2)',
                    borderLeft: `4px solid ${test.passed ? '#28a745' : '#dc3545'}`
                  }}>
                    <strong style={{ color: test.passed ? '#89d185' : '#f48771' }}>
                      Тест {test.test_num}: {test.passed ? 'ПРОЙДЕН' : 'ПРОВАЛЕН'}
                    </strong>
                    {!test.passed && (
                      <div style={{ fontSize: '0.85rem', marginTop: '5px', color: '#d4d4d4' }}>
                        <div>Ввод: <code>{test.input ? test.input.replace(/\n/g, '\\n') : '(пусто)'}</code></div>
                        <div>Ожидалось: <code>{test.expected}</code></div>
                        <div>Получено: <code>{test.actual}</code></div>
                        {test.error && <div style={{ color: '#f48771' }}>Ошибка: {test.error}</div>}
                      </div>
                    )}
                  </div>
                ))}
                
                {testResults.every(t => t.passed) && (
                  <div style={{ color: '#89d185', fontWeight: 'bold', marginTop: '10px', fontSize: '1.1rem' }}>
                    🎉 Отлично! Все тесты пройдены.
                  </div>
                )}
              </div>
            )}
            
            {!error && !output && !testResults && <div style={styles.placeholder}>Run your code or check solution</div>}
          </div>

          <h3 style={{ marginTop: '20px' }}>Recent Runs</h3>
          <div style={styles.historyBox}>
            {history.length === 0 ? (
              <div style={styles.placeholder}>No code runs yet</div>
            ) : (
              history.map((run, index) => (
                <div key={run.id} style={styles.historyItem}>
                  <div style={styles.historyHeader}>
                    <span>Run #{index + 1}</span>
                    <span style={styles.historyDate}>{new Date(run.created_at).toLocaleString()}</span>
                  </div>
                  <div style={styles.historyCode}>{run.code.substring(0, 100)}...</div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

const styles = {
  container: { minHeight: '100vh', backgroundColor: '#1e1e1e', color: '#d4d4d4' },
  header: {
    backgroundColor: '#252526', color: '#cccccc', padding: '1rem 2rem',
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
    borderBottom: '1px solid #333333',
  },
  title: { margin: 0, fontSize: '1.5rem', fontWeight: '500' },
  userInfo: { display: 'flex', alignItems: 'center', gap: '1rem' },
  username: { fontSize: '0.9rem', color: '#9cdcfe' },
  logoutButton: {
    padding: '0.5rem 1rem', backgroundColor: 'transparent', color: '#f48771',
    border: '1px solid #f48771', borderRadius: '4px', cursor: 'pointer',
  },
  main: { display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', padding: '2rem' },
  editorSection: {
    backgroundColor: '#252526', padding: '1.2rem', borderRadius: '8px',
    boxShadow: '0 4px 12px rgba(0,0,0,0.3)', display: 'flex', flexDirection: 'column',
  },
  outputSection: {
    backgroundColor: '#252526', padding: '1.2rem', borderRadius: '8px',
    boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
  },
  runButton: {
    padding: '0.75rem 1.5rem', backgroundColor: '#0e639c', color: '#ffffff',
    border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '1rem',
    fontWeight: 'bold',
  },
  outputBox: {
    backgroundColor: '#1e1e1e', color: '#d4d4d4', padding: '14px 16px',
    borderRadius: '6px', fontFamily: "'JetBrains Mono', 'Consolas', monospace",
    fontSize: '14px', lineHeight: '1.6', minHeight: '200px', maxHeight: '400px',
    overflow: 'auto', boxSizing: 'border-box', border: '1px solid #3c3c3c',
  },
  errorOutput: { color: '#f48771', margin: 0 },
  successOutput: { color: '#89d185', margin: 0 },
  placeholder: { color: '#6a6a6a', textAlign: 'center', padding: '2rem' },
  historyBox: {
    maxHeight: '200px', overflow: 'auto', border: '1px solid #3c3c3c',
    borderRadius: '6px', backgroundColor: '#1e1e1e',
  },
  historyItem: { padding: '0.75rem', borderBottom: '1px solid #333333' },
  historyHeader: {
    display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem',
    fontSize: '0.85rem', color: '#9cdcfe',
  },
  historyDate: { fontSize: '0.75rem', color: '#6a6a6a' },
  historyCode: { fontFamily: 'monospace', fontSize: '0.85rem', color: '#ce9178' },
};

export default CodeEditorPage;