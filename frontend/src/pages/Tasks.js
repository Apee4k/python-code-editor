import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';

function Tasks() {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  
  const user = JSON.parse(localStorage.getItem('user'));

  const [showForm, setShowForm] = useState(false);
  const [editingTaskId, setEditingTaskId] = useState(null);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [initialCode, setInitialCode] = useState('# Write your code here\n');
  
  // Новое состояние для тестов
  const [testCases, setTestCases] = useState('[]'); 
  
  const [formError, setFormError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    loadTasks();
  }, []);

  const loadTasks = () => {
    api.get('/tasks/')
      .then(res => setTasks(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  };

  const handleOpenCreate = () => {
    setEditingTaskId(null);
    setTitle('');
    setDescription('');
    setInitialCode('# Write your code here\n');
    setTestCases('[]'); // Сбрасываем тесты
    setFormError('');
    setShowForm(true);
  };

  const handleOpenEdit = (e, task) => {
    e.stopPropagation();
    setEditingTaskId(task.id);
    setTitle(task.title);
    setDescription(task.description);
    setInitialCode(task.initial_code);
    setTestCases(task.test_cases || '[]'); // Загружаем тесты
    setFormError('');
    setShowForm(true);
  };

  const handleDelete = async (e, taskId) => {
    e.stopPropagation();
    if (!window.confirm('Вы уверены, что хотите удалить эту задачу?')) return;
    try {
      await api.delete(`/tasks/${taskId}`);
      loadTasks();
    } catch (err) {
      alert(err.response?.data?.error || 'Ошибка при удалении');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setFormError('');

    // Валидация JSON
    try {
      if (testCases.trim() !== '') {
        JSON.parse(testCases);
      }
    } catch (err) {
      setFormError('Ошибка в JSON автотестов. Проверьте формат.');
      setSubmitting(false);
      return;
    }

    const taskData = { 
      title, 
      description, 
      initial_code: initialCode, 
      test_cases: testCases === '' ? '[]' : testCases 
    };

    try {
      if (editingTaskId) {
        await api.put(`/tasks/${editingTaskId}`, taskData);
      } else {
        await api.post('/tasks/', taskData);
      }
      setShowForm(false);
      loadTasks();
    } catch (err) {
      setFormError(err.response?.data?.error || 'Ошибка сохранения');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <div style={{ color: 'white', padding: '2rem' }}>Загрузка задач...</div>;

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h1 style={styles.title}>Задачи</h1>
        <div>
          {user?.is_admin && !showForm && (
            <button onClick={handleOpenCreate} style={{ ...styles.navButton, backgroundColor: '#28a745', marginRight: '10px' }}>
              + Добавить задачу
            </button>
          )}
          <button onClick={() => navigate('/editor')} style={styles.navButton}>
            Свободный редактор
          </button>
        </div>
      </div>

      {showForm && (
        <div style={styles.formContainer}>
          <h3 style={{ marginTop: 0, color: '#9cdcfe' }}>
            {editingTaskId ? 'Редактировать задачу' : 'Новая задача'}
          </h3>
          {formError && <div style={styles.error}>{formError}</div>}
          
          <form onSubmit={handleSubmit} style={styles.form}>
            <input 
              type="text" placeholder="Название задачи" value={title} 
              onChange={(e) => setTitle(e.target.value)} style={styles.input} required 
            />
            <textarea 
              placeholder="Описание задачи (условие)" value={description} 
              onChange={(e) => setDescription(e.target.value)} 
              style={{ ...styles.input, minHeight: '80px', resize: 'vertical' }} required 
            />
            <textarea 
              placeholder="Начальный код (шаблон)" value={initialCode} 
              onChange={(e) => setInitialCode(e.target.value)} 
              style={{ ...styles.input, minHeight: '100px', fontFamily: 'monospace', resize: 'vertical' }} 
            />
            
            <label style={{ color: '#9cdcfe', fontSize: '0.9rem', marginBottom: '-0.5rem' }}>Автотесты (JSON формат)</label>
            <textarea 
              placeholder='Пример: [{"input": "2\n3\n", "expected_output": "5"}]' 
              value={testCases} 
              onChange={(e) => setTestCases(e.target.value)} 
              style={{ ...styles.input, minHeight: '120px', fontFamily: 'monospace', fontSize: '0.85rem', resize: 'vertical' }} 
            />
            <p style={{ fontSize: '0.8rem', color: '#858585', marginTop: '-0.5rem' }}>
              Оставьте [] если тестов нет. В input используйте \n для переноса строки.
            </p>

            <div style={{ display: 'flex', gap: '1rem' }}>
              <button type="submit" style={styles.submitButton} disabled={submitting}>
                {submitting ? 'Сохранение...' : (editingTaskId ? 'Сохранить изменения' : 'Создать задачу')}
              </button>
              <button type="button" onClick={() => setShowForm(false)} style={styles.cancelButton}>
                Отмена
              </button>
            </div>
          </form>
        </div>
      )}

      <div style={styles.list}>
        {tasks.map(task => (
          <div 
            key={task.id} 
            style={styles.card}
            onClick={() => navigate(`/editor?task=${task.id}`)}
            onMouseEnter={(e) => e.currentTarget.style.borderColor = '#0e639c'}
            onMouseLeave={(e) => e.currentTarget.style.borderColor = '#3c3c3c'}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <h3 style={styles.cardTitle}>{task.title}</h3>
              {user?.is_admin && (
                <div style={{ display: 'flex', gap: '10px' }}>
                  <button onClick={(e) => handleOpenEdit(e, task)} style={styles.iconButton} title="Редактировать">✏️</button>
                  <button onClick={(e) => handleDelete(e, task.id)} style={styles.iconButton} title="Удалить">🗑️</button>
                </div>
              )}
            </div>
            <p style={styles.cardDesc}>{task.description.substring(0, 100)}...</p>
          </div>
        ))}
        {tasks.length === 0 && <p style={{ color: '#858585', textAlign: 'center' }}>Задач пока нет</p>}
      </div>
    </div>
  );
}

const styles = {
  container: { minHeight: '100vh', backgroundColor: '#1e1e1e', padding: '2rem' },
  header: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', maxWidth: '800px', margin: '0 auto 2rem auto' },
  title: { color: 'white', margin: 0 },
  navButton: { padding: '0.5rem 1rem', backgroundColor: '#0e639c', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' },
  list: { display: 'grid', gap: '1rem', maxWidth: '800px', margin: '0 auto' },
  card: { backgroundColor: '#252526', padding: '1.5rem', borderRadius: '8px', cursor: 'pointer', border: '1px solid #3c3c3c', transition: 'border-color 0.2s', position: 'relative' },
  cardTitle: { color: '#9cdcfe', margin: '0 0 0.5rem 0' },
  cardDesc: { color: '#d4d4d4', margin: 0, fontSize: '0.9rem' },
  iconButton: { background: 'none', border: 'none', cursor: 'pointer', fontSize: '1.2rem', padding: 0, opacity: 0.7, transition: 'opacity 0.2s' },
  formContainer: { backgroundColor: '#252526', padding: '1.5rem', borderRadius: '8px', maxWidth: '800px', margin: '0 auto 2rem auto', border: '1px solid #0e639c' },
  form: { display: 'flex', flexDirection: 'column', gap: '1rem' },
  input: { padding: '0.75rem', borderRadius: '4px', border: '1px solid #3c3c3c', backgroundColor: '#1e1e1e', color: 'white', fontSize: '1rem' },
  submitButton: { padding: '0.75rem 1.5rem', backgroundColor: '#28a745', color: 'white', border: 'none', borderRadius: '4px', fontSize: '1rem', cursor: 'pointer' },
  cancelButton: { padding: '0.75rem 1.5rem', backgroundColor: 'transparent', color: '#d4d4d4', border: '1px solid #3c3c3c', borderRadius: '4px', fontSize: '1rem', cursor: 'pointer' },
  error: { backgroundColor: '#721c24', color: 'white', padding: '0.75rem', borderRadius: '4px', marginBottom: '1rem' }
};

export default Tasks;