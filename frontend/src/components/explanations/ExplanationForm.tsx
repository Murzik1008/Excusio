import { useState } from 'react';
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
  const [error, setError] = useState('');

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
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className={styles.form}>
      <textarea
        placeholder="Причина пропуска"
        value={cause}
        onChange={e => setCause(e.target.value)}
        required
        className={styles.textarea}
      />
      <textarea
        placeholder="Что вы предпримете для восстановления пропущенного материала"
        value={actions}
        onChange={e => setActions(e.target.value)}
        required
        className={styles.textarea}
      />
      <input type="file" onChange={e => setFile(e.target.files?.[0] || null)} />
      {error && <div className={styles.error}>{error}</div>}
      <Button type="submit" disabled={loading}>
        {loading ? 'Отправка...' : 'Отправить объяснительную'}
      </Button>
    </form>
  );
}
