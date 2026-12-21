import { useState } from 'react';
import { Sparkles } from 'lucide-react';
import { Button } from '../ui/Button';
import { fetchApi } from '../../api/client';
import styles from './ExplanationForm.module.css';

interface Props {
  explanatoryIds: number[];
  onSubmitted: () => void;
}

export function ExplanationForm({ explanatoryIds, onSubmitted }: Props) {
  const [cause, setCause] = useState('');
  const [actions, setActions] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [improvingCause, setImprovingCause] = useState(false);
  const [improvingActions, setImprovingActions] = useState(false);
  const [error, setError] = useState('');

  const improveCause = async () => {
    if (!cause.trim()) return;
    setImprovingCause(true);
    setError('');
    try {
      const res = await fetchApi<{ text: string }>('/student/explanations/improve-cause', {
        method: 'POST',
        body: JSON.stringify({ text: cause }),
      });
      setCause(res.text);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Ошибка AI');
    } finally {
      setImprovingCause(false);
    }
  };

  const improveActions = async () => {
    if (!actions.trim()) return;
    setImprovingActions(true);
    setError('');
    try {
      const res = await fetchApi<{ text: string }>('/student/explanations/improve-actions', {
        method: 'POST',
        body: JSON.stringify({ text: actions }),
      });
      setActions(res.text);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Ошибка AI');
    } finally {
      setImprovingActions(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const formData = new FormData();
      formData.append('explanatory_ids', explanatoryIds.join(','));
      formData.append('cause', cause);
      formData.append('actions', actions);
      if (file) formData.append('file', file);

      await fetchApi('/student/explanations/submit-group', {
        method: 'PATCH',
        body: formData,
      });
      onSubmitted();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Ошибка отправки');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className={styles.form}>
      <div className={styles.fieldWithButton}>
        <textarea
          placeholder="Причина пропуска"
          value={cause}
          onChange={e => setCause(e.target.value)}
          required
          className={styles.textarea}
        />
        <button
          type="button"
          className={styles.aiButton}
          onClick={improveCause}
          disabled={improvingCause || !cause.trim()}
          title="Улучшить текст с помощью AI"
        >
          <Sparkles size={16} />
          {improvingCause ? '...' : ''}
        </button>
      </div>

      <div className={styles.fieldWithButton}>
        <textarea
          placeholder="Что вы предпримете для восстановления пропущенного материала"
          value={actions}
          onChange={e => setActions(e.target.value)}
          required
          className={styles.textarea}
        />
        <button
          type="button"
          className={styles.aiButton}
          onClick={improveActions}
          disabled={improvingActions || !actions.trim()}
          title="Улучшить текст с помощью AI"
        >
          <Sparkles size={16} />
          {improvingActions ? '...' : ''}
        </button>
      </div>

      <input type="file" onChange={e => setFile(e.target.files?.[0] || null)} />
      {error && <div className={styles.error}>{error}</div>}
      <Button type="submit" disabled={loading}>
        {loading ? 'Отправка...' : 'Отправить объяснительную'}
      </Button>
    </form>
  );
}
